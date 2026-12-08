"""Interface : choisir un morceau (fichier ou lien YouTube), options, Lire → ouvre le player dans sa fenêtre."""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from vtm.youtube import is_url

ROOT = Path(__file__).resolve().parent.parent  # cache/ et downloads/ sont relatifs au projet
AUDIO = [("Audio", "*.mp3 *.wav *.flac *.ogg *.m4a"), ("Tous les fichiers", "*.*")]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VisualTripMusic")
        self.resizable(False, False)
        self.source = tk.StringVar()
        self.vertical = tk.BooleanVar()
        self.safe = tk.BooleanVar()
        self.status = tk.StringVar(value="Choisis un fichier audio ou colle un lien YouTube.")

        f = ttk.Frame(self, padding=16)
        f.grid()
        ttk.Label(f, text="Morceau (fichier ou lien YouTube)").grid(row=0, column=0, columnspan=2, sticky="w")
        entry = ttk.Entry(f, textvariable=self.source, width=64)
        entry.grid(row=1, column=0, sticky="ew")
        entry.focus()
        ttk.Button(f, text="Parcourir…", command=self.browse).grid(row=1, column=1, padx=(8, 0))

        opts = ttk.Frame(f)
        opts.grid(row=2, column=0, columnspan=2, sticky="w", pady=10)
        ttk.Checkbutton(opts, text="Vertical 9:16", variable=self.vertical).pack(side="left")
        ttk.Checkbutton(opts, text="Mode safe (limite les flashs)", variable=self.safe).pack(side="left", padx=16)

        self.play_btn = ttk.Button(f, text="▶  Lire", command=self.play)
        self.play_btn.grid(row=3, column=0, columnspan=2, sticky="ew")
        self.bar = ttk.Progressbar(f, mode="indeterminate")
        self.bar.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(10, 4))
        ttk.Label(f, textvariable=self.status, wraplength=520).grid(row=5, column=0, columnspan=2, sticky="w")
        ttk.Label(f, text="Dans le visuel : Espace pause · ←/→ ±10 s · Échap quitter",
                  foreground="gray").grid(row=6, column=0, columnspan=2, sticky="w", pady=(6, 0))
        self.bind("<Return>", lambda _e: self.play())

        # Tkinter n'est pas thread-safe : le thread du player poste ici, la boucle principale relit
        self.events = queue.Queue()
        self._poll()

    def _poll(self):
        while not self.events.empty():
            kind, *data = self.events.get()
            if kind == "status":
                self.status.set(data[0])
            else:
                self._done(*data)
        self.after(100, self._poll)

    def browse(self):
        path = filedialog.askopenfilename(filetypes=AUDIO)
        if path:
            self.source.set(path)

    def play(self):
        src = self.source.get().strip().strip('"')
        if not src or "disabled" in self.play_btn.state():
            return
        if not is_url(src) and not os.path.isfile(src):
            self.status.set("Fichier introuvable.")
            return
        cmd = [sys.executable, "-m", "vtm", "play", src]
        cmd += ["--vertical"] * self.vertical.get() + ["--safe"] * self.safe.get()
        self.play_btn.state(["disabled"])
        self.bar.start(12)
        self.status.set("Préparation…")
        threading.Thread(target=self._run, args=(cmd,), daemon=True).start()

    def _run(self, cmd):
        """Lance le player dans un processus séparé et remonte sa sortie dans la barre de statut."""
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        last = ""
        for line in proc.stdout:
            # On ignore les logs techniques, les warnings et les lignes indentées (code source des warnings)
            if not line.strip() or line[0].isspace() or " - INFO - " in line or "Warning" in line:
                continue
            last = line.strip()
            self.events.put(("status", last))
        code = proc.wait()
        self.events.put(("done", code, last))

    def _done(self, code, last):
        self.bar.stop()
        self.play_btn.state(["!disabled"])
        self.status.set("Terminé." if code == 0 else f"Erreur : {last}")


if __name__ == "__main__":
    App().mainloop()
