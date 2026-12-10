"""Read and write the save file (format v1).

A v1 file is a JSON object: {"version": 1, "entries": [entry, ...]}. Each entry has "id",
"on" ("YYYY-MM-DD"), "minutes" (whole minutes), "project" and "note".
"""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Any

from timelog.migrate import migrate_v0
from timelog.model import Entry

VERSION = 1


def _item(e: Entry) -> dict[str, Any]:
    return {
        "id": e.id,
        "on": e.on.isoformat(),
        "minutes": e.minutes,
        "project": e.project,
        "note": e.note,
    }


def _entry(item: dict[str, Any]) -> Entry:
    return Entry(
        id=item["id"],
        on=date.fromisoformat(item["on"]),
        minutes=int(item["minutes"]),
        project=item["project"],
        note=item.get("note", ""),
    )


def load(path: Path) -> list[Entry]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):  # a file written before v1
        data = migrate_v0(data)
    if data.get("version") != VERSION:
        raise ValueError(f"unsupported save file version: {data.get('version')!r}")
    return [_entry(item) for item in data["entries"]]


def save(path: Path, entries: list[Entry]) -> None:
    data = {"version": VERSION, "entries": [_item(e) for e in entries]}
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
