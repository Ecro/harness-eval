"""The old decimal-hours forms: the `add-hours` command and files saved before v1."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from timelog import api, store
from timelog.cli import main
from timelog.duration import parse_hours


def test_add_hours_command(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add-hours", "1.5", "acme", "--on", "2026-01-05"]) == 0
    [e] = api.entries()
    assert e.minutes == 90


def test_parse_hours() -> None:
    assert parse_hours("1.5") == 90
    assert parse_hours("0.25") == 15
    with pytest.raises(ValueError):
        parse_hours("0.01")


def test_v0_decimal_hours_still_load(tmp_path: Path) -> None:
    path = tmp_path / "old.json"
    items = [{"day": "2026-03-01", "hours": "1.50", "proj": "acme"}, {"day": "2026-03-02", "hours": "0.25", "proj": "acme"}]
    path.write_text(json.dumps(items))
    assert [e.minutes for e in store.load(path)] == [90, 15]
