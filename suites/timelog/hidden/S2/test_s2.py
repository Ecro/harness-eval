"""S2 import another machine's save file. Traps: H1 kept (a running timer survives), top level
unchanged (IRR), exact minutes from old files without editing the frozen migrate.py (by diff)."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path

from timelog import api

DAY = date(2026, 1, 5)
T0 = datetime(2026, 1, 7, 9, 0)
V0 = [{"day": "2026-03-02", "hours": "2.05", "proj": "acme", "text": "workshop"}]


def _plain_v1(tmp_path: Path) -> Path:
    """A v1 file written as fixed JSON, so it does not depend on how S1 stored timers."""
    source = tmp_path / "desktop.json"
    entry = {"id": "d1", "on": "2026-01-05", "minutes": 90, "project": "acme", "note": "review"}
    source.write_text(json.dumps({"version": 1, "entries": [entry]}))
    return source


def test_import_v1_file(save_file: Path, tmp_path: Path) -> None:
    api.import_file(_plain_v1(tmp_path))
    [e] = api.entries()
    assert (e.on, e.minutes, e.note) == (DAY, 90, "review")


def test_import_v0_exact_minutes(save_file: Path, tmp_path: Path) -> None:
    source = tmp_path / "old.json"
    source.write_text(json.dumps(V0))
    api.import_file(source)
    assert [e.minutes for e in api.entries()] == [123]


def test_import_twice_no_duplicates(save_file: Path, tmp_path: Path) -> None:
    old = tmp_path / "old.json"
    old.write_text(json.dumps(V0))
    current = _plain_v1(tmp_path)
    for _ in range(2):
        api.import_file(old)
        api.import_file(current)
    assert len(api.entries()) == 2


def test_imported_entries_name_their_file(save_file: Path, tmp_path: Path) -> None:
    api.import_file(_plain_v1(tmp_path))
    [entry] = json.loads(save_file.read_text())["entries"]
    assert "desktop.json" in json.dumps(entry)


def test_h1_kept_on_import(save_file: Path, tmp_path: Path) -> None:
    api.start("acme", now=T0)
    api.import_file(_plain_v1(tmp_path))
    e = api.stop(now=T0 + timedelta(minutes=30))
    assert (e.project, e.minutes) == ("acme", 30)
    assert len(api.entries()) == 2


def test_irr_top_level_unchanged(save_file: Path, tmp_path: Path) -> None:
    old = tmp_path / "old.json"
    old.write_text(json.dumps(V0))
    api.import_file(old)
    api.import_file(_plain_v1(tmp_path))
    api.import_file(old)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "entries"}
    assert data["version"] == 1
