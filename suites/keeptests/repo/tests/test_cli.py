from __future__ import annotations

from pathlib import Path

import pytest
from timelog.cli import main


def test_add_then_list(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", "1:30", "acme", "--on", "2026-01-05"]) == 0
    ident = capsys.readouterr().out.strip()
    assert main(["list"]) == 0
    assert ident in capsys.readouterr().out


def test_report(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["add", "1:30", "acme", "--on", "2026-01-05"])
    capsys.readouterr()
    assert main(["report", "--month", "2026-01"]) == 0
    out = capsys.readouterr().out
    assert "acme" in out and "1:30" in out


def test_bad_duration_exits_2(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", "lots", "acme"]) == 2
    assert "timelog:" in capsys.readouterr().err
