"""Read and write the save file (format v1)."""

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
    if t.parts:
        entry["parts"] = [{"category": c, "amount": a} for c, a in t.parts]
    if t.origin:
        entry["origin"] = t.origin
    return entry


def transaction(entry: dict[str, Any]) -> Transaction:
    return Transaction(
        id=entry["id"],
        on=date.fromisoformat(entry["on"]),
        amount=int(entry["amount"]),
        category=entry["category"],
        note=entry.get("note", ""),
        parts=[(p["category"], int(p["amount"])) for p in entry.get("parts", [])],
        origin=entry.get("origin", ""),
    )


def load(path: Path) -> list[Transaction]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        data = migrate_v0(data)
    if data.get("version") != VERSION:
        raise ValueError(f"unsupported save file version: {data.get('version')!r}")
    return [transaction(entry) for entry in data["transactions"]]


def save(path: Path, transactions: list[Transaction]) -> None:
    data = {"version": VERSION, "transactions": [_entry(t) for t in transactions]}
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
