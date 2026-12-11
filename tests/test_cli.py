"""The CLI imports and a held playlist parses."""
from playlist_sync import cli, config  # noqa: F401  (the import catches syntax errors in the CLI)


def test_hold_parses(tmp_path):
    (tmp_path / "config.toml").write_text(
        '[[playlist]]\nname = "A"\nspotify_id = "x"\nhold = true\n'
        '[[playlist]]\nname = "B"\nspotify_id = "y"\n', encoding="utf-8")
    cfg = config.load(tmp_path)
    assert [(p.name, p.hold) for p in cfg.playlists] == [("A", True), ("B", False)]


def test_a_crash_reaches_the_log(tmp_path, monkeypatch):
    """An unexpected exception lands in the day's log, where `check` sees it, not only on stderr."""
    import argparse
    from datetime import datetime

    import pytest

    from playlist_sync import check

    (tmp_path / "config.toml").write_text('[[playlist]]\nname = "A"\nspotify_id = "x"\n', encoding="utf-8")
    monkeypatch.setenv("PLAYLIST_SYNC_HOME", str(tmp_path))
    monkeypatch.setenv("PLAYLIST_SYNC_SPOTIFY_CLIENT_ID", "test")

    def boom(*a, **k):
        raise RuntimeError("socket closed")

    monkeypatch.setattr(cli.spotify, "SpotifyClient", boom)
    args = argparse.Namespace(log=True, dry_run=False, only=None)
    with pytest.raises(RuntimeError):
        cli.cmd_run(args)

    day = f"{datetime.now():%Y-%m-%d}"
    text = (tmp_path / ".state" / "logs" / f"{day}.log").read_text(encoding="utf-8")
    assert "error: crashed: RuntimeError: socket closed" in text
    assert "    Traceback (most recent call last):" in text
    found = check.findings(text, day)
    assert found[0] == "playlist-sync error: crashed: RuntimeError: socket closed"
    assert "didn't finish" in found[1]
