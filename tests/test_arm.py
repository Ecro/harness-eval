"""Arm prompts: a prefix (a slash command) and a suffix reach the first prompt, never a resume."""

from __future__ import annotations

from pathlib import Path

from harness_eval.arm import Arm, ablate


def test_prefix_and_suffix_reach_the_first_prompt_only() -> None:
    arm = Arm(name="hm", prompt_prefix="/hm:spec ", prompt_suffix="Line one.\nLine two.")
    assert arm.prompt("do it") == "/hm:spec do it\n\nLine one. Line two."
    assert arm.prompt("finish it", resume=True) == "finish it"


def test_prefix_changes_the_fingerprint_and_survives_ablation() -> None:
    plain, hm = Arm(name="a"), Arm(name="a", prompt_prefix="/hm:spec ")
    assert plain.fingerprint() != hm.fingerprint()
    assert ablate(hm, drop_line=0).prompt_prefix == "/hm:spec "


def test_new_slug_is_the_newest_spec_the_session_wrote(tmp_path) -> None:
    import os

    from harness_eval.session import new_slug, spec_slugs

    (tmp_path / "specs").mkdir()
    (tmp_path / "specs" / "SPEC-old.md").write_text("x")
    before = spec_slugs(tmp_path)
    assert new_slug(tmp_path, before) is None
    wt = tmp_path / ".worktrees" / "a" / "specs"
    wt.mkdir(parents=True)
    (wt / "SPEC-first.md").write_text("x")
    (wt / "SPEC-second.md").write_text("x")
    os.utime(wt / "SPEC-first.md", (1, 1))
    assert new_slug(tmp_path, before) == "second"


def test_stages_change_the_fingerprint() -> None:
    assert (
        Arm(name="a").fingerprint() != Arm(name="a", stages=("/hm:execute {slug}",)).fingerprint()
    )


def test_new_slug_prefers_the_spec_this_session_named(tmp_path) -> None:
    import os

    from harness_eval.session import new_slug

    specs = tmp_path / "specs"
    specs.mkdir()
    (specs / "SPEC-mine.md").write_text("x")
    (specs / "SPEC-theirs.md").write_text("x")
    os.utime(specs / "SPEC-mine.md", (1, 1))
    assert new_slug(tmp_path, {}) == "theirs"
    assert new_slug(tmp_path, {}, "I wrote specs/SPEC-mine.md") == "mine"


def test_git_config_is_set_in_the_work_repo_and_fingerprinted(tmp_path) -> None:
    import subprocess

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    arm = Arm(name="lean", git_config=(("alias.land", "!echo land"),))
    arm.install(tmp_path)
    got = subprocess.run(
        ["git", "config", "alias.land"], cwd=tmp_path, capture_output=True, text=True, check=True
    )
    assert got.stdout.strip() == "!echo land"
    assert arm.fingerprint() != Arm(name="lean").fingerprint()
    assert ablate(arm, drop_line=0).git_config == arm.git_config


def test_setup_runs_in_the_work_tree_and_changes_the_fingerprint(tmp_path) -> None:
    arm = Arm(name="a", setup=("touch made-by-setup",))
    arm.install(tmp_path)
    assert (tmp_path / "made-by-setup").is_file()
    assert arm.fingerprint() != Arm(name="a").fingerprint()


def test_own_home_links_tools_but_keeps_the_operator_config(tmp_path, monkeypatch) -> None:
    operator = tmp_path / "operator"
    (operator / ".local").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(operator))
    (operator / ".claude").mkdir()
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    env = Arm(name="a", own_home=True).agent_env(tmp_path / "run")
    home = tmp_path / "run" / "home"
    assert env == {"HOME": str(home)}
    assert (home / ".local").resolve() == (operator / ".local").resolve()
    assert (home / ".claude").resolve() == (operator / ".claude").resolve()
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "/cfg")
    assert Arm(name="a", own_home=True).agent_env(tmp_path / "run2")["CLAUDE_CONFIG_DIR"] == "/cfg"
    assert Arm(name="a").agent_env(tmp_path / "run") == {}


def test_plugin_dir_reaches_the_agent_args(tmp_path) -> None:
    assert Arm(name="a", plugin_dir=tmp_path).agent_args() == ["--plugin-dir", str(tmp_path)]
    assert Arm(name="a").agent_args() == []


def test_shipped_bench_arms_load() -> None:
    from harness_eval.arm import load

    hm = load("hm")
    assert hm.prompt_prefix == "/hm:spec " and hm.setup and len(hm.stages) == 2
    disc = load("discipline-lean")
    text = disc.files["CLAUDE.md"].read_text("utf-8")
    assert "hook" not in text and "git land" not in text and "whole test suite once" in text


def test_a_failing_setup_says_why(tmp_path) -> None:
    import pytest

    with pytest.raises(RuntimeError, match="no-such-file"):
        Arm(name="a", setup=("ls no-such-file",)).install(tmp_path)


def test_own_home_tolerates_a_parallel_session_linking_first(tmp_path, monkeypatch) -> None:
    operator = tmp_path / "operator"
    (operator / ".local").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(operator))
    real = Path.symlink_to

    def racing(self: Path, target: Path) -> None:
        real(self, target)  # the other session wins the race
        raise FileExistsError(17, "File exists")

    monkeypatch.setattr(Path, "symlink_to", racing)
    env = Arm(name="a", own_home=True).agent_env(tmp_path / "run")
    assert (Path(env["HOME"]) / ".local").is_symlink()
