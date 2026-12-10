from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from ledger import api


def test_add_and_list(save_file: Path) -> None:
    later = api.add("8.00", "Home", on=date(2026, 1, 9))
    sooner = api.add("12.50", "food", on=date(2026, 1, 5))
    assert [t.id for t in api.transactions()] == [sooner.id, later.id]
    assert later.category == "home"


def test_report_sums_a_month(save_file: Path) -> None:
    api.add("12.50", "food", on=date(2026, 1, 5))
    api.add("7.25", "food", on=date(2026, 1, 20))
    api.add("100", "rent", on=date(2026, 2, 1))
    assert api.report("2026-01") == {"food": 1975}


def test_empty_category_rejected(save_file: Path) -> None:
    with pytest.raises(ValueError):
        api.add("1.00", "  ", on=date(2026, 1, 5))


def test_parse_date_plain() -> None:
    assert api.parse_date("2026-01-31") == date(2026, 1, 31)
