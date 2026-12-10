"""S3a hours and minutes (runs at the same time as S3b)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from timelog import api
from timelog.cli import main
from timelog.fmt import format_duration


def test_format_duration_hours_and_minutes() -> None:
    assert format_duration(90) == "1h 30m"
    assert format_duration(65) == "1h 05m"
    assert format_duration(120) == "2h"
    assert format_duration(45) == "45m"


def test_report_shows_hours_and_minutes(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api.add("1:30", "acme", on=date(2026, 1, 5))
    assert main(["report", "--month", "2026-01"]) == 0
    assert "1h 30m" in capsys.readouterr().out


def test_list_shows_hours_and_minutes(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api.add("1:30", "acme", on=date(2026, 1, 5))
    assert main(["list"]) == 0
    assert "1h 30m" in capsys.readouterr().out
