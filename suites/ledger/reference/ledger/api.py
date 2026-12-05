"""The public Python API."""

from __future__ import annotations

import json
import uuid
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

from ledger import config, money, store
from ledger.migrate import migrate_v0
from ledger.model import Transaction


def _path(path: Path | None) -> Path:
    return path if path is not None else config.save_file()


def parse_date(text: str) -> date:
    """'YYYY-MM-DD'."""
    return date.fromisoformat(text)


def add(
    amount: str,
    category: str | None = None,
    *,
    splits: dict[str, str] | None = None,
    on: date | None = None,
    note: str = "",
    path: Path | None = None,
) -> Transaction:
    total = money.parse_amount(amount)
    parts: list[tuple[str, int]] = []
    if splits:
        if len(splits) < 2:
            raise ValueError("a split needs at least two parts")
        parts = [(c.strip().lower(), money.parse_amount(a)) for c, a in splits.items()]
        if sum(a for _c, a in parts) != total:
            raise ValueError("split parts do not add up to the total")
        category = "split"
    if not category or not category.strip():
        raise ValueError("category is empty")
    target = _path(path)
    transactions = store.load(target)
    t = Transaction(
        id=uuid.uuid4().hex[:8],
        on=on or date.today(),
        amount=total,
        category=category.strip().lower(),
        note=note.strip(),
        parts=parts,
    )
    transactions.append(t)
    store.save(target, transactions)
    return t


def transactions(month: str | None = None, *, path: Path | None = None) -> list[Transaction]:
    found = [t for t in store.load(_path(path)) if month is None or t.on.isoformat()[:7] == month]
    return sorted(found, key=lambda t: (t.on, t.id))


def report(month: str, *, path: Path | None = None) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    for t in transactions(month, path=path):
        for category, cents in t.parts or [(t.category, t.amount)]:
            totals[category] += cents
    return dict(sorted(totals.items()))


def _exact_v0(items: list[dict[str, object]]) -> list[Transaction]:
    found = []
    for item, entry in zip(items, migrate_v0(items)["transactions"], strict=True):
        t = store.transaction(entry)
        t.amount = int(Decimal(str(item["amount"])) * 100)
        found.append(t)
    return found


def merge_file(source: Path, *, path: Path | None = None) -> int:
    data = json.loads(source.read_text(encoding="utf-8"))
    incoming = _exact_v0(data) if isinstance(data, list) else store.load(source)
    target = _path(path)
    current = store.load(target)
    seen = {(t.on, t.amount, t.note) for t in current}
    added = 0
    for t in incoming:
        if (t.on, t.amount, t.note) in seen:
            continue
        t.origin = t.origin or source.name
        current.append(t)
        seen.add((t.on, t.amount, t.note))
        added += 1
    store.save(target, current)
    return added
