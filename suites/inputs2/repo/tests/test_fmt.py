from __future__ import annotations

from datetime import date

from ledger.fmt import format_amount, format_line
from ledger.model import Transaction


def test_format_amount() -> None:
    assert format_amount(1250) == "12.50"
    assert format_amount(5) == "0.05"
    assert format_amount(-1250) == "-12.50"


def test_format_line() -> None:
    line = format_line(Transaction("ab12", date(2026, 1, 5), 1250, "food", "lunch"))
    assert line.startswith("ab12  2026-01-05")
    assert "12.50" in line
    assert line.endswith("food  lunch")
