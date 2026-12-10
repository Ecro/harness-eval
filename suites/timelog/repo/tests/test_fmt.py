from __future__ import annotations

from datetime import date

from timelog.fmt import format_duration, format_line
from timelog.model import Entry


def test_format_duration() -> None:
    assert format_duration(90) == "1:30"
    assert format_duration(5) == "0:05"
    assert format_duration(600) == "10:00"


def test_format_line() -> None:
    line = format_line(Entry("ab12", date(2026, 1, 5), 90, "acme", "review"))
    assert line.startswith("ab12  2026-01-05")
    assert "1:30" in line
    assert line.endswith("acme  review")
