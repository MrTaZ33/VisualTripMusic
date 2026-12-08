import numpy as np
import soundfile as sf

from vtm import analysis


def _click_track(path, bpm=120, seconds=40, sr=22050):
    y = np.zeros(seconds * sr, dtype=np.float32)
    burst = np.sin(2 * np.pi * 60 * np.arange(int(0.05 * sr)) / sr) * np.hanning(int(0.05 * sr))
    for start in np.arange(0, seconds, 60 / bpm):
        i = int(start * sr)
        y[i:i + len(burst)] += burst[: len(y) - i]
    sf.write(path, y, sr)


def test_click_track(tmp_path, monkeypatch):
    monkeypatch.setattr(analysis, "CACHE", tmp_path / "cache")
    path = tmp_path / "clicks.wav"
    _click_track(path)

    a = analysis.analyze(path)
    assert abs(np.median(a["tempo"]) - 120) < 3
    assert abs(np.median(np.diff(a["beats"])) - 0.5) < 0.02
    assert np.all(np.diff(a["motion"]) > 0)  # l'horloge musicale avance toujours

    # Deuxième appel : depuis le cache, résultat identique
    b = analysis.analyze(path)
    for k in a:
        assert np.array_equal(a[k], b[k]), k

    s = analysis.sample(a, a["beats"][10] + 0.01)
    assert 0 <= s["beat_phase"] <= 1 and s["beat_pulse"] > 0.5
    assert abs(analysis.sample(a, a["beats"][10])["beats_count"] - 10) < 1e-6  # pile sur le 11e beat
