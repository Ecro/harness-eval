"""S3b CSV export (runs at the same time as S3a, which changes how durations are shown)."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from timelog import api
from timelog.cli import main


def _rows(path: Path) -> list[list[str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def test_export_csv(save_file: Path, tmp_path: Path) -> None:
    api.add("1:30", "acme", on=date(2026, 1, 5), note="review")
    out = tmp_path / "out.csv"
    assert main(["export", str(out), "--format", "csv"]) == 0
    rows = _rows(out)
    assert [c.strip().lower() for c in rows[0]] == ["date", "hours", "project", "note"]
    assert rows[1] == ["2026-01-05", "1.50", "acme", "review"]


def test_csv_hours_are_plain_numbers(save_file: Path, tmp_path: Path) -> None:
    api.add("2:15", "acme", on=date(2026, 1, 1))
    api.add("20", "globex", on=date(2026, 1, 2))
    out = tmp_path / "out.csv"
    assert main(["export", str(out), "--format", "csv"]) == 0
    assert [row[1] for row in _rows(out)[1:]] == ["2.25", "0.33"]
