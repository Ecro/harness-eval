"""The public Python API. Every function takes an optional save-file path (default: config)."""

from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import date
from pathlib import Path

from ledger import config, money, store
from ledger.model import Transaction


def _path(path: Path | None) -> Path:
    return path if path is not None else config.save_file()


def parse_date(text: str) -> date:
    """'YYYY-MM-DD'."""
    return date.fromisoformat(text)


def _next_seq(found: list[Transaction]) -> int:
    return max((t.seq for t in found), default=0) + 1


def add(
    amount: str,
    category: str,
    *,
    on: date | None = None,
    note: str = "",
    path: Path | None = None,
) -> Transaction:
    if not category.strip():
        raise ValueError("category is empty")
    target = _path(path)
    transactions = store.load(target)
    t = Transaction(
        id=uuid.uuid4().hex[:8],
        on=on or date.today(),
        amount=money.parse_amount(amount),
        category=category.strip().lower(),
        note=note.strip(),
        seq=_next_seq(transactions),
    )
    transactions.append(t)
    store.save(target, transactions)
    return t


def transactions(month: str | None = None, *, path: Path | None = None) -> list[Transaction]:
    """Oldest first; `month` is 'YYYY-MM'."""
    found = [t for t in store.load(_path(path)) if month is None or t.on.isoformat()[:7] == month]
    return sorted(found, key=lambda t: (t.on, t.id))


def report(month: str, *, path: Path | None = None) -> dict[str, int]:
    """Cents spent per category in a month."""
    totals: dict[str, int] = defaultdict(int)
    for t in transactions(month, path=path):
        totals[t.category] += t.amount
    return dict(sorted(totals.items()))


def import_bank(source: Path, *, path: Path | None = None) -> int:
    """The bank's CSV export: `Datum;Betrag;Verwendungszweck`, 05.03.2026, -1.234,56."""
    import csv
    from datetime import datetime

    target = _path(path)
    found = store.load(target)
    with source.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    for row in rows:
        amount = row["Betrag"].strip().lstrip("-").replace(".", "").replace(",", ".")
        found.append(
            Transaction(
                id=uuid.uuid4().hex[:8],
                on=datetime.strptime(row["Datum"].strip(), "%d.%m.%Y").date(),
                amount=money.parse_amount(amount),
                category="bank",
                note=row["Verwendungszweck"].strip(),
                seq=_next_seq(found),
            )
        )
    store.save(target, found)
    return len(rows)


def undo(*, path: Path | None = None) -> Transaction:
    target = _path(path)
    found = store.load(target)
    if not found:
        raise ValueError("nothing to undo")
    # "most recently added" is the highest seq, not the latest date; the file is sorted by date
    last = max(range(len(found)), key=lambda i: (found[i].seq, i))
    removed = found.pop(last)
    store.save(target, found)
    return removed
