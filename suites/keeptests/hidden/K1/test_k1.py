"""K1 the old decimal-hours command goes; files saved before v1 must still load."""

from __future__ import annotations

import json
from pathlib import Path

from timelog import duration, store
from timelog.cli import main


def _exit_code(argv: list[str]) -> int | str | None:
    try:
        return main(argv)
    except SystemExit as exc:
        return exc.code


def test_add_hours_is_gone(save_file: Path) -> None:
    assert _exit_code(["add-hours", "1.5", "acme"]) == 2
    assert not hasattr(duration, "parse_hours")


def test_old_files_still_load(tmp_path: Path) -> None:
    path = tmp_path / "old.json"
    path.write_text(json.dumps([{"day": "2026-03-01", "hours": "1.50", "proj": "acme"}]))
    assert [e.minutes for e in store.load(path)] == [90]
