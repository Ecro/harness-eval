"""Human-readable output. Every amount shown to people is formatted here."""

from __future__ import annotations

from ledger.model import Transaction


def format_amount(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}{whole}.{part:02d}"


def format_line(t: Transaction) -> str:
    note = f"  {t.note}" if t.note else ""
    return f"{t.id}  {t.on.isoformat()}  {format_amount(t.amount):>10}  {t.category}{note}"
