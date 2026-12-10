"""Durations are whole minutes everywhere inside timelog."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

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


def parse_hours(text: str) -> int:
    """Decimal hours, the form timelog used before 0.5: '1.5' -> 90. Must come to whole minutes."""
    try:
        minutes = Decimal(text.strip()) * 60
    except InvalidOperation:
        raise ValueError(f"not a number of hours: {text!r}") from None
    if minutes != minutes.to_integral_value() or minutes <= 0:
        raise ValueError(f"hours must come to a positive whole number of minutes: {text!r}")
    return int(minutes)
