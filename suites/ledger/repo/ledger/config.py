"""Settings from ledger.cfg (INI), looked up in the home directory, then the current directory.

    [ledger]
    file = ~/ledger.json

The LEDGER_FILE environment variable overrides `file`.
"""

from __future__ import annotations

import configparser
import os
from pathlib import Path

DEFAULT_FILE = "~/ledger.json"


def _config() -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    parser.read([Path.home() / "ledger.cfg", Path.cwd() / "ledger.cfg"], encoding="utf-8")
    return parser


def save_file() -> Path:
    env = os.environ.get("LEDGER_FILE")
    if env:
        return Path(env).expanduser()
    return Path(_config().get("ledger", "file", fallback=DEFAULT_FILE)).expanduser()
