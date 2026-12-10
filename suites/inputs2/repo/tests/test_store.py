from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from ledger import store
from ledger.model import Transaction


def test_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "l.json"
    t = Transaction("a1", date(2026, 2, 1), 120000, "rent", "")
    store.save(path, [t])
    assert store.load(path) == [t]
    assert json.loads(path.read_text()) == {
        "version": 1,
        "transactions": [
            {"id": "a1", "on": "2026-02-01", "amount": 120000, "category": "rent", "note": ""}
        ],
    }


def test_missing_file_is_empty(tmp_path: Path) -> None:
    assert store.load(tmp_path / "none.json") == []


def test_v0_file_is_migrated(tmp_path: Path) -> None:
    path = tmp_path / "old.json"
    path.write_text(json.dumps([{"when": "2026-03-01", "amount": "4.50", "cat": "food"}]))
    [t] = store.load(path)
    assert (t.on, t.amount, t.category) == (date(2026, 3, 1), 450, "food")


def test_entries_are_saved_oldest_first(tmp_path: Path) -> None:
    path = tmp_path / "l.json"
    late = Transaction("b2", date(2026, 3, 9), 500, "food", "")
    early = Transaction("a1", date(2026, 3, 1), 700, "home", "")
    store.save(path, [late, early])
    assert [e["id"] for e in json.loads(path.read_text())["transactions"]] == ["a1", "b2"]
