"""Durations are whole minutes everywhere inside timelog."""

from __future__ import annotations

import re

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

