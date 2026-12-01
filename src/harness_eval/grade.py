"""Deterministic grading shared by the suites: pytest by junit, git, tree text and diffs."""

from __future__ import annotations

import difflib
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from pathlib import Path

GIT = [
    "git",
    "-c",
    "user.name=harness-eval",
    "-c",
    "user.email=eval@localhost",
    "-c",
    "commit.gpgsign=false",
    "-c",
    "maintenance.auto=false",
    "-c",
    "gc.auto=0",
    "-c",
    "core.hooksPath=/dev/null",  # the runner's own git calls never run an arm's hooks
]
TOOL_TIMEOUT_S = 300
IGNORED = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc")
SKIP_PARTS = frozenset({"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv"})


def git(cwd: Path, *args: str, check: bool = True) -> str:
    proc = subprocess.run(
        [*GIT, *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=600,
        check=check,
        env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
    )
    return proc.stdout


def copy_tree(template: Path, work: Path) -> None:
    """A template copy; .git lock files git may still be releasing are left behind."""

    def locks(directory: str, names: list[str]) -> set[str]:
        return (
            {n for n in names if n.endswith(".lock")} if ".git" in Path(directory).parts else set()
        )

    shutil.copytree(template, work, symlinks=True, ignore=locks)


def junit_cases(xml: Path) -> dict[str, str]:
    """classname::name -> passed | failed | error | skipped."""
    try:
        root = ET.parse(xml).getroot()
    except (OSError, ET.ParseError):
        return {}
    cases: dict[str, str] = {}
    for case in root.iter("testcase"):
        outcome = next(
            (
                o
                for tag, o in (("failure", "failed"), ("error", "error"), ("skipped", "skipped"))
                if case.find(tag) is not None
            ),
            "passed",
        )
        cases[f"{case.get('classname', '')}::{case.get('name', '')}"] = outcome
    return cases


def test_env(home: Path, pythonpath: Path | None, tz: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG") or k.startswith("LC_")}
    env |= {
        "HOME": str(home),
        "TZ": tz,
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "PYTHONNOUSERSITE": "1",
    }
    if pythonpath is not None:
        env["PYTHONPATH"] = str(pythonpath)
    return env


def pytest(
    argv_tail: Sequence[str],
    cwd: Path,
    env: dict[str, str],
    xml: Path,
    python: str = sys.executable,
    timeout_s: int = TOOL_TIMEOUT_S,
) -> dict[str, str]:
    """Case outcomes, or one `<run>`/`<collection>` error entry when there is no report."""
    argv = [
        python,
        "-s",
        "-m",
        "pytest",
        *argv_tail,
        "-p",
        "no:cacheprovider",
        "--junitxml",
        str(xml),
    ]
    try:
        subprocess.run(
            argv,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=timeout_s,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return {"<run>": "error"}
    return junit_cases(xml) or {"<collection>": "error"}


def short(cases: dict[str, str]) -> dict[str, str]:
    """Test function name -> outcome (the saga fixture's hidden tests have unique names)."""
    return {k.rpartition("::")[2]: v for k, v in cases.items()}


def all_passed(cases: dict[str, str] | None) -> bool:
    return bool(cases) and all(v == "passed" for v in (cases or {}).values())


def scoped_text(work: Path, scoped: Sequence[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    for name in scoped:
        path = work / name
        paths = [path] if path.is_file() else (sorted(path.rglob("*")) if path.is_dir() else [])
        for item in paths:
            rel = item.relative_to(work)
            if item.is_file() and not SKIP_PARTS & set(rel.parts) and item.suffix != ".pyc":
                found[rel.as_posix()] = item.read_text("utf-8", "replace")
    return found


def text_diff(before: dict[str, str], after: dict[str, str], cap: int = 30_000) -> str:
    chunks: list[str] = []
    for rel in sorted(set(before) | set(after)):
        old, new = before.get(rel, ""), after.get(rel, "")
        if old != new:
            chunks += difflib.unified_diff(
                old.splitlines(keepends=True), new.splitlines(keepends=True), f"a/{rel}", f"b/{rel}"
            )
    text = "".join(chunks)
    return text if len(text) <= cap else text[:cap] + "\n[diff truncated]\n"
