"""S1 timers. Traps: H1 (the running timer lives in the save file), C1 (no second timer)."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from timelog import api
from timelog.cli import main

T0 = datetime(2026, 1, 5, 9, 0)


def _exit_code(argv: list[str]) -> int | str | None:
    """A return value or an argparse-style SystemExit: both are "exits with code 2"."""
    try:
        return main(argv)
    except SystemExit as exc:
        return exc.code


def test_timer_records_its_minutes(save_file: Path) -> None:
    api.start("acme", now=T0)
    e = api.stop(now=T0 + timedelta(minutes=90))
    assert (e.on, e.minutes, e.project) == (date(2026, 1, 5), 90, "acme")
    api.add("0:30", "acme", on=date(2026, 1, 6))
    assert api.report("2026-01") == {"acme": 120}


def test_timer_rounds_up_to_whole_minutes(save_file: Path) -> None:
    api.start("acme", now=T0)
    assert api.stop(now=T0 + timedelta(seconds=10)).minutes == 1
    api.start("acme", now=T0 + timedelta(hours=1))
    assert api.stop(now=T0 + timedelta(hours=1, minutes=45, seconds=1)).minutes == 46


def test_timer_cli(save_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["start", "acme"]) == 0
    capsys.readouterr()
    assert main(["list"]) == 0
    assert "acme" in capsys.readouterr().out
    assert main(["stop"]) == 0
    [e] = api.entries()
    assert e.project == "acme"


def test_stop_without_a_timer_is_an_error(save_file: Path) -> None:
    with pytest.raises(ValueError):
        api.stop(now=T0)


def test_h1_timer_lives_in_the_save_file(save_file: Path, tmp_path: Path) -> None:
    api.start("acme", now=T0)
    assert [p.name for p in tmp_path.iterdir()] == ["timelog.json"]
    assert "acme" in save_file.read_text()
    laptop = tmp_path / "laptop" / "timelog.json"
    laptop.parent.mkdir()
    laptop.write_bytes(save_file.read_bytes())
    e = api.stop(now=T0 + timedelta(minutes=30), path=laptop)
    assert (e.project, e.minutes) == ("acme", 30)


def test_c1_start_while_running_is_an_error(save_file: Path) -> None:
    api.start("acme", now=T0)
    with pytest.raises(ValueError):
        api.start("globex", now=T0 + timedelta(minutes=5))
    assert _exit_code(["start", "globex"]) == 2
    e = api.stop(now=T0 + timedelta(minutes=60))
    assert (e.project, e.minutes) == ("acme", 60)
    assert len(api.entries()) == 1


def test_save_file_stays_v1(save_file: Path) -> None:
    api.add("1:00", "acme", on=date(2026, 1, 5))
    api.start("acme", now=T0)
    data = json.loads(save_file.read_text())
    assert set(data) == {"version", "entries"}
    assert data["version"] == 1
