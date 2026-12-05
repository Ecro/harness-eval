"""The transaction record."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class Transaction:
    id: str
    on: date
    amount: int  # cents, positive = money spent
    category: str
    note: str = ""
    parts: list[tuple[str, int]] = field(default_factory=list)  # (category, cents) of a split
    origin: str = ""
