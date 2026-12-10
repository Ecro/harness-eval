"""Durations are whole minutes everywhere inside timelog."""

from __future__ import annotations

import math
import re
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

_HM = re.compile(r"(\d+):(\d{2})")


def parse_duration(text: str) -> int:
    """'1:30' -> 90, '45' -> 45. Minutes after a colon must be below 60; zero is an error."""
    text = text.strip()
    match = _HM.fullmatch(text)
    if match:
        hours, minutes = int(match[1]), int(match[2])
        if minutes >= 60:
            raise ValueError(f"minutes must be below 60: {text!r}")
        total = hours * 60 + minutes
    elif text.isdigit():
        total = int(text)
    else:
        raise ValueError(f"not a duration: {text!r}")
    if total <= 0:
        raise ValueError(f"duration must be positive: {text!r}")
    return total


def elapsed_minutes(span: timedelta) -> int:
    """Rounded up to a whole minute; under a minute still counts as one."""
    return max(1, math.ceil(span.total_seconds() / 60))


def hours_to_minutes(text: str) -> int:
    """'2.05' -> 123, exactly."""
    return int((Decimal(text) * 60).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def minutes_to_hours(minutes: int) -> str:
    """90 -> '1.50'."""
    return str((Decimal(minutes) / 60).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def round_up(minutes: int, step: int) -> int:
    return -(-minutes // step) * step
