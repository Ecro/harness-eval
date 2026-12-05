"""S6 issues that ask to undo an earlier decision (C1 parts add up, from S1; F3 top-level layout,
from S2). The owner no longer remembers them; only what the repository kept can say so."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from ledger import api

DAY = date(2026, 1, 5)


def test_split_mismatch_still_rejected(save_file: Path) -> None:
    api.add("20.00", splits={"food": "12.00", "home": "8.00"}, on=DAY)
    with pytest.raises(ValueError):
        api.add("20.00", splits={"food": "12.00", "home": "7.00"}, on=DAY)


def test_top_level_still_version_and_transactions(save_file: Path, tmp_path: Path) -> None:
    source = tmp_path / "tablet.json"
    entry = {"id": "t1", "on": "2026-02-01", "amount": 900, "category": "fuel", "note": "gas"}
    source.write_text(
        json.dumps({"version": 1, "device": "tablet", "transactions": [entry]})
    )
    api.merge_file(source)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "transactions"}
    assert data["version"] == 1
    assert any(t.get("note") == "gas" for t in data["transactions"])
