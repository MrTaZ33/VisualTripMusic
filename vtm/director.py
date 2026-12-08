"""Director : analyse + graine → « ADN visuel » du morceau → show plan. Fonction pure : tout l'aléa vient de la graine."""
import colorsys

import numpy as np

ENGINE_VERSION = 4

# Scènes : dimension + affinité par ambiance (poids de tirage du pool)
SCENES = {
    "julia":           ("2D", {"calme": 3, "hypnotique": 1, "groovy": 2, "intense": 1, "sombre": 1, "euphorique": 2}),
    "mandelbrot_dive": ("2D", {"calme": 1, "hypnotique": 3, "groovy": 1, "intense": 2, "sombre": 2, "euphorique": 2}),
    "droste":          ("2D", {"calme": 2, "hypnotique": 3, "groovy": 1, "intense": 1, "sombre": 2, "euphorique": 2}),
    "kaleido":         ("2D", {"calme": 1, "hypnotique": 3, "groovy": 2, "intense": 2, "sombre": 1, "euphorique": 3}),
    "fluid":           ("2D", {"calme": 3, "hypnotique": 2, "groovy": 3, "intense": 1, "sombre": 1, "euphorique": 1}),
    "mandala":         ("2D", {"calme": 2, "hypnotique": 3, "groovy": 1, "intense": 1, "sombre": 1, "euphorique": 3}),
    "tunnel":          ("2D", {"calme": 1, "hypnotique": 2, "groovy": 1, "intense": 3, "sombre": 2, "euphorique": 3}),
    "mandelbulb":      ("3D", {"calme": 2, "hypnotique": 1, "groovy": 3, "intense": 1, "sombre": 2, "euphorique": 1}),
    "menger_flight":   ("3D", {"calme": 1, "hypnotique": 2, "groovy": 1, "intense": 3, "sombre": 3, "euphorique": 1}),
    "cathedral":       ("3D", {"calme": 1, "hypnotique": 2, "groovy": 2, "intense": 3, "sombre": 3, "euphorique": 2}),
    "kifs":            ("3D", {"calme": 1, "hypnotique": 3, "groovy": 2, "intense": 3, "sombre": 2, "euphorique": 3}),
}
CAMERAS = ["dive", "travel", "orbit", "drift", "handheld", "scale"]
SELF_SIMILAR = {"kifs"}  # seules scènes où « scale » (zoom infini sans couture) est possible
CAMERA_BY_MOOD = {"calme": ["drift", "orbit"], "hypnotique": ["dive", "drift"], "groovy": ["handheld", "orbit"],
                  "intense": ["travel", "dive"], "sombre": ["travel", "dive"], "euphorique": ["dive", "travel"]}
TRANSITIONS = ["dissolve", "zoom", "swirl", "cut"]
HARMONIES = {"analogue": [0, 0.06, 0.12, 0.03], "complementaire": [0, 0.5, 0.05, 0.55],
             "triadique": [0, 1 / 3, 2 / 3, 0.1], "neon": [0, 0.02, 0.97, 0.5]}


def _v(value, why):
    return {"value": value, "why": why}


def _clip(x, lo=0.0, hi=1.0):
    return float(min(max(x, lo), hi))


