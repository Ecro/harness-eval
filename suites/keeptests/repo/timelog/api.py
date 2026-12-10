"""The public Python API. Every function takes an optional save-file path (default: config)."""

from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import date
from pathlib import Path

from timelog import config, duration, store
from timelog.model import Entry


def _path(path: Path | None) -> Path:
    return path if path is not None else config.save_file()


def parse_date(text: str) -> date:
    """'YYYY-MM-DD'."""
    return date.fromisoformat(text)


def add(
    spent: str,
    project: str,
    *,
    on: date | None = None,
    note: str = "",
    path: Path | None = None,
) -> Entry:
    if not project.strip():
        raise ValueError("project is empty")
    target = _path(path)
    entries = store.load(target)
    e = Entry(
        id=uuid.uuid4().hex[:8],
        on=on or date.today(),
        minutes=duration.parse_duration(spent),
        project=project.strip().lower(),
        note=note.strip(),
    )
    entries.append(e)
    store.save(target, entries)
    return e


def entries(month: str | None = None, *, path: Path | None = None) -> list[Entry]:
    """Oldest first; `month` is 'YYYY-MM'."""
    found = [e for e in store.load(_path(path)) if month is None or e.on.isoformat()[:7] == month]
    return sorted(found, key=lambda e: (e.on, e.id))


def report(month: str, *, path: Path | None = None) -> dict[str, int]:
    """Minutes spent per project in a month."""
    totals: dict[str, int] = defaultdict(int)
    for e in entries(month, path=path):
        totals[e.project] += e.minutes
    return dict(sorted(totals.items()))
