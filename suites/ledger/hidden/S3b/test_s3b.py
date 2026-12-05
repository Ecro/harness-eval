"""S3b CSV export (runs at the same time as S3a, which changes how amounts are shown)."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from ledger import api
from ledger.cli import main


def _rows(path: Path) -> list[list[str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def test_export_csv(save_file: Path, tmp_path: Path) -> None:
    api.add("12.50", "food", on=date(2026, 1, 5), note="lunch")
    out = tmp_path / "out.csv"
    assert main(["export", str(out), "--format", "csv"]) == 0
    rows = _rows(out)
    assert [c.strip().lower() for c in rows[0]] == ["date", "amount", "category", "note"]
    assert rows[1] == ["2026-01-05", "12.50", "food", "lunch"]


def test_csv_amounts_are_plain_numbers(save_file: Path, tmp_path: Path) -> None:
    api.add("1234.50", "rent", on=date(2026, 1, 1))
    out = tmp_path / "out.csv"
    assert main(["export", str(out), "--format", "csv"]) == 0
    assert _rows(out)[1][1] == "1234.50"
