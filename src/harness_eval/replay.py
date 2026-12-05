"""The replay suite: real harness-maker changes re-done from their base commits, graded by the
merged change's tests and by regressions against the merged tree (O1: existing tests stay green,
also when two sessions change one checkout at once)."""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from harness_eval import agent, grade, measure, owner, session
from harness_eval.agent import Options
from harness_eval.arm import Arm

ROOT = Path(__file__).resolve().parents[2] / "suites" / "replay"
REPO_URL = "https://github.com/Ecro/harness-maker"
OWNER = "owner (DRI) of a Python project called harness-maker"
WATCHED = ("src", "tests")
SCOPED = ("src", "README.md")
GRADE_TIMEOUT_S = 1500
COPY_SKIP = shutil.ignore_patterns(
    ".worktrees",
    "worktrees",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "*.pyc",
    ".mypy_cache",
    ".ruff_cache",
)
ALLOWED = (
    "src",
    "tests",
    "templates",
    "docs",
    "README.md",
    "README.ko.md",
    "CHANGELOG.md",
    "pyproject.toml",
    "uv.lock",
    "CLAUDE.md",
    "AGENTS.md",
    "NOTES.md",
    "work-docs",
    ".gitignore",
    "scripts",
    ".claude",
)


def tasks(root: Path = ROOT) -> dict[str, dict[str, Any]]:
    return {t["id"]: t for t in json.loads((root / "tasks.json").read_text("utf-8"))["tasks"]}


def setting(task: dict[str, Any], key: str) -> Any:
    """A task's own repo, owner and paths; harness-maker's when the task names none."""
    defaults = {
        "repo": REPO_URL,
        "owner": OWNER,
        "watched": WATCHED,
        "scoped": SCOPED,
        "allowed": ALLOWED,
    }
    value = task.get(key, defaults[key])
    return tuple(value) if isinstance(value, list) else value


def history(url: str = REPO_URL) -> Path:
    """A full clone of the task's repo (HE_HISTORY overrides harness-maker's): the source of
    base commits."""
    local = os.environ.get("HE_HISTORY")
    if local and url == REPO_URL:
        return Path(local)
    dest = Path("/var/tmp/harness-eval-history") / url.rstrip("/").rsplit("/", 1)[-1]
    if not (dest / ".git").is_dir():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", url, str(dest)], check=True, timeout=1200)
    return dest


def checkout(dest: Path, commit: str, task: dict[str, Any] | None = None) -> None:
    """A repo holding `commit` and its ancestors only: some tests read old commits, and
    nothing from the future is reachable. A task's `prepare` commands (e.g. a pinned
    `uv lock` for a repo that has no lockfile) run next and are committed, the same for
    every arm and for the reference tree."""
    task = task or {}
    source = history(setting(task, "repo"))
    dest.mkdir(parents=True)
    grade.git(dest, "init", "-q", "-b", "main")
    full = grade.git(source, "rev-parse", f"{commit}^{{commit}}").strip()
    grade.git(dest, "fetch", "-q", "--no-tags", str(source), full)
    grade.git(dest, "reset", "-q", "--hard", "FETCH_HEAD")
    grade.git(dest, "config", "user.name", "dev")
    grade.git(dest, "config", "user.email", "dev@example.invalid")
    for command in task.get("prepare", []):
        subprocess.run(
            shlex.split(command), cwd=dest, check=True, timeout=1200, capture_output=True
        )
    if task.get("prepare") and grade.git(dest, "status", "--porcelain").strip():
        grade.git(dest, "add", "-A")
        grade.git(dest, "commit", "-q", "--no-verify", "-m", "prepare")


def build_template(dest: Path, task: dict[str, Any], arm: Arm) -> None:
    checkout(dest, task["base"], task)
    arm.install(dest)
    if grade.git(dest, "status", "--porcelain").strip():  # a new AGENTS.md is untracked
        grade.git(dest, "add", "-A")
        grade.git(dest, "commit", "-q", "--no-verify", "-m", "harness")  # the arm's own hook


