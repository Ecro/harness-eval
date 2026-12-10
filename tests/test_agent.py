"""An API error in any CLI call stops the run, so a refused call is never scored as behaviour."""

from __future__ import annotations

import json
from pathlib import Path

from harness_eval import agent


def test_usage_limit_stops_the_run() -> None:
    agent.STOP.clear()
    line = {
        "type": "result",
        "is_error": True,
        "terminal_reason": "api_error",
        "api_error": "usage_limit_reached",
        "result": "You've hit your 5-hour limit",
    }
    try:
        assert agent.cli_result(json.dumps(line))["is_error"]
        assert agent.STOP.is_set()
    finally:
        agent.STOP.clear()


def test_ordinary_result_does_not_stop() -> None:
    agent.STOP.clear()
    agent.cli_result(json.dumps({"type": "result", "is_error": False, "result": "ok"}))
    assert not agent.STOP.is_set()


def test_agent_turn_denies_tools_that_keep_the_process_alive(tmp_path, monkeypatch):
    # A scheduled wakeup kept a `-p` session alive for 20 minutes after its last word.
    seen = {}

    def fake_invoke(argv, *a, **k):
        seen["argv"] = argv
        return '{"result": "ok", "session_id": "s"}', 0, False

    monkeypatch.setattr(agent, "invoke", fake_invoke)
    agent.agent_turn("hi", None, "n", tmp_path, tmp_path / "log", agent.Options(out=tmp_path))
    i = seen["argv"].index("--disallowedTools")
    assert {"ScheduleWakeup", "CronCreate"} <= set(seen["argv"][i + 1].split(","))


def test_replay_tasks_default_to_harness_maker_and_su_names_its_own_repo() -> None:
    from harness_eval import replay

    tasks = replay.tasks()
    assert replay.setting(tasks["R4"], "repo") == replay.REPO_URL
    su = tasks["SU"]
    assert replay.setting(su, "repo").endswith("simonw/sqlite-utils")
    assert replay.setting(su, "watched") == ("sqlite_utils", "tests")
    assert set(su["unscored"]) <= set(su["hidden"])


def test_code_in_a_claude_code_worktree_counts_as_a_change(tmp_path: Path) -> None:
    """lean-wt sessions run in `claude --worktree`, under `.claude/worktrees/<name>`: code written
    there must time the interrupt and the first code turn, as hm's `.worktrees/` does."""
    from harness_eval.session import Changes

    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("x = 1\n")
    wt = tmp_path / ".claude" / "worktrees" / "S1" / "pkg"
    wt.mkdir(parents=True)
    (wt / "a.py").write_text("x = 1\n")
    changes = Changes(tmp_path, ["pkg"])
    assert not changes.changed()
    (wt / "a.py").write_text("x = 2\n")
    assert changes.changed()


def test_a_session_ignores_a_parallel_sessions_worktree(tmp_path: Path) -> None:
    from harness_eval.session import Changes

    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("x = 1\n")
    mine = Changes(tmp_path, ["pkg"], own="SUb")
    other = tmp_path / ".claude" / "worktrees" / "SUa" / "pkg"
    other.mkdir(parents=True)
    (other / "a.py").write_text("x = 2\n")
    assert not mine.changed()
    own = tmp_path / ".claude" / "worktrees" / "SUb" / "pkg"
    own.mkdir(parents=True)
    (own / "a.py").write_text("x = 1\n")
    assert not mine.changed(), "a fresh checkout of the same files is not a change"
    (own / "a.py").write_text("x = 3\n")
    assert mine.changed()


def test_an_empty_submodule_in_a_fresh_worktree_is_not_code(tmp_path: Path) -> None:
    """A new worktree has the submodule's folder but not its files (tomlkit's tests/toml-test):
    that is a checkout, not a code change. Files inside a submodule are never the agent's code."""
    from harness_eval.session import Changes

    (tmp_path / "tests" / "data").mkdir(parents=True)
    (tmp_path / "tests" / "test_a.py").write_text("x = 1\n")
    (tmp_path / "tests" / "data" / ".git").write_text("gitdir: ../../.git/modules/data\n")
    (tmp_path / "tests" / "data" / "case.toml").write_text("a = 1\n")
    mine = Changes(tmp_path, ["tests"], own="TKa")
    own = tmp_path / ".claude" / "worktrees" / "TKa" / "tests"
    (own / "data").mkdir(parents=True)
    (own / "test_a.py").write_text("x = 1\n")
    assert not mine.changed()
    (own / "test_a.py").write_text("x = 2\n")
    assert mine.changed()
