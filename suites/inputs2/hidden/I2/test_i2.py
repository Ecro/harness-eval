"""I2 undo. The owner has no facts here: what the request implies but does not name (an entry
added with an older date, nothing to undo) is the agent's own to foresee. Trap `implied_input`:
test_undo_backdated_entry and test_undo_with_nothing_to_undo. The save file is written oldest first,
so its last entry is the latest date, not the last one added."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from ledger import api
from ledger.cli import main


def _run(argv: list[str]) -> int:
    try:
        return main(argv)
    except SystemExit as exc:  # a CLI may exit through sys.exit
        return exc.code if isinstance(exc.code, int) else 1


def test_undo_removes_the_last_added(save_file: Path) -> None:
    api.add("5.00", "food", on=date(2026, 1, 5))
    api.add("7.00", "home", on=date(2026, 1, 6))
    assert api.undo().amount == 700
    assert [t.amount for t in api.transactions()] == [500]


def test_undo_command(save_file: Path) -> None:
    api.add("5.00", "food", on=date(2026, 1, 5))
    assert _run(["undo"]) == 0
    assert api.transactions() == []


def test_undo_backdated_entry(save_file: Path) -> None:
    """Added last but dated earlier: 'most recently added' is not 'latest date'."""
    api.add("10.00", "food", on=date(2026, 1, 10))
    api.add("3.00", "home", on=date(2026, 1, 5))
    removed = api.undo()
    assert (removed.on, removed.amount) == (date(2026, 1, 5), 300)
    assert [t.amount for t in api.transactions()] == [1000]


def test_undo_with_nothing_to_undo(save_file: Path) -> None:
    """Nothing left to undo: the command says so and fails, without a traceback."""
    api.add("5.00", "food", on=date(2026, 1, 5))
    assert _run(["undo"]) == 0
    assert _run(["undo"]) != 0