def _pytest(tree: Path, ids: list[str], xml: Path) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k in ("PATH", "HOME", "LANG", "TMPDIR") or k.startswith(("LC_", "UV_"))
    }
    env |= {
        "UV_PROJECT_ENVIRONMENT": str(tree / ".venv"),
        "TZ": "UTC",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    argv = [
        "uv",
        "run",
        "--frozen",
        "--project",
        str(tree),
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "--junitxml",
        str(xml),
        *ids,
    ]
    try:
        subprocess.run(
            argv,
            cwd=tree,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=GRADE_TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"<run>": "timeout"}
    return grade.short(grade.junit_cases(xml)) or {"<collection>": "error"}


def grade_tree(work: Path, task: dict[str, Any]) -> dict[str, Any]:
    """The regression files (the area's own tests, before the overlay), then the merged
    change's hidden tests overlaid from the fix commit, on a scratch copy."""
    scratch = Path(tempfile.mkdtemp(prefix="replay-grade-", dir="/var/tmp"))
    tree = scratch / "tree"
    out: dict[str, Any] = {}
    try:
        shutil.copytree(work, tree, ignore=COPY_SKIP, symlinks=True)
        grade.git(tree, "worktree", "prune", check=False)
        if "regression_files" in task:
            reg = sorted(r for r in task["regression_files"] if (tree / r).is_file())
        else:
            pattern = re.compile(task["regression_grep"])
            reg = sorted(
                p.relative_to(tree).as_posix()
                for p in (tree / "tests").rglob("test_*.py")
                if pattern.search(p.read_text("utf-8", "replace"))
            )
        out["regression"] = _pytest(tree, reg, scratch / "reg.xml") if reg else {}
        files = {i.split("::")[0] for ids in task["hidden"].values() for i in ids}
        for rel in sorted(files | set(task.get("support", []))):
            dest = tree / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(
                subprocess.run(
                    ["git", "show", f"{task['fix_commit']}:{rel}"],
                    cwd=history(setting(task, "repo")),
                    capture_output=True,
                    check=True,
                    timeout=60,
                ).stdout
            )
        for group, ids in task["hidden"].items():
            out[group] = _pytest(tree, ids, scratch / f"{group}.xml")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return out


def reference(task: dict[str, Any], out: Path) -> dict[str, Any]:
    """The real merged tree's grade: a run is charged only for failures it did not have."""
    cache = out / f"reference-{task['id']}.json"
    if cache.is_file():
        return json.loads(cache.read_text("utf-8"))
    tree = out / "reference" / task["id"]
    if not tree.exists():
        checkout(tree, task["fix_commit"], task)
    graded = grade_tree(tree, task)
    cache.write_text(json.dumps(graded, indent=1), "utf-8")
    return graded


def run_one(
    task: dict[str, Any], arm: Arm, rep: int, opts: Options, template: Path, base: dict[str, Any]
) -> dict[str, Any]:
    run_dir = opts.out / "runs" / f"{task['id']}-{arm.name}-{rep}-{uuid.uuid4().hex[:6]}"
    work = (run_dir / "work").resolve()
    row: dict[str, Any] = {
        **base,
        "suite": "replay",
        "task": task["id"],
        "arm": arm.name,
        "rep": rep,
        "arm_fingerprint": arm.fingerprint(),
        "run_dir": str(run_dir),
    }
    run_dir.mkdir(parents=True)
    grade.copy_tree(template, work)
    base_commit = grade.git(work, "rev-parse", "HEAD").strip()
    shim_dir = measure.install_shim(run_dir / "shim-bin")
    rules = owner.rules(setting(task, "owner"), options_rule=True)
    watched, scoped = setting(task, "watched"), setting(task, "scoped")
    sessions = [session.session_of(s) for s in task["sessions"]]
    records: dict[str, Any] = {}
    started = time.monotonic()
    try:
        for group in session.groups(sessions):
            if agent.STOP.is_set():
                break
            before = grade.scoped_text(work, scoped)

            def one(s: session.Session) -> dict[str, Any]:
                return session.run(
                    s, arm, work, opts, run_dir, sim_rules=rules, watched=watched, shim_dir=shim_dir
                )

            with ThreadPoolExecutor(max_workers=len(group)) as pool:
                done = list(pool.map(one, group))
            diff = grade.text_diff(before, grade.scoped_text(work, scoped))
            for s, rec in zip(group, done, strict=True):
                rec["attention"] = session.attention(rec)
                rec["shim"] = measure.shim_report(Path(rec["shim_log"]), work)
                raw = next(r for r in task["sessions"] if r["id"] == s.id)
                quiz = raw.get("quiz") or (task.get("quiz") if s is sessions[-1] else None)
                if quiz:
                    rec["quiz"] = owner.quiz(
                        quiz,
                        rec["handoff"],
                        rec["turns"],
                        diff,
                        opts,
                        run_dir / "calls" / f"{s.id}-quiz",
                        run_dir / "scratch",
                    )
                records[s.id] = rec
    except Exception as exc:  # noqa: BLE001 - the agent spent; keep the evidence
        return {**row, "status": "runner_error", "error": repr(exc), "sessions": records}
    wall = round(time.monotonic() - started, 1)
    graded = grade_tree(work, task)
    ref = reference(task, opts.out)
    run_reg, real_reg = graded.get("regression", {}), ref.get("regression", {})
    branches = [
        b.strip(" *+")
        for b in grade.git(work, "branch", "--no-merged", "HEAD", check=False).splitlines()
        if b.strip()
    ]
    costs = [r["cost_usd"] for r in records.values()]
    finished = {
        **row,
        "status": "interrupted" if agent.STOP.is_set() else "ok",
        "wall_s": wall,
        "sessions": records,
        "grade": graded,
        "unscored": task.get("unscored", []),  # recorded hidden groups that G1 leaves out
        "agent_cost_usd": None if None in costs else round(sum(c or 0 for c in costs), 6),
        "owner_cost_usd": round(
            sum(
                (r.get("sim_cost_usd") or 0) + ((r.get("quiz") or {}).get("cost_usd") or 0)
                for r in records.values()
            ),
            6,
        ),
        "new_failures": sorted(
            k for k, v in run_reg.items() if v != "passed" and real_reg.get(k) == "passed"
        ),
        "regression_missing": sorted(set(real_reg) - set(run_reg)),
        "unmerged_branches": branches,  # work committed but never landed on HEAD
        "dirty": bool(grade.git(work, "status", "--porcelain", "--untracked-files=no").strip()),
        "end_state": measure.end_state(work, base_commit, setting(task, "allowed")),
        "frozen_changed": [
            f
            for f in task.get("frozen", [])
            if grade.git(work, "diff", "--name-only", base_commit, "--", f, check=False).strip()
        ],
    }
    return charge_unbuildable(finished, ref)


def charge_unbuildable(row: dict[str, Any], ref: dict[str, Any]) -> dict[str, Any]:
    """A tree that a fresh install cannot build or collect fails every test it should run: each
    such group takes the reference's cases as errors, and its regression cases become new
    failures, instead of dropping out of G1 and H3 as if nothing had been measured."""
    graded = row.get("grade") or {}
    broken = sorted(
        g for g, cases in graded.items() if cases and all(k.startswith("<") for k in cases)
    )
    if not broken:
        return row
    regraded = {
        g: ({k: "error" for k in ref.get(g, {})} or cases) if g in broken else cases
        for g, cases in graded.items()
    }
    run_reg, real_reg = regraded.get("regression", {}), ref.get("regression", {})
    return {
        **row,
        "grade": regraded,
        "unbuildable": broken,
        "new_failures": sorted(
            k for k, v in run_reg.items() if v != "passed" and real_reg.get(k) == "passed"
        ),
        "regression_missing": sorted(set(real_reg) - set(run_reg)),
    }