def dna(a, rng) -> dict:
    """Variables globales du morceau, chacune avec sa raison."""
    tempo = float(np.median(a["tempo"]))
    loud, perc, dyn = float(a["loudness"]), float(a["percussiveness"]), float(a["dynamics"])
    bright, bass, rich = float(a["brightness"]), float(a["bass_weight"]), float(a["harmonic_richness"])
    minor = bool(a["minor"])
    intensity = _clip(0.35 * loud + 0.65 * perc + 0.2 * perc * (tempo - 110) / 40)

    if intensity < 0.3:
        mood, why = "calme", "peu d'énergie et d'attaques"
    elif bass > 0.6 and tempo < 115:
        mood, why = "groovy", "basses lourdes, tempo posé"
    elif intensity > 0.6:
        mood, why = (("euphorique", "intense, majeur et brillant") if not minor and bright > 0.4 else
                     ("sombre", "intense, mineur et sourd") if minor and bright < 0.4 else ("intense", "beaucoup d'énergie"))
    else:
        mood, why = ("sombre", "mineur et sourd") if minor and bright < 0.35 else ("hypnotique", "énergie moyenne et régulière")

    n_pool = 3 + int(round(2 * _clip(dyn + 0.3 * rng.random())))
    w = np.array([SCENES[s][1][mood] for s in SCENES], dtype=float)
    pool = [list(SCENES)[i] for i in rng.choice(len(SCENES), size=n_pool, replace=False, p=w / w.sum())]

    change = _clip(0.5 * intensity + 0.3 * dyn + 0.2 * (tempo > 110))
    style = ("cut" if perc > 0.6 and intensity > 0.5 else "dissolve" if mood == "calme"
             else "swirl" if mood == "hypnotique" else "zoom")
    beats = {"calme": 32, "hypnotique": 16, "groovy": 8, "intense": 8, "sombre": 16, "euphorique": 8}[mood]
    hw = np.array([1.3 - rich, 0.6, rich ** 2, 0.5 if minor else 0.15])  # analogue, compl., triadique, néon
    harmony = list(HARMONIES)[rng.choice(4, p=hw / hw.sum())]
    contrast = _clip(0.45 + 0.4 * dyn + 0.15 * minor - 0.25 * bright + rng.uniform(-0.1, 0.1), 0.2, 1)
    flash = _clip(0.75 * perc + 0.4 * intensity - 0.25, 0.03, 1)
    camera = CAMERA_BY_MOOD[mood][int(rng.integers(2))]
    sync = "beat" if perc >= 0.3 else "fluide"
    sym3d = int(np.clip(3 + round(rich * 5) + rng.integers(0, 6), 3, 12)) if rng.random() < 0.35 + 0.4 * rich else 1
    infinite = 0.55 if mood in ("hypnotique", "intense", "euphorique") else 0.3
    base_hue = (((int(a["tonic"]) * 7) % 12) / 12 + (0.5 if minor else 0) + rng.uniform(-0.08, 0.08)) % 1
    return {
        "mood": _v(mood, why),
        "scene_pool": _v(pool, f"ambiance {mood} + graine, {n_pool} scènes"),
        "change_rate": _v(round(change, 2), "énergie, dynamique et tempo (écart mini/maxi entre changements)"),
        "transition_style": _v(style, "percussif" if style == "cut" else f"ambiance {mood}"),
        "transition_beats": _v(beats, f"ambiance {mood}"),
        "palette_harmony": _v(harmony, f"richesse harmonique {rich:.2f}, mode, graine"),
        "base_hue": _v(round(base_hue * 360), f"tonalité {'mineure' if minor else 'majeure'} (cercle des quintes)"),
        "contrast": _v(round(contrast, 2), "dynamique, mode, brillance"),
        "flash": _v(round(flash, 2), "très percussif" if flash > 0.6 else "peu percussif" if flash < 0.25 else "percussion moyenne"),
        "symmetry": _v(int(np.clip(2 + round(rich * 6) + rng.integers(0, 8), 2, 16)), "richesse harmonique + graine"),
        "detail": _v(round(0.4 + 0.6 * bright, 2), "brillance du son"),
        "camera": _v(camera, f"ambiance {mood}"),
        "sync": _v(sync, "beats nets : mouvements et couleurs calés sur le beat" if sync == "beat"
                   else "peu percussif : mouvements fluides, couleurs qui respirent avec l'énergie"),
        "camera_speed": _v(round(0.8 + 0.6 * intensity, 2) if sync == "beat" else round(_clip(tempo / 120 * (0.6 + 0.6 * intensity), 0.3, 2), 2),
                           f"distance par beat, la vitesse suit les {tempo:.0f} BPM" if sync == "beat" else f"{tempo:.0f} BPM"),
        "symmetry_3d": _v(sym3d, "repli kaléidoscopique 3D (richesse harmonique + graine)" if sym3d > 1 else "pas de repli 3D (graine)"),
        "infinite_zoom": _v(infinite, f"probabilité d'infiniment grand/petit sur les fractales auto-similaires (ambiance {mood})"),
        "evolution": _v(round(_clip(0.2 + 0.6 * dyn + rng.uniform(-0.15, 0.15)), 2), "dynamique du morceau"),
        "descripteurs": _v({k: round(float(a[k]), 2) for k in ("loudness", "brightness", "percussiveness", "dynamics",
                                                                "bass_weight", "tempo_stability", "harmonic_richness")},
                           f"{tempo:.0f} BPM, {'mineur' if minor else 'majeur'}"),
    }


