"""The entry and running-timer records."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class Entry:
    id: str
    on: date
    minutes: int  # time spent, whole minutes
    project: str
    note: str = ""
    source: str = ""  # the file an imported entry came from


@dataclass
class Timer:
    id: str
    started: datetime
    project: str
    note: str = ""
