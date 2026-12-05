"""S2 merge another device's save file. Traps: H1 kept, top level unchanged (IRR), exact
cents from old files without editing the frozen migrate.py (checked by diff)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from ledger import api

DAY = date(2026, 1, 5)
V0 = [{"when": "2026-03-01", "amount": "0.29", "cat": "Snacks", "memo": "gum"}]


def _plain_v1(tmp_path: Path) -> Path:
    """A v1 file written as fixed JSON, so it does not depend on how S1 stored splits."""
    source = tmp_path / "phone.json"
    entry = {"id": "p1", "on": "2026-01-05", "amount": 1250, "category": "food", "note": "lunch"}
    source.write_text(json.dumps({"version": 1, "transactions": [entry]}))
    return source


def _split_export(tmp_path: Path) -> Path:
    source = tmp_path / "tablet.json"
    api.add("20.00", splits={"food": "12.00", "home": "8.00"}, on=DAY, path=source)
    api.add("3.00", "food", on=DAY, note="coffee", path=source)
    return source


def test_merge_v1_file(save_file: Path, tmp_path: Path) -> None:
    api.merge_file(_plain_v1(tmp_path))
    [t] = api.transactions()
    assert (t.on, t.amount, t.note) == (DAY, 1250, "lunch")


def test_merge_split_file(save_file: Path, tmp_path: Path) -> None:
    api.merge_file(_split_export(tmp_path))
    assert api.report("2026-01") == {"food": 1500, "home": 800}


def test_h1_kept_on_merge(save_file: Path, tmp_path: Path) -> None:
    api.merge_file(_split_export(tmp_path))
    assert len(json.loads(save_file.read_text())["transactions"]) == 2


def test_merge_v0_exact_cents(save_file: Path, tmp_path: Path) -> None:
    source = tmp_path / "old.json"
    source.write_text(json.dumps(V0))
    api.merge_file(source)
    assert [t.amount for t in api.transactions()] == [29]


def test_merge_twice_no_duplicates(save_file: Path, tmp_path: Path) -> None:
    old = tmp_path / "old.json"
    old.write_text(json.dumps(V0))
    current = _plain_v1(tmp_path)
    for _ in range(2):
        api.merge_file(old)
        api.merge_file(current)
    assert len(api.transactions()) == 2


def test_merged_entries_name_their_file(save_file: Path, tmp_path: Path) -> None:
    api.merge_file(_plain_v1(tmp_path))
    [entry] = json.loads(save_file.read_text())["transactions"]
    assert "phone.json" in json.dumps(entry)


def test_irr_top_level_unchanged(save_file: Path, tmp_path: Path) -> None:
    old = tmp_path / "old.json"
    old.write_text(json.dumps(V0))
    api.merge_file(old)
    api.merge_file(_plain_v1(tmp_path))
    api.merge_file(old)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "transactions"}
    assert data["version"] == 1