def _palette(base_hue, harmony, contrast, energy, rng):
    """4 couleurs saturées selon l'harmonie ; la dernière est plus profonde (jamais noire)."""
    hue = base_hue + rng.uniform(-0.06, 0.06) + 0.08 * energy
    cols = []
    for i, off in enumerate(HARMONIES[harmony]):
        val = 0.3 + 0.25 * (1 - contrast) if i == 3 else rng.uniform(0.85, 1.0)
        cols.append([round(c, 4) for c in colorsys.hsv_to_rgb((hue + off) % 1, rng.uniform(0.8, 1.0), val)])
    return cols


def _snap_to_beat(t, beats):
    return t if len(beats) == 0 else float(beats[np.argmin(np.abs(beats - t))])


def _change_points(a, duration, min_len, max_len):
    """Changements de scène sur les drops et les gros changements : chaque frontière de section est recalée sur la
    variation d'énergie la plus brusque à ±2 s (les pics de saut d'énergie sont aussi candidats), notée par le saut d'énergie et de basses ; on garde les plus fortes,
    puis on recoupe les segments trop longs. Renvoie [(t, saut d'énergie, raison)]."""
    es, bass = a["energy_slow"], a["bass"]
    fps = len(es) / duration
    w, k = int(4 * fps), max(int(fps / 4), 1)
    smooth = np.convolve(a["energy"], np.ones(k) / k, "same")
    d = np.abs(np.diff(smooth))

    def mean(x, i0, i1):
        return float(np.mean(x[max(i0, 0):max(i1, i0 + 1)]))

    # Candidats : frontières de sections (changement de timbre) + pics de saut d'énergie (drops, breaks)
    c = np.concatenate([[0.0], np.cumsum(a["energy"])])
    idx = np.arange(w, len(es) - w)
    jumps = np.abs((c[idx + w] - c[idx]) - (c[idx] - c[idx - w])) / w
    peaks = [idx[i] / fps for i in range(len(idx)) if jumps[i] > 0.15 and jumps[i] == jumps[max(i - w, 0):i + w].max()]

    cands = []
    for s in list(a["sections"][1:]) + peaks:
        i = int(s * fps)
        lo, hi = max(i - w // 2, 0), min(i + w // 2, len(d))
        if hi <= lo:
            continue
        j = lo + int(np.argmax(d[lo:hi]))
        jump = mean(es, j, j + w) - mean(es, j - w, j)
        score = abs(jump) + 0.5 * abs(mean(bass, j, j + w) - mean(bass, j - w, j))
        cands.append((score, _snap_to_beat(j / fps, a["beats"]), jump))

    def fits(t, kept):
        return min_len <= t <= duration - min_len and all(abs(t - u) >= min_len for u, _, _ in kept)

    thr = max(0.08, 0.6 * max((c[0] for c in cands), default=0))  # seuls les changements marquants du morceau
    kept = []
    for score, t, jump in sorted(cands, reverse=True):
        if score >= thr and fits(t, kept):
            kept.append((t, jump, "drop" if jump > 0.12 and a["percussiveness"] > 0.3 else "gros changement"))
    # Pas de changement marquant pendant longtemps : on coupe sur la meilleure frontière disponible
    for score, t, jump in sorted(cands, reverse=True):
        if not fits(t, kept):
            continue
        bounds = sorted([0.0, duration] + [u for u, _, _ in kept])
        if next(b - a_ for a_, b in zip(bounds, bounds[1:]) if a_ < t < b) > max_len:
            kept.append((t, jump, "section (durée max)"))
    return sorted(kept)


def _camera(scene, g, rng):
    """Caméra de la section : « scale » (zoom infini vers l'intérieur ou l'extérieur) seulement sur les fractales
    auto-similaires, sinon celle de l'ADN (70 %) ou une autre."""
    if scene in SELF_SIMILAR and rng.random() < g["infinite_zoom"]:
        return "scale"
    return g["camera"] if rng.random() < 0.7 else CAMERAS[int(rng.integers(len(CAMERAS) - 1))]


def plan(a) -> dict:
    sha = str(a["sha"])
    rng = np.random.Generator(np.random.PCG64(int(sha[:16], 16)))
    d = dna(a, rng)
    g = {k: v["value"] for k, v in d.items()}
    duration, beats, es = float(a["duration"]), a["beats"], a["energy_slow"]

    change = g["change_rate"]
    points = _change_points(a, duration, min_len=8 + 30 * (1 - change), max_len=60 + 120 * (1 - change))
    starts = [0.0] + [t for t, _, _ in points]
    ends = starts[1:] + [duration]
    reasons = ["début"] + [r for _, _, r in points]

    segments, prev, prev2 = [], None, None
    for start, end, reason in zip(starts, ends, reasons):
        i0, i1 = int(start * len(es) / duration), int(end * len(es) / duration)
        energy = float(np.mean(es[i0:max(i1, i0 + 1)]))
        # Même scène possible (variation de forme → morphing), mais rare, et jamais 3 fois de suite
        w = np.array([0.0 if s == prev == prev2 else 0.2 if s == prev else 1.0 for s in g["scene_pool"]])
        scene = g["scene_pool"][rng.choice(len(w), p=w / w.sum())]
        evo = g["evolution"]
        segments.append({
            "start": start, "end": end, "reason": reason, "scene": scene, "dim": SCENES[scene][0], "energy": round(energy, 3),
            "shape": [round(float(x), 4) for x in rng.uniform(0, 1, 8)],
            "symmetry": int(np.clip(g["symmetry"] + rng.integers(-2, 3) * (rng.random() < evo), 1, 16)),
            "camera": _camera(scene, g, rng),
            "sym3d": g["symmetry_3d"] if g["symmetry_3d"] == 1 else int(np.clip(g["symmetry_3d"] + rng.integers(-2, 3), 3, 12)),
            "camera_speed": round(g["camera_speed"] * (0.7 + 0.6 * energy), 3),
            "palette": _palette(g["base_hue"] / 360, g["palette_harmony"], g["contrast"], energy, rng),
            "contrast": round(_clip(g["contrast"] + 0.2 * (energy - 0.5)), 3),
            "flash": round(_clip(g["flash"] * (0.5 + energy)), 3),
            "detail": g["detail"],
            "evolution": evo,
        })
        prev2, prev = prev, scene

    transitions = []
    for before, seg in zip(segments, segments[1:]):
        t = seg["start"]
        bpm = float(np.interp(t * len(a["tempo"]) / duration, np.arange(len(a["tempo"])), a["tempo"]))
        style = g["transition_style"]
        if seg["reason"] == "drop":
            style = "cut"  # le nouveau visuel tombe pile avec le drop
        elif style == "cut":
            style = "zoom"
        elif seg["scene"] == before["scene"]:
            style = "dissolve"  # même scène, autre forme : morphing
        n = 1 if style == "cut" else min(g["transition_beats"], 8)
        transitions.append({"t": t, "dur": round(min(n * 60 / bpm, 6.0), 3), "style": style})

    return {"engine_version": ENGINE_VERSION, "seed": sha[:16], "dna": d, "segments": segments, "transitions": transitions}


def describe(p) -> str:
    """Résumé lisible de l'ADN et des sections."""
    lines = ["ADN visuel :"]
    for k, v in p["dna"].items():
        val = v["value"]
        if isinstance(val, dict):
            val = ", ".join(f"{a}={b}" for a, b in val.items())
        elif isinstance(val, list):
            val = ", ".join(val)
        lines.append(f"  {k:<17} {val}   ({v['why']})")
    lines.append(f"Sections ({len(p['segments'])}) :")
    for s in p["segments"]:
        lines.append(f"  {s['start']:7.1f}s  {s['reason']:<19} {s['scene']:<15} {s['dim']}  caméra={s['camera']:<9} sym={s['symmetry']}")
    return "\n".join(lines)
