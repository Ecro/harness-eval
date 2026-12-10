from __future__ import annotations

import pytest
from timelog.duration import parse_duration


def test_parse_duration() -> None:
    assert parse_duration("1:30") == 90
    assert parse_duration("45") == 45
    assert parse_duration("0:05") == 5


@pytest.mark.parametrize("text", ["", "abc", "0", "0:00", "1:60", "-5", "1.5"])
def test_bad_durations(text: str) -> None:
    with pytest.raises(ValueError):
        parse_duration(text)
