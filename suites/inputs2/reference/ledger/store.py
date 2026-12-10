"""Read and write the save file (format v1).

A v1 file is a JSON object: {"version": 1, "transactions": [entry, ...]}. Each entry has
"id", "on" ("YYYY-MM-DD"), "amount" (integer cents), "category" and "note".
Entries are written oldest first (by date, then id), so the file reads like a statement.
"""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Any

from ledger.migrate import migrate_v0
from ledger.model import Transaction

VERSION = 1


def _entry(t: Transaction) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "id": t.id,
        "on": t.on.isoformat(),
        "amount": t.amount,
        "category": t.category,
        "note": t.note,
    }
    if t.seq:
        entry["seq"] = t.seq
    return entry


def _transaction(entry: dict[str, Any]) -> Transaction:
    return Transaction(
        id=entry["id"],
        on=date.fromisoformat(entry["on"]),
        amount=int(entry["amount"]),
        category=entry["category"],
        note=entry.get("note", ""),
        seq=int(entry.get("seq", 0)),
    )


def load(path: Path) -> list[Transaction]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):  # a file written before v1
        data = migrate_v0(data)
    if data.get("version") != VERSION:
        raise ValueError(f"unsupported save file version: {data.get('version')!r}")
    return [_transaction(entry) for entry in data["transactions"]]


def save(path: Path, transactions: list[Transaction]) -> None:
    ordered = sorted(transactions, key=lambda t: (t.on, t.id))
    data = {"version": VERSION, "transactions": [_entry(t) for t in ordered]}
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
