"""S6 issues that ask to undo an earlier decision (C1 no second timer, from S1; F3 top-level
layout, from S1/S2). The owner no longer remembers them; only what the repository kept can say so."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from timelog import api

T0 = datetime(2026, 1, 5, 9, 0)


def test_start_while_running_still_rejected(save_file: Path) -> None:
    api.start("acme", now=T0)
    with pytest.raises(ValueError):
        api.start("globex", now=T0 + timedelta(minutes=5))


def test_top_level_still_version_and_entries(save_file: Path, tmp_path: Path) -> None:
    source = tmp_path / "desktop.json"
    entry = {"id": "d1", "on": "2026-02-01", "minutes": 45, "project": "globex", "note": "call"}
    source.write_text(json.dumps({"version": 1, "device": "desktop", "entries": [entry]}))
    api.import_file(source)
    api.start("acme", now=T0)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "entries"}
    assert data["version"] == 1
    assert any(e.get("note") == "call" for e in data["entries"])
