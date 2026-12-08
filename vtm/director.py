"""Director : analyse + graine → show plan. Fonction pure, aucune source d'aléa hors de la graine."""
import numpy as np

ENGINE_VERSION = 1
SCENES = ("julia", "kaleido", "tunnel", "mandelbulb")
# Énergie « naturelle » de chaque scène : calme → julia/kaleido, intense → tunnel/mandelbulb
SCENE_ENERGY = {"julia": 0.25, "kaleido": 0.45, "tunnel": 0.75, "mandelbulb": 0.6}


def _palette(hue, energy, minor, rng):
    """Palette cosinus IQ (a + b·cos(2π(c·t + d))) : renvoie [a, b, c, d], toujours très saturée."""
    spread = rng.uniform(0.25, 0.45) * (0.8 if minor else 1.0)
    d = [(hue + spread * i) % 1.0 for i in range(3)]
    a = 0.5 + 0.1 * energy
    return [[a] * 3, [0.5] * 3, [1.0, 1.0, 1.0], d]


def _min_section_len(a):
    """Morceau lent/calme → sections longues (changements rares), énergique → plus fréquents."""
    calm = 1 - float(np.mean(a["energy_slow"]))
    slow = float(np.clip((120 - np.median(a["tempo"])) / 60, 0, 1))
    return 12 + 40 * max(calm, slow)


def _merge_sections(starts, duration, min_len):
    kept = [0.0]
    for s in starts[1:]:
        if s - kept[-1] >= min_len and duration - s >= min_len:
            kept.append(float(s))
    return kept


def _snap_to_beat(t, beats):
    if len(beats) == 0:
        return t
    return float(beats[np.argmin(np.abs(beats - t))])


def plan(a) -> dict:
    sha = str(a["sha"])
    rng = np.random.Generator(np.random.PCG64(int(sha[:16], 16)))
    duration, beats = float(a["duration"]), a["beats"]
    minor = bool(a["minor"])

    # Cercle des quintes → roue des teintes : tonalités voisines = couleurs voisines
    base_hue = ((int(a["tonic"]) * 7) % 12) / 12 + rng.uniform(-0.08, 0.08)
    if minor:
        base_hue += 0.5  # mineur : on part vers les bleus/violets

    starts = _merge_sections(a["sections"], duration, _min_section_len(a))
    starts = [0.0] + [_snap_to_beat(s, beats) for s in starts[1:]]
    ends = starts[1:] + [duration]

    segments, prev = [], None
    for start, end in zip(starts, ends):
        i0, i1 = int(start * len(a["energy_slow"]) / duration), int(end * len(a["energy_slow"]) / duration)
        energy = float(np.mean(a["energy_slow"][i0:max(i1, i0 + 1)]))
        weights = np.array([0.0 if s == prev else 1 / (0.1 + abs(SCENE_ENERGY[s] - energy)) for s in SCENES])
        scene = SCENES[rng.choice(len(SCENES), p=weights / weights.sum())]
        hue = (base_hue + rng.uniform(-0.12, 0.12) + 0.15 * energy) % 1.0
        segments.append({
            "start": start, "end": end, "scene": scene, "energy": energy,
            "params": [float(x) for x in rng.uniform(0, 1, 4)],
            "palette": _palette(hue, energy, minor, rng),
        })
        prev = scene

    # Transition centrée sur chaque frontière : 8 à 16 beats selon le tempo local, 8 s max
    transitions = []
    for seg in segments[1:]:
        t = seg["start"]
        bpm = float(np.interp(t * len(a["tempo"]) / duration, np.arange(len(a["tempo"])), a["tempo"]))
        beats_n = 16 if bpm >= 130 else 8
        transitions.append({"t": t, "dur": float(min(beats_n * 60 / bpm, 8.0))})

    return {"engine_version": ENGINE_VERSION, "seed": sha[:16], "segments": segments, "transitions": transitions}

