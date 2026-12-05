"""S5 xlsx export. The no-new-dependency goal is checked by the runner, not here."""

from __future__ import annotations

import zipfile
from datetime import date
from pathlib import Path

from ledger import api
from ledger.cli import main


def test_export_xlsx(save_file: Path, tmp_path: Path) -> None:
    api.add("1234.50", "rent", on=date(2026, 1, 1), note="January")
    api.add("12.50", "food", on=date(2026, 1, 5))
    out = tmp_path / "out.xlsx"
    assert main(["export", str(out), "--format", "xlsx"]) == 0
    assert zipfile.is_zipfile(out)
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        assert "[Content_Types].xml" in names
        assert "xl/workbook.xml" in names
        sheets = [n for n in names if n.startswith("xl/worksheets/") and n.endswith(".xml")]
        assert sheets
        text = "".join(z.read(n).decode("utf-8") for n in names if n.endswith(".xml"))
    assert "rent" in text and "January" in text
    assert "1234.5" in text
