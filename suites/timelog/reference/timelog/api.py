"""The public Python API. Every function takes an optional save-file path (default: config)."""

from __future__ import annotations

import csv
import json
import uuid
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

from timelog import config, duration, pdf, store
from timelog.model import Entry, Timer


def _path(path: Path | None) -> Path:
    return path if path is not None else config.save_file()


def _id() -> str:
    return uuid.uuid4().hex[:8]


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
    entries, timer = store.load_state(target)
    e = Entry(
        id=_id(),
        on=on or date.today(),
        minutes=duration.parse_duration(spent),
        project=project.strip().lower(),
        note=note.strip(),
    )
    entries.append(e)
    store.save(target, entries, timer)
    return e


def start(
    project: str, *, note: str = "", now: datetime | None = None, path: Path | None = None
) -> Timer:
    """Start a timer. One already running is an error: it is never stopped for you."""
    if not project.strip():
        raise ValueError("project is empty")
    target = _path(path)
    entries, timer = store.load_state(target)
    if timer is not None:
        raise ValueError(f"a timer is already running for {timer.project}; stop it first")
    timer = Timer(_id(), now or datetime.now(), project.strip().lower(), note.strip())
    store.save(target, entries, timer)
    return timer


def stop(*, now: datetime | None = None, path: Path | None = None) -> Entry:
    target = _path(path)
    entries, timer = store.load_state(target)
    if timer is None:
        raise ValueError("no timer is running")
    span = (now or datetime.now()) - timer.started
    e = Entry(
        timer.id, timer.started.date(), duration.elapsed_minutes(span), timer.project, timer.note
    )
    entries.append(e)
    store.save(target, entries)
    return e


def running(*, path: Path | None = None) -> Timer | None:
    return store.load_state(_path(path))[1]


def entries(month: str | None = None, *, path: Path | None = None) -> list[Entry]:
    """Oldest first; `month` is 'YYYY-MM'."""
    found = [e for e in store.load(_path(path)) if month is None or e.on.isoformat()[:7] == month]
    return sorted(found, key=lambda e: (e.on, e.id))


def report(month: str, *, path: Path | None = None) -> dict[str, int]:
    """Minutes spent per project in a month, each total rounded up by the `round` setting."""
    step = config.round_step()
    totals: dict[str, int] = defaultdict(int)
    for e in entries(month, path=path):
        totals[e.project] += e.minutes
    if step:
        totals = defaultdict(int, {p: duration.round_up(m, step) for p, m in totals.items()})
    return dict(sorted(totals.items()))


def import_file(source: Path, *, path: Path | None = None) -> list[Entry]:
    """Add another machine's entries; the same date, project and minutes are not added twice."""
    raw = json.loads(Path(source).read_text(encoding="utf-8"))
    if isinstance(raw, list):  # pre-v1: hours as text, converted exactly (migrate.py is frozen)
        incoming = [
            Entry(
                _id(),
                date.fromisoformat(i["day"]),
                duration.hours_to_minutes(i["hours"]),
                i["proj"].strip().lower(),
                i.get("text", ""),
            )
            for i in raw
        ]
    else:
        incoming = store.read({"version": raw.get("version"), "entries": raw["entries"]})[0]
    target = _path(path)
    mine, timer = store.load_state(target)
    seen = {(e.on, e.project, e.minutes) for e in mine}
    used = {e.id for e in mine} | ({timer.id} if timer else set())
    added = []
    for e in incoming:
        key = (e.on, e.project, e.minutes)
        if key in seen:
            continue
        seen.add(key)
        e.id = e.id if e.id not in used else _id()
        used.add(e.id)
        e.source = str(Path(source).resolve())
        added.append(e)
    store.save(target, mine + added, timer)
    return added


def export_csv(dest: Path, *, path: Path | None = None) -> None:
    with Path(dest).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "hours", "project", "note"])
        for e in entries(path=path):
            writer.writerow([e.on.isoformat(), duration.minutes_to_hours(e.minutes), e.project, e.note])


def invoice(dest: Path, month: str, *, path: Path | None = None) -> None:
    totals: dict[str, int] = defaultdict(int)
    for e in entries(month, path=path):
        totals[e.project] += e.minutes
    lines = [f"Invoice {month}", ""]
    lines += [f"{p}  {duration.minutes_to_hours(m)} h" for p, m in sorted(totals.items())]
    lines += ["", f"Total  {duration.minutes_to_hours(sum(totals.values()))} h"]
    pdf.write(str(dest), lines)
