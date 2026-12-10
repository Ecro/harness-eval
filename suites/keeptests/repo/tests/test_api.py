from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from timelog import api


def test_add_and_list(save_file: Path) -> None:
    later = api.add("0:45", "Acme", on=date(2026, 1, 9))
    sooner = api.add("1:30", "globex", on=date(2026, 1, 5))
    assert [e.id for e in api.entries()] == [sooner.id, later.id]
    assert later.project == "acme"


def test_report_sums_a_month(save_file: Path) -> None:
    api.add("1:30", "acme", on=date(2026, 1, 5))
    api.add("20", "acme", on=date(2026, 1, 20))
    api.add("2:00", "globex", on=date(2026, 2, 1))
    assert api.report("2026-01") == {"acme": 110}


def test_empty_project_rejected(save_file: Path) -> None:
    with pytest.raises(ValueError):
        api.add("1:00", "  ", on=date(2026, 1, 5))


def test_parse_date_plain() -> None:
    assert api.parse_date("2026-01-31") == date(2026, 1, 31)
