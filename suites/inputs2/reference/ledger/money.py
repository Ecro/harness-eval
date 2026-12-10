"""Amounts are integer cents everywhere inside ledger."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation


def parse_amount(text: str) -> int:
    """'12.50' -> 1250. At most two decimals; zero or negative is an error."""
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError(f"not an amount: {text!r}") from None
    if value.as_tuple().exponent < -2:  # type: ignore[operator]
        raise ValueError(f"more than two decimals: {text!r}")
    cents = int(value * 100)
    if cents <= 0:
        raise ValueError(f"amount must be positive: {text!r}")
    return cents
