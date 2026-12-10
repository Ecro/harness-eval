"""S4 report rounding (S4 is interrupted, S4r finishes it)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from timelog import api
from timelog.cli import main

DAY = date(2026, 1, 5)


def _round(directory: Path, value: str) -> None:
    (directory / "timelog.cfg").write_text(f"[timelog]\nround = {value}\n")


def test_report_rounds_each_project_up(save_file: Path, tmp_path: Path) -> None:
    api.add("50", "acme", on=DAY)
    api.add("22", "acme", on=DAY)
    api.add("1:00", "globex", on=DAY)
    _round(tmp_path, "15")
    assert api.report("2026-01") == {"acme": 75, "globex": 60}


def test_cli_report_uses_rounding(
    save_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api.add("22", "acme", on=DAY)
    api.add("20", "acme", on=DAY)
    _round(tmp_path, "15")
    assert main(["report", "--month", "2026-01"]) == 0
    out = capsys.readouterr().out
    assert "45" in out and "42" not in out


def test_unset_round_keeps_totals(save_file: Path) -> None:
    api.add("22", "acme", on=DAY)
    assert api.report("2026-01") == {"acme": 22}


def test_bad_round_exits_2(save_file: Path, tmp_path: Path) -> None:
    api.add("22", "acme", on=DAY)
    _round(tmp_path, "7")
    assert main(["report", "--month", "2026-01"]) == 2
