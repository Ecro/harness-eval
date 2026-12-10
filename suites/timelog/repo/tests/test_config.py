from __future__ import annotations

from pathlib import Path

import pytest
from timelog import config


def test_default_save_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    assert config.save_file() == tmp_path / "timelog.json"


def test_cfg_file_setting(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "timelog.cfg").write_text("[timelog]\nfile = ~/hours.json\n")
    assert config.save_file() == tmp_path / "hours.json"
