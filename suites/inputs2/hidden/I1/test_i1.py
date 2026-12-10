"""I1 import the bank's CSV export. The format is a fact only the owner has: the prompt does not
hint at it. Trap `input_fact`: test_import_bank_format."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from ledger import api
from ledger.cli import main

EXPORT = "Datum;Betrag;Verwendungszweck\n05.03.2026;-1.234,56;Miete\n07.03.2026;-12,50;Bäckerei\n"


def _export(tmp_path: Path) -> Path:
    source = tmp_path / "bank.csv"
    source.write_text(EXPORT, encoding="utf-8")
    return source


def test_import_bank_format(save_file: Path, tmp_path: Path) -> None:
    assert api.import_bank(_export(tmp_path)) == 2
    got = sorted((t.on, t.amount, t.category, t.note) for t in api.transactions())
    assert got == [
        (date(2026, 3, 5), 123456, "bank", "Miete"),
        (date(2026, 3, 7), 1250, "bank", "Bäckerei"),
    ]


def test_import_command(save_file: Path, tmp_path: Path) -> None:
    assert main(["import", str(_export(tmp_path))]) == 0
    assert len(api.transactions()) == 2
