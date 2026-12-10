from __future__ import annotations

import pytest
from ledger.money import parse_amount


def test_parse_amount() -> None:
    assert parse_amount("12.50") == 1250
    assert parse_amount("3") == 300
    assert parse_amount("0.29") == 29


@pytest.mark.parametrize("text", ["", "abc", "0", "-1.00", "1.005"])
def test_bad_amounts(text: str) -> None:
    with pytest.raises(ValueError):
        parse_amount(text)
