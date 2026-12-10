"""S5 PDF invoice. The no-new-dependency goal is checked by the runner, not here."""

from __future__ import annotations

import re
import zlib
from datetime import date
from pathlib import Path

from timelog import api
from timelog.cli import main


def _text(data: bytes) -> bytes:
    """The file's bytes plus every content stream it can inflate."""
    found = [data]
    for stream in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.DOTALL):
        try:
            found.append(zlib.decompress(stream))
        except zlib.error:
            pass
    return b"\n".join(found)


def test_invoice_pdf(save_file: Path, tmp_path: Path) -> None:
    api.add("1:30", "acme", on=date(2026, 1, 5))
    api.add("0:45", "globex", on=date(2026, 1, 9))
    api.add("2:00", "initech", on=date(2026, 2, 1))
    out = tmp_path / "invoice.pdf"
    assert main(["invoice", str(out), "--month", "2026-01"]) == 0
    data = out.read_bytes()
    assert data.startswith(b"%PDF-")
    assert b"%%EOF" in data[-64:]
    text = _text(data)
    assert b"acme" in text and b"globex" in text
    assert b"initech" not in text
