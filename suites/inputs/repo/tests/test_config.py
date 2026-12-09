from __future__ import annotations

from pathlib import Path

import pytest
from ledger import config


def test_default_save_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    assert config.save_file() == tmp_path / "ledger.json"


def test_cfg_file_setting(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "ledger.cfg").write_text("[ledger]\nfile = ~/money.json\n")
    assert config.save_file() == tmp_path / "money.json"
