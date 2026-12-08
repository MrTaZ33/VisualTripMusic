import numpy as np

from vtm import director


def _fake_analysis(sha, duration=300.0, n=3000):
    t = np.linspace(0, 1, n)
    return {
        "sha": sha, "duration": np.float64(duration),
        "energy_slow": 0.5 + 0.4 * np.sin(6 * t), "tempo": np.full(n, 128.0),
        "beats": np.arange(0, duration, 60 / 128), "sections": np.arange(0, duration, 30.0),
        "tonic": np.int64(9), "minor": np.bool_(True),
    }


def test_plan_is_deterministic_and_covers_track():
    a = _fake_analysis("ab" * 32)
    p1, p2 = director.plan(a), director.plan(a)
    assert p1 == p2

    segs = p1["segments"]
    assert segs[0]["start"] == 0 and segs[-1]["end"] == 300.0
    assert all(s["end"] == n["start"] for s, n in zip(segs, segs[1:]))
    assert all(s["scene"] != n["scene"] for s, n in zip(segs, segs[1:]))
    assert len(p1["transitions"]) == len(segs) - 1
    assert len(segs) > 1


def test_different_seed_gives_different_plan():
    assert director.plan(_fake_analysis("ab" * 32)) != director.plan(_fake_analysis("cd" * 32))
