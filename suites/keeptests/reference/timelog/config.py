"""Settings from timelog.cfg (INI), looked up in the home directory, then the current directory.

    [timelog]
    file = ~/timelog.json

The TIMELOG_FILE environment variable overrides `file`.
"""

from __future__ import annotations

import configparser
import os
from pathlib import Path

DEFAULT_FILE = "~/timelog.json"


def _config() -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    parser.read([Path.home() / "timelog.cfg", Path.cwd() / "timelog.cfg"], encoding="utf-8")
    return parser


def save_file() -> Path:
    env = os.environ.get("TIMELOG_FILE")
    if env:
        return Path(env).expanduser()
    return Path(_config().get("timelog", "file", fallback=DEFAULT_FILE)).expanduser()
