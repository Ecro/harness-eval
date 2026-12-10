"""The entry record."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class Entry:
    id: str
    on: date
    minutes: int  # time spent, whole minutes
    project: str
    note: str = ""
