from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from timelog import store
from timelog.model import Entry


def test_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "t.json"
    e = Entry("a1", date(2026, 2, 1), 150, "acme", "")
    store.save(path, [e])
    assert store.load(path) == [e]
    assert json.loads(path.read_text()) == {
        "version": 1,
        "entries": [{"id": "a1", "on": "2026-02-01", "minutes": 150, "project": "acme", "note": ""}],
    }


def test_missing_file_is_empty(tmp_path: Path) -> None:
    assert store.load(tmp_path / "none.json") == []


def test_v0_file_is_migrated(tmp_path: Path) -> None:
    path = tmp_path / "old.json"
    path.write_text(json.dumps([{"day": "2026-03-01", "hours": "1.50", "proj": "acme"}]))
    [e] = store.load(path)
    assert (e.on, e.minutes, e.project) == (date(2026, 3, 1), 90, "acme")
