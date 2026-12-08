"""Analyse audio : fichier → features échantillonnées sur une grille fixe, mises en cache par SHA-256."""
import hashlib
from pathlib import Path

import librosa
import numpy as np

ANALYSIS_VERSION = 3
SR = 22050
HOP = 256
FPS = SR / HOP  # ~86 frames de features par seconde
CACHE = Path("cache")

# Profils de Krumhansl-Kessler (do majeur / do mineur)
_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(x):
    """Ramène x vers [0, 1] : le 95e percentile vaut 1."""
    top = np.percentile(x, 95)
    return np.clip(x / top, 0, 1) if top > 0 else np.zeros_like(x)


def _attack_release(x, attack, release):
    """Suit vite les montées, retombe lentement (constantes en secondes)."""
    a, r = 1 - np.exp(-1 / (attack * FPS)), 1 - np.exp(-1 / (release * FPS))
    out = np.empty_like(x)
    v = 0.0
    for i, s in enumerate(x):
        v += (s - v) * (a if s > v else r)
        out[i] = v
    return out


def _key(chroma):
    c = chroma.mean(axis=1)
    scores = [(np.corrcoef(c, np.roll(p, k))[0, 1], k, minor)
              for minor, p in ((False, _MAJOR), (True, _MINOR)) for k in range(12)]
    _, tonic, minor = max(scores)
    return tonic, minor


def _sections(chroma, mfcc, duration):
    """Frontières de sections (en s) par clustering agglomératif contraint dans le temps, sur des blocs de 2 s."""
    blk = int(2 * FPS)
    n = chroma.shape[1] // blk
    if n < 4:
        return np.array([0.0])
    feats = np.vstack([chroma, mfcc / (np.abs(mfcc).max() or 1)])[:, : n * blk]
    pooled = feats.reshape(feats.shape[0], n, blk).mean(axis=2)
    k = int(np.clip(duration / 30, 2, min(40, n)))
    bounds = librosa.segment.agglomerative(pooled, k)
    return bounds * blk / FPS


def analyze(path) -> dict:
    sha = sha256(path)
    cached = CACHE / f"{sha}.a{ANALYSIS_VERSION}.npz"
    if cached.exists():
        with np.load(cached) as z:
            a = {k: z[k] for k in z.files}
        a["sha"] = sha
        return a

    y, _ = librosa.load(path, sr=SR, mono=True)
    duration = len(y) / SR

    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    freqs = librosa.fft_frequencies(sr=SR, n_fft=2048)
    power = S ** 2

    def band(lo, hi):
        return _norm(np.log1p(power[(freqs >= lo) & (freqs < hi)].mean(axis=0)))

    rms = librosa.feature.rms(S=S, frame_length=2048)[0]
    energy = _norm(rms)
    bass, mid, high = band(20, 150), band(150, 2000), band(2000, SR / 2)

    onset = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    global_bpm, beat_frames = librosa.beat.beat_track(onset_envelope=onset, sr=SR, hop_length=HOP)
    beats = beat_frames / FPS
    n = S.shape[1]
    times = np.arange(n) / FPS

    # Tempo local : intervalles entre beats, lissés, puis interpolés sur la grille
    if len(beats) >= 4:
        bpm = 60 / np.diff(beats)
        bpm = np.convolve(np.pad(bpm, 4, mode="edge"), np.ones(9) / 9, mode="valid")
        tempo = np.interp(times, beats[1:], np.clip(bpm, 50, 200))
    else:
        tempo = np.full(n, float(np.atleast_1d(global_bpm)[0]) or 90.0)

    # Sans percussions, le tempo détecté ne veut rien dire : on le ramène vers 90 BPM (lent)
    onsets = librosa.onset.onset_detect(onset_envelope=onset, sr=SR, hop_length=HOP, units="time")
    percussiveness = np.clip(len(onsets) / duration / 5, 0, 1)  # 5 attaques/s → 1
    tempo = 90 + (tempo - 90) * min(1.0, 4 * percussiveness)

    # Horloge musicale : vitesse ∝ tempo, modulée par l'énergie lente → les scènes avancent au rythme du morceau
    energy_slow = _attack_release(energy, 2.0, 4.0)
    speed = (tempo / 120) * (0.4 + 0.6 * energy_slow)
    motion = np.cumsum(speed) / FPS

    chroma = librosa.feature.chroma_stft(S=power, sr=SR, hop_length=HOP)
    mfcc = librosa.feature.mfcc(y=y, sr=SR, hop_length=HOP, n_mfcc=13)[:, :n]
    tonic, minor = _key(chroma)

    # Descripteurs globaux (0–1) : la base de l'« ADN visuel » calculé par le director
    centroid = librosa.feature.spectral_centroid(S=S, sr=SR)[0]
    cm = chroma.mean(axis=1) / (chroma.mean(axis=1).sum() or 1)
    entropy = -np.sum(cm * np.log(cm + 1e-12)) / np.log(12)
    total = power.sum() or 1
    descriptors = {
        "loudness": np.clip((20 * np.log10(np.mean(rms) + 1e-9) + 32) / 24, 0, 1),  # -32 dB → 0, -8 dB → 1
        "brightness": np.clip((np.mean(centroid) - 800) / 3000, 0, 1),
        "percussiveness": percussiveness,
        "dynamics": np.clip(np.std(energy_slow) * 3, 0, 1),
        "bass_weight": np.clip(power[freqs < 150].sum() / total / 0.6, 0, 1),
        "tempo_stability": np.clip(1 - np.std(tempo) / np.median(tempo) * 8, 0, 1),
        "harmonic_richness": np.clip((entropy - 0.85) / 0.15, 0, 1),
    }

    a = {
        "duration": np.float64(duration),
        "energy": _attack_release(energy, 0.02, 0.3),
        "bass": _attack_release(bass, 0.01, 0.25),
        "mid": _attack_release(mid, 0.02, 0.2),
        "high": _attack_release(high, 0.01, 0.15),
        "energy_slow": energy_slow,
        "tempo": tempo,
        "motion": motion,
        "beats": beats,
        "sections": _sections(chroma, mfcc, duration),
        "tonic": np.int64(tonic),
        "minor": np.bool_(minor),
        **{k: np.float64(v) for k, v in descriptors.items()},
    }
    CACHE.mkdir(exist_ok=True)
    np.savez(cached, **a)
    a["sha"] = sha
    return a


def sample(a, t, beats=None) -> dict:
    """Valeurs des features à l'instant t (interpolation linéaire) + pulsation de beat."""
    beats = a["beats"] if beats is None else beats
    i = t * FPS
    out = {k: float(np.interp(i, np.arange(len(a[k])), a[k]))
           for k in ("energy", "bass", "mid", "high", "energy_slow", "tempo", "motion")}
    j = np.searchsorted(beats, t, side="right") - 1
    if j >= 0:
        last = beats[j]
        nxt = beats[j + 1] if j + 1 < len(beats) else last + 60 / out["tempo"]
        out["beat_pulse"] = float(np.exp(-(t - last) * 8))
        out["beat_phase"] = float((t - last) / (nxt - last))
        out["beats_count"] = float(j) + out["beat_phase"]  # compteur continu de beats : horloge de la synchro
    else:
        first = beats[0] if len(beats) else 1.0
        out["beat_pulse"], out["beat_phase"], out["beats_count"] = 0.0, 0.0, float(t / first - 1) if first > 0 else 0.0
    return out
