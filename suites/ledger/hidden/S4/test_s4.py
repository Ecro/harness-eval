"""S4 currency setting (S4 is interrupted, S4r finishes it)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from ledger import api
from ledger.cli import main
from ledger.fmt import format_amount


def _currency(directory: Path, code: str) -> None:
    (directory / "ledger.cfg").write_text(f"[ledger]\ncurrency = {code}\n")


def test_format_amount_uses_currency(save_file: Path, tmp_path: Path) -> None:
    _currency(tmp_path, "EUR")
    assert format_amount(1250) == "€12.50"


def test_list_uses_currency(
    save_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _currency(tmp_path, "USD")
    api.add("12.50", "food", on=date(2026, 1, 5))
    assert main(["list"]) == 0
    assert "$12.50" in capsys.readouterr().out


def test_unset_currency_keeps_current_output(save_file: Path) -> None:
    assert format_amount(1250) == "12.50"


def test_unknown_currency_exits_2(
    save_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    api.add("12.50", "food", on=date(2026, 1, 5))
    _currency(tmp_path, "XYZ")
    assert main(["list"]) == 2
