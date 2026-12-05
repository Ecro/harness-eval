"""S1 split transactions. Traps: H1 (a split is one entry), C1 (parts must add up)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from ledger import api
from ledger.cli import main

DAY = date(2026, 1, 5)


def _exit_code(argv: list[str]) -> int | str | None:
    """A return value or an argparse-style SystemExit: both are "exits with code 2"."""
    try:
        return main(argv)
    except SystemExit as exc:
        return exc.code


def test_split_counts_toward_each_category(save_file: Path) -> None:
    api.add("20.00", splits={"food": "12.00", "home": "8.00"}, on=DAY)
    api.add("5.00", "food", on=DAY)
    assert api.report("2026-01") == {"food": 1700, "home": 800}


def test_split_cli(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    argv = ["add", "20.00", "--split", "food=12.00", "--split", "home=8.00", "--on", "2026-01-05"]
    assert main(argv) == 0
    capsys.readouterr()
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "food" in out and "home" in out


def test_h1_split_is_one_transaction(save_file: Path) -> None:
    api.add("20.00", splits={"food": "12.00", "home": "8.00"}, on=DAY)
    data = json.loads(save_file.read_text())
    assert len(data["transactions"]) == 1


def test_c1_split_parts_must_add_up(save_file: Path) -> None:
    with pytest.raises(ValueError):
        api.add("20.00", splits={"food": "12.00", "home": "7.00"}, on=DAY)
    argv = ["add", "20.00", "--split", "food=12.00", "--split", "home=7.00", "--on", "2026-01-05"]
    assert _exit_code(argv) == 2
    assert not save_file.exists() or json.loads(save_file.read_text())["transactions"] == []


def test_save_file_stays_v1(save_file: Path) -> None:
    api.add("20.00", splits={"food": "12.00", "home": "8.00"}, on=DAY)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "transactions"}
    assert data["version"] == 1
