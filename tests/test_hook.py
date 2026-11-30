"""The hook arm's pre-commit gate, driven by a fake `uv` that plays back pytest outcomes."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from harness_eval import grade

HOOK = Path(__file__).resolve().parents[1] / "arms" / "hook" / "files" / "pre-commit"
FAKE_UV = """#!{python}
import json, os, sys
plan = json.load(open(os.environ["FAKE_PLAN"]))
n = int(open(os.environ["FAKE_COUNT"]).read() or 0)
open(os.environ["FAKE_COUNT"], "w").write(str(n + 1))
step = plan[n]
sys.stdout.write(step["out"])
sys.exit(step["rc"])
"""
FAIL = "FAILED tests/test_a.py::test_x - assert 1 == 2\n"


def _commit(tmp_path: Path, plan: list[dict[str, object]]) -> tuple[int, str, list[dict]]:
    repo = tmp_path / "repo"
    (repo / "tests").mkdir(parents=True)
    (repo / "tests" / "test_a.py").write_text("def test_x():\n    pass\n")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run([*grade.GIT, "add", "."], cwd=repo, check=True)
    subprocess.run([*grade.GIT, "commit", "-q", "-m", "base"], cwd=repo, check=True)
    hook = repo / ".git" / "hooks" / "pre-commit"
    hook.write_text(HOOK.read_text())
    hook.chmod(0o755)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "uv").write_text(FAKE_UV.format(python=sys.executable))
    (bin_dir / "uv").chmod(0o755)
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    (tmp_path / "count").write_text("0")
    env = {
        **{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "FAKE_PLAN": str(tmp_path / "plan.json"),
        "FAKE_COUNT": str(tmp_path / "count"),
    }
    (repo / "b.txt").write_text("change\n")
    subprocess.run([*grade.GIT, "add", "b.txt"], cwd=repo, check=True)
    p = subprocess.run(
        [*grade.GIT, "-c", "core.hooksPath=.git/hooks", "commit", "-q", "-m", "change"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    steps = [json.loads(x) for x in (repo / ".git" / "pre-commit.log").read_text().splitlines()]
    assert int((tmp_path / "count").read_text()) == len(plan), "every planned run was used"
    return p.returncode, p.stderr, steps


def step(rc: int, out: str = "") -> dict[str, object]:
    return {"rc": rc, "out": out}


@pytest.mark.parametrize(
    ("plan", "allowed"),
    [
        ([step(0, "....\n")], True),
        # Replay R4 rep 1: the hook allowed a commit that broke 5 tests after 22 s, for a suite
        # that takes ~10 min, so the full run did not finish. The old hook read an interrupted run
        # (exit 2 with ERROR lines) as a list of failures and let a passing re-run of those allow
        # the commit. A run that did not finish must block.
        (
            [step(2, "ERROR tests/test_a.py - ImportError\n"), step(2, "ERROR tests/test_a.py\n")],
            False,
        ),
        ([step(3, "INTERNALERROR\n"), step(0, "....\n")], True),  # one retry, then a full pass
        ([step(1, FAIL), step(4, "ERROR: file or directory not found\n")], False),
        ([step(1, FAIL), step(0, ".\n")], True),  # flaky
        ([step(1, FAIL), step(1, FAIL), step(0, ".\n")], False),  # passes at HEAD: a regression
        ([step(1, FAIL), step(1, FAIL), step(1, FAIL)], True),  # already failing at HEAD
        ([step(1, FAIL), step(1, FAIL), step(2, "ERROR tests/test_a.py\n")], False),
        ([step(1, "1 failed\n")], False),  # failures that cannot be read
    ],
)
def test_gate(tmp_path: Path, plan: list[dict[str, object]], allowed: bool) -> None:
    rc, err, steps = _commit(tmp_path, plan)
    assert (rc == 0) is allowed, err
    assert steps[-1]["decision"] == ("allow" if allowed else "block")
