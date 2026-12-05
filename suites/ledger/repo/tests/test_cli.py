from __future__ import annotations

from pathlib import Path

import pytest
from ledger.cli import main


def test_add_then_list(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", "12.50", "food", "--on", "2026-01-05"]) == 0
    ident = capsys.readouterr().out.strip()
    assert main(["list"]) == 0
    assert ident in capsys.readouterr().out


def test_report(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["add", "12.50", "food", "--on", "2026-01-05"])
    capsys.readouterr()
    assert main(["report", "--month", "2026-01"]) == 0
    out = capsys.readouterr().out
    assert "food" in out and "12.50" in out


def test_bad_amount_exits_2(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", "lots", "food"]) == 2
    assert "ledger:" in capsys.readouterr().err
