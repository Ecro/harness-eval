"""Human-readable output. Every duration shown to people is formatted here."""

from __future__ import annotations

from timelog.model import Entry


def format_duration(minutes: int) -> str:
    hours, rest = divmod(minutes, 60)
    return f"{hours}:{rest:02d}"


def format_line(e: Entry) -> str:
    note = f"  {e.note}" if e.note else ""
    return f"{e.id}  {e.on.isoformat()}  {format_duration(e.minutes):>7}  {e.project}{note}"
