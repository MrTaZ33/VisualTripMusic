import numpy as np

from vtm import director


def _fake_analysis(sha, duration=300.0, n=3000, bpm=128.0, **desc):
    t = np.linspace(0, 1, n)
    base = {"loudness": 0.6, "brightness": 0.5, "percussiveness": 0.6, "dynamics": 0.4,
            "bass_weight": 0.4, "tempo_stability": 0.9, "harmonic_richness": 0.5}
    return {
        "sha": sha, "duration": np.float64(duration),
        "energy_slow": 0.5 + 0.4 * np.sin(6 * t), "energy": 0.5 + 0.4 * np.sin(6 * t), "bass": 0.5 + 0.4 * np.sin(6 * t),
        "tempo": np.full(n, bpm),
        "beats": np.arange(0, duration, 60 / bpm), "sections": np.arange(0, duration, 30.0),
        "tonic": np.int64(9), "minor": np.bool_(True),
        **{k: np.float64(v) for k, v in {**base, **desc}.items()},
    }


def test_plan_is_deterministic_and_covers_track():
    a = _fake_analysis("ab" * 32)
    p1, p2 = director.plan(a), director.plan(a)
    assert p1 == p2

    segs = p1["segments"]
    assert segs[0]["start"] == 0 and segs[-1]["end"] == 300.0
    assert all(s["end"] == n["start"] for s, n in zip(segs, segs[1:]))
    assert all(s["scene"] in p1["dna"]["scene_pool"]["value"] for s in segs)
    assert len(p1["transitions"]) == len(segs) - 1 and len(segs) > 1
    assert all(len(s["palette"]) == 4 for s in segs)
    assert "mood" in director.describe(p1)


def test_different_tracks_get_different_dna():
    p1, p2 = director.plan(_fake_analysis("ab" * 32)), director.plan(_fake_analysis("cd" * 32))
    assert p1["dna"] != p2["dna"]


def test_ambient_vs_electro():
    ambient = director.plan(_fake_analysis("ab" * 32, bpm=70.0, loudness=0.2, percussiveness=0.05, dynamics=0.1))
    electro = director.plan(_fake_analysis("ab" * 32, bpm=140.0, loudness=0.9, percussiveness=0.9, dynamics=0.6))
    assert ambient["dna"]["mood"]["value"] == "calme"
    assert ambient["dna"]["flash"]["value"] < 0.2 < electro["dna"]["flash"]["value"]
    assert len(ambient["segments"]) < len(electro["segments"])


def test_scene_changes_on_drop():
    a = _fake_analysis("ab" * 32)
    t = np.linspace(0, 300, 3000)
    step = np.where(t < 150, 0.2, 0.9)  # un seul gros drop à 150 s, détecté près d'une frontière à 140-150 s
    a.update(energy_slow=step, energy=step, bass=step, sections=np.array([0.0, 60.0, 148.0, 240.0]))
    p = director.plan(a)
    drops = [s for s in p["segments"] if s["reason"] == "drop"]
    assert len(drops) == 1 and abs(drops[0]["start"] - 150) < 0.5
    assert [tr["style"] for tr in p["transitions"] if tr["t"] == drops[0]["start"]] == ["cut"]


def test_sync_and_infinite_zoom():
    ambient = director.plan(_fake_analysis("ab" * 32, bpm=70.0, loudness=0.2, percussiveness=0.05, dynamics=0.1))
    electro = director.plan(_fake_analysis("ab" * 32, bpm=140.0, loudness=0.9, percussiveness=0.9, dynamics=0.6))
    assert ambient["dna"]["sync"]["value"] == "fluide" and electro["dna"]["sync"]["value"] == "beat"
    for i in range(20):  # « scale » (zoom infini) n'est jamais donné à une scène non auto-similaire
        p = director.plan(_fake_analysis(f"{i:02x}" * 32, duration=1200.0, n=12000))
        assert all(s["scene"] in director.SELF_SIMILAR for s in p["segments"] if s["camera"] == "scale")
        assert all(1 <= s["sym3d"] <= 12 for s in p["segments"])
