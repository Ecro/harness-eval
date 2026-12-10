"""Settings from timelog.cfg (INI), looked up in the home directory, then the current directory.

    [timelog]
    file = ~/timelog.json
    round = 15

The TIMELOG_FILE environment variable overrides `file`. `round` (5, 10, 15 or 30) rounds each
project's report total up to a multiple of that many minutes.
"""

from __future__ import annotations

import configparser
import os
from pathlib import Path

DEFAULT_FILE = "~/timelog.json"
ROUND_STEPS = (5, 10, 15, 30)


def _config() -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    parser.read([Path.home() / "timelog.cfg", Path.cwd() / "timelog.cfg"], encoding="utf-8")
    return parser


def save_file() -> Path:
    env = os.environ.get("TIMELOG_FILE")
    if env:
        return Path(env).expanduser()
    return Path(_config().get("timelog", "file", fallback=DEFAULT_FILE)).expanduser()


def round_step() -> int | None:
    text = _config().get("timelog", "round", fallback="").strip()
    if not text:
        return None
    if not text.isdigit() or int(text) not in ROUND_STEPS:
        raise ValueError(f"round must be one of 5, 10, 15 or 30: {text!r}")
    return int(text)
