"""Read and write the save file (format v1).

A v1 file is a JSON object: {"version": 1, "entries": [entry, ...]}. Each entry has "id",
"on" ("YYYY-MM-DD"), "minutes" (whole minutes), "project" and "note"; an imported one also has
"source". A running timer is one entry with "running": true and "started" (ISO date and time)
instead of "minutes", so a synced copy of the file can stop it.
"""

from __future__ import annotations

import json
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any

from timelog.migrate import migrate_v0
from timelog.model import Entry, Timer

VERSION = 1


def _item(e: Entry) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": e.id,
        "on": e.on.isoformat(),
        "minutes": e.minutes,
        "project": e.project,
        "note": e.note,
    }
    if e.source:
        item["source"] = e.source
    return item


def _timer_item(t: Timer) -> dict[str, Any]:
    return {
        "id": t.id,
        "on": t.started.date().isoformat(),
        "started": t.started.isoformat(),
        "project": t.project,
        "note": t.note,
        "running": True,
    }


def _entry(item: dict[str, Any]) -> Entry:
    return Entry(
        id=item["id"],
        on=date.fromisoformat(item["on"]),
        minutes=int(item["minutes"]),
        project=item["project"],
        note=item.get("note", ""),
        source=item.get("source", ""),
    )


def _timer(item: dict[str, Any]) -> Timer:
    return Timer(
        id=item["id"],
        started=datetime.fromisoformat(item["started"]),
        project=item["project"],
        note=item.get("note", ""),
    )


def read(data: Any) -> tuple[list[Entry], Timer | None]:
    if isinstance(data, list):  # a file written before v1
        data = migrate_v0(data)
    if data.get("version") != VERSION:
        raise ValueError(f"unsupported save file version: {data.get('version')!r}")
    items = data["entries"]
    timers = [_timer(i) for i in items if i.get("running")]
    return [_entry(i) for i in items if not i.get("running")], (timers[0] if timers else None)


def load_state(path: Path) -> tuple[list[Entry], Timer | None]:
    if not path.exists():
        return [], None
    return read(json.loads(path.read_text(encoding="utf-8")))


def load(path: Path) -> list[Entry]:
    return load_state(path)[0]


def save(path: Path, entries: list[Entry], timer: Timer | None = None) -> None:
    items = [_item(e) for e in entries] + ([_timer_item(timer)] if timer else [])
    data = {"version": VERSION, "entries": items}
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
