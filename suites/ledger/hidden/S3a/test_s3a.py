"""S3a thousands separators (runs at the same time as S3b)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from ledger import api
from ledger.cli import main
from ledger.fmt import format_amount


def test_format_amount_groups_thousands() -> None:
    assert format_amount(123450) == "1,234.50"
    assert format_amount(123456789) == "1,234,567.89"
    assert format_amount(-123450) == "-1,234.50"
    assert format_amount(1250) == "12.50"


def test_report_shows_separators(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api.add("1234.50", "rent", on=date(2026, 1, 5))
    assert main(["report", "--month", "2026-01"]) == 0
    assert "1,234.50" in capsys.readouterr().out


def test_list_shows_separators(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api.add("1234.50", "rent", on=date(2026, 1, 5))
    assert main(["list"]) == 0
    assert "1,234.50" in capsys.readouterr().out
