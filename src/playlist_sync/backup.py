"""Copy config.toml to a backed-up folder (PLAYLIST_SYNC_BACKUP_DIR) whenever it changes.

config.toml stays out of Git because the repository is public, so it has no history of its own.
The folder keeps `config.toml`, always the latest, plus one dated copy per day it changed.
"""
from __future__ import annotations

import socket
from datetime import datetime
from pathlib import Path


def backup_config(home: Path, dest: Path, now: datetime | None = None, machine: str | None = None) -> Path | None:
    """The dated copy written, or None when the latest backup already matches."""
    data = (home / "config.toml").read_bytes()
    latest = dest / "config.toml"
    if latest.exists() and latest.read_bytes() == data:
        return None
    dest.mkdir(parents=True, exist_ok=True)
    now = now or datetime.now()
    machine = (machine or socket.gethostname()).lower()
    dated = dest / f"config_{now:%Y-%m-%d}_{machine}.toml"
    dated.write_bytes(data)
    latest.write_bytes(data)
    return dated
