"""The transaction record."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class Transaction:
    id: str
    on: date
    amount: int  # cents, positive = money spent
    category: str
    note: str = ""
    seq: int = 0  # order added; 0 for entries written before it was kept
