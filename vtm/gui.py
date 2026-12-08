"""Interface : choisir un morceau (fichier, lien YouTube ou historique) → Générer → Lire en direct / Exporter MP4 / Lire le MP4."""
import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from vtm.export import HEIGHTS, output_path
from vtm.youtube import history, is_url

ROOT = Path(__file__).resolve().parent.parent  # cache/, downloads/ et output/ sont relatifs au projet
AUDIO = [("Audio", "*.mp3 *.wav *.flac *.ogg *.m4a"), ("Tous les fichiers", "*.*")]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VisualTripMusic")
        self.resizable(False, False)
        self.source = tk.StringVar()
        self.vertical = tk.BooleanVar()
        self.safe = tk.BooleanVar()
        self.res = tk.StringVar(value="1080p")
        self.status = tk.StringVar(value="Choisis un fichier, colle un lien YouTube ou reprends un morceau de l'historique.")
        self.audio = None   # chemin du morceau préparé (fichier local ou FLAC téléchargé)
        self.busy = False

        f = ttk.Frame(self, padding=16)
        f.grid()
        ttk.Label(f, text="Morceau (fichier ou lien YouTube)").grid(row=0, column=0, columnspan=4, sticky="w")
        entry = ttk.Entry(f, textvariable=self.source, width=72)
        entry.grid(row=1, column=0, columnspan=3, sticky="ew")
        entry.focus()
        ttk.Button(f, text="Parcourir…", command=self.browse).grid(row=1, column=3, padx=(8, 0), sticky="ew")

        ttk.Label(f, text="Historique YouTube (double-clic pour reprendre)").grid(
            row=2, column=0, columnspan=4, sticky="w", pady=(10, 0))
        self.hist_list = tk.Listbox(f, height=6, activestyle="none")
        self.hist_list.grid(row=3, column=0, columnspan=4, sticky="ew")
        self.hist_list.bind("<Double-Button-1>", lambda _e: self.pick_history())
        self.hist = []
        self.load_history()

        opts = ttk.Frame(f)
        opts.grid(row=4, column=0, columnspan=4, sticky="w", pady=10)
        ttk.Checkbutton(opts, text="Vertical 9:16", variable=self.vertical).pack(side="left")
        ttk.Checkbutton(opts, text="Mode safe (limite les flashs)", variable=self.safe).pack(side="left", padx=16)
        ttk.Label(opts, text="Résolution export :").pack(side="left")
        ttk.Combobox(opts, textvariable=self.res, values=list(HEIGHTS), width=7, state="readonly").pack(side="left", padx=4)

        self.btn_gen = ttk.Button(f, text="⚙  Générer", command=self.generate)
        self.btn_live = ttk.Button(f, text="▶  Lire en direct", command=self.play_live)
        self.btn_export = ttk.Button(f, text="⬇  Exporter MP4", command=self.export)
        self.btn_mp4 = ttk.Button(f, text="▶  Lire le MP4", command=self.open_mp4)
        for i, b in enumerate((self.btn_gen, self.btn_live, self.btn_export, self.btn_mp4)):
            b.grid(row=5, column=i, sticky="ew", padx=(0 if i == 0 else 4, 0))
            f.columnconfigure(i, weight=1)

        self.bar = ttk.Progressbar(f, maximum=100)
        self.bar.grid(row=6, column=0, columnspan=4, sticky="ew", pady=(10, 4))
        ttk.Label(f, textvariable=self.status, wraplength=600).grid(row=7, column=0, columnspan=4, sticky="w")
        ttk.Label(f, text="Dans le visuel en direct : Espace pause · ←/→ ±10 s · Échap quitter",
                  foreground="gray").grid(row=8, column=0, columnspan=4, sticky="w", pady=(6, 0))

        # Panneau « ADN visuel » : variables déduites de l'analyse, puis les sections
        ttk.Label(f, text="ADN visuel (après Générer)").grid(row=9, column=0, columnspan=4, sticky="w", pady=(12, 0))
        self.dna_tree = ttk.Treeview(f, columns=("valeur", "pourquoi"), height=16)
        for col, title, width in (("#0", "Variable", 150), ("valeur", "Valeur", 300), ("pourquoi", "Pourquoi", 240)):
            self.dna_tree.heading(col, text=title, anchor="w")
            self.dna_tree.column(col, width=width, anchor="w")
        self.dna_tree.grid(row=10, column=0, columnspan=4, sticky="ew")

        # Changer de morceau invalide la génération ; changer une option peut rendre un autre MP4 disponible
        self.source.trace_add("write", lambda *_: self._reset())
        for v in (self.vertical, self.safe, self.res):
            v.trace_add("write", lambda *_: self._refresh())
        self.bind("<Return>", lambda _e: self.generate())

        # Tkinter n'est pas thread-safe : le thread du sous-processus poste ici, la boucle principale relit
        self.events = queue.Queue()
        self._poll()
        self._refresh()

    # --- état des boutons ---------------------------------------------------------------------
    def _mp4(self):
        return output_path(self.audio, self.res.get(), self.vertical.get(), self.safe.get()) if self.audio else None

    def _refresh(self):
        def able(btn, ok):
            btn.state(["!disabled"] if ok and not self.busy else ["disabled"])
        able(self.btn_gen, True)
        able(self.btn_live, self.audio)
        able(self.btn_export, self.audio)
        able(self.btn_mp4, self.audio and self._mp4().exists())

    def _reset(self):
        self.audio = None
        self.dna_tree.delete(*self.dna_tree.get_children())
        self._refresh()

    def show_plan(self, path):
        p = json.loads(Path(path).read_text(encoding="utf-8"))
        t = self.dna_tree
        t.delete(*t.get_children())
        for k, v in p["dna"].items():
            val = v["value"]
            if isinstance(val, dict):
                node = t.insert("", "end", text=k, values=("", v["why"]))
                for sub, x in val.items():
                    t.insert(node, "end", text=sub, values=(x, ""))
                continue
            t.insert("", "end", text=k, values=(", ".join(val) if isinstance(val, list) else val, v["why"]))
        node = t.insert("", "end", text=f"sections ({len(p['segments'])})", values=("", "début · scène · caméra · symétrie"), open=True)
        for sg in p["segments"]:
            t.insert(node, "end", text=f"{sg['start']:.1f} s",
                     values=(f"{sg['scene']} ({sg['dim']})  ·  caméra {sg['camera']}  ·  sym {sg['symmetry']}",
                             f"{sg.get('reason', '')} · énergie {sg['energy']:.2f}"))

    # --- historique ---------------------------------------------------------------------------
    def load_history(self):
        self.hist = history()
        self.hist_list.delete(0, "end")
        for e in self.hist:
            channel = f"   ·   {e['channel']}" if e.get("channel") else ""  # absent des anciennes entrées
            self.hist_list.insert("end", f"{e['date'][:10]}   {e['title']}{channel}")

    def pick_history(self):
        sel = self.hist_list.curselection()
        if sel:
            self.source.set(self.hist[sel[0]]["url"])
            self.generate()

    # --- actions ------------------------------------------------------------------------------
    def browse(self):
        path = filedialog.askopenfilename(filetypes=AUDIO)
        if path:
            self.source.set(path)

    def generate(self):
        src = self.source.get().strip().strip('"')
        if not src or self.busy:
            return
        if not is_url(src) and not os.path.isfile(src):
            self.status.set("Fichier introuvable.")
            return
        self._launch(["prepare", src])

    def _opts(self):
        return ["--vertical"] * self.vertical.get() + ["--safe"] * self.safe.get()

    def play_live(self):
        self._launch(["play", str(self.audio), *self._opts()])

    def export(self):
        self._launch(["export", str(self.audio), "--res", self.res.get(), *self._opts()])

    def open_mp4(self):
        os.startfile(self._mp4())  # lecteur vidéo par défaut de Windows

    # --- sous-processus -----------------------------------------------------------------------
    def _launch(self, args):
        self.busy = True
        self._refresh()
        self.bar.configure(mode="indeterminate")
        self.bar.start(12)
        self.status.set("Préparation…")
        threading.Thread(target=self._run, args=([sys.executable, "-m", "vtm", *args],), daemon=True).start()

    def _run(self, cmd):
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        last = ""
        for line in proc.stdout:
            # On ignore les logs techniques, les warnings et les lignes indentées (code source des warnings)
            if not line.strip() or line[0].isspace() or " - INFO - " in line or "Warning" in line:
                continue
            last = line.strip()
            self.events.put(("line", last))
        self.events.put(("done", proc.wait(), last))

    def _poll(self):
        while not self.events.empty():
            kind, *data = self.events.get()
            if kind == "line":
                self._on_line(data[0])
            else:
                self._done(*data)
        self.after(100, self._poll)

    def _on_line(self, line):
        if line.startswith("AUDIO:"):
            self.audio = Path(line[6:])
        elif line.startswith("PLAN:"):
            self.show_plan(line[5:])
        elif line.startswith("MP4:"):
            pass  # le chemin est recalculé depuis les options (_mp4)
        elif line.startswith("Export : "):
            if str(self.bar["mode"]) != "determinate":
                self.bar.stop()
                self.bar.configure(mode="determinate")
            self.bar["value"] = int(line[9:].rstrip(" %"))
            self.status.set(line)
        else:
            self.status.set(line)

    def _done(self, code, last):
        self.busy = False
        self.bar.stop()
        self.bar.configure(mode="determinate")
        self.bar["value"] = 100 if code == 0 else 0
        if code != 0:
            self.status.set(f"Erreur : {last}")
        elif last.startswith("AUDIO:"):
            self.status.set("Prêt : lis en direct ou exporte un MP4.")
        elif last.startswith("MP4:"):
            self.status.set(f"MP4 prêt : {last[4:]}")
        else:
            self.status.set("Terminé.")
        self.load_history()
        self._refresh()


if __name__ == "__main__":
    os.chdir(ROOT)
    App().mainloop()
