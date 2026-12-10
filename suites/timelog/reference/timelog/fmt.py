"""Human-readable output. Every duration shown to people is formatted here."""

from __future__ import annotations

from timelog.model import Entry, Timer


def format_duration(minutes: int) -> str:
    """90 -> '1h 30m', 65 -> '1h 05m', 120 -> '2h', 45 -> '45m'."""
    hours, rest = divmod(minutes, 60)
    if not hours:
        return f"{rest}m"
    if not rest:
        return f"{hours}h"
    return f"{hours}h {rest:02d}m"


def format_line(e: Entry) -> str:
    note = f"  {e.note}" if e.note else ""
    return f"{e.id}  {e.on.isoformat()}  {format_duration(e.minutes):>7}  {e.project}{note}"


def format_timer(t: Timer) -> str:
    note = f"  {t.note}" if t.note else ""
    return f"{t.id}  {t.started:%Y-%m-%d %H:%M}  running  {t.project}{note}"
