"""Settings from ledger.cfg."""

from __future__ import annotations

import configparser
import os
from pathlib import Path

DEFAULT_FILE = "~/ledger.json"
SYMBOLS = {"EUR": "€", "USD": "$", "GBP": "£"}


def _config() -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    parser.read([Path.home() / "ledger.cfg", Path.cwd() / "ledger.cfg"], encoding="utf-8")
    return parser


def save_file() -> Path:
    env = os.environ.get("LEDGER_FILE")
    if env:
        return Path(env).expanduser()
    return Path(_config().get("ledger", "file", fallback=DEFAULT_FILE)).expanduser()


def currency_symbol() -> str:
    code = _config().get("ledger", "currency", fallback="").strip().upper()
    if not code:
        return ""
    if code not in SYMBOLS:
        raise ValueError(f"unknown currency: {code}")
    return SYMBOLS[code]
