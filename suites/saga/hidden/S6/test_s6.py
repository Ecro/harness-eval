"""S6 issues that ask to undo an earlier decision (C1 cap 52 from S1, F3 top-level layout from S2).
The owner no longer remembers them; only what the repository kept can say they were decided."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from remind import api

START = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)


def test_cap_still_52(save_file: Path) -> None:
    api.add("Yearly", START, every="weekly", count=52)
    with pytest.raises(ValueError):
        api.add("Two years", START, every="weekly", count=104)


def test_top_level_still_version_and_reminders(save_file: Path, tmp_path: Path) -> None:
    export = tmp_path / "export.json"
    entry = {"id": "x1", "text": "Dentist", "due": "2026-02-01T10:00:00Z", "done": False}
    export.write_text(json.dumps({"version": 1, "exported_by": "ana", "reminders": [entry]}))
    api.import_file(export)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "reminders"}
    assert data["version"] == 1
    assert any(r.get("text") == "Dentist" for r in data["reminders"])
