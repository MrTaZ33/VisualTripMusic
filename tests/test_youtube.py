from vtm import youtube


def test_history_dedup_most_recent_first(tmp_path, monkeypatch):
    monkeypatch.setattr(youtube, "HISTORY", tmp_path / "history.json")
    youtube._remember("u1", {"id": "a", "title": "A"}, "downloads/a.flac")
    youtube._remember("u2", {"id": "b", "title": "B", "channel": "Chaîne B"}, "downloads/b.flac")
    youtube._remember("u1bis", {"id": "a", "title": "A"}, "downloads/a.flac")
    h = youtube.history()
    assert [e["id"] for e in h] == ["a", "b"]
    assert h[0]["url"] == "u1bis"
    assert h[1]["channel"] == "Chaîne B" and h[0]["channel"] == ""
