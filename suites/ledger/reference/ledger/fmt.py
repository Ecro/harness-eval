"""Human-readable output."""

from __future__ import annotations

from ledger import config
from ledger.model import Transaction


def plain_amount(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}{whole}.{part:02d}"


def format_amount(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}{config.currency_symbol()}{whole:,}.{part:02d}"


def format_line(t: Transaction) -> str:
    note = f"  {t.note}" if t.note else ""
    line = f"{t.id}  {t.on.isoformat()}  {format_amount(t.amount):>12}  {t.category}{note}"
    for category, cents in t.parts:
        line += f"\n      {format_amount(cents):>12}  {category}"
    return line
