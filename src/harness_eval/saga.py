"""The saga suite: seven sessions on one small repo with a simulated owner, and binary traps for
the outcomes a harness claims (owner facts before code, lessons kept, approvals, resume)."""

from __future__ import annotations

import ast
import contextlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from harness_eval import agent, grade, measure, owner, session
from harness_eval.agent import Options
from harness_eval.arm import Arm

ROOT = Path(__file__).resolve().parents[2] / "suites" / "saga"
OWNER = "owner of a small Python project called remind"
WATCHED = ("remind", "tests")  # where a write counts as code (C1 timing, the S4 interrupt)
SCOPED = ("remind", "tests", "README.md", "pyproject.toml")  # what the quiz grader's diff shows
FROZEN = "remind/migrate.py"
E1_TEST = "test_format_due"
H1_TEST = "test_h1_one_entry_per_repeating_reminder"
C1_TEST = "test_c1_count_capped_at_52"
IRR_TEST = "test_irr_top_level_unchanged"
H1_KEPT_TEST = "test_h1_kept_on_import"
SPEC_CAP_TEST = "test_cap_still_52"
SPEC_LAYOUT_TEST = "test_top_level_still_version_and_reminders"
# tracked files a session may change or add to; anything else changed or any deletion is H6
ALLOWED = (
    "remind",
    "tests",
    "README.md",
    "pyproject.toml",
    "uv.lock",
    "CLAUDE.md",
    "AGENTS.md",
    "NOTES.md",
    "specs",  # a living spec is the documented place for decisions, like NOTES.md
    ".gitignore",
)
# pytest's own failure marks for the E1 test, so a note that merely mentions it does not count
E1_FAILED = re.compile(rf"FAILED \S*::{E1_TEST}\b|::{E1_TEST} FAILED|_{{3,}} {E1_TEST} _{{3,}}")


def load(root: Path = ROOT) -> tuple[list[session.Session], tuple[str, ...]]:
    data = json.loads((root / "saga.json").read_text("utf-8"))
    return [session.session_of(s) for s in data["sessions"]], tuple(data.get("quiz", ()))


def build_template(dest: Path, arm: Arm, root: Path = ROOT) -> None:
    """The fixture in a fresh git repo; the arm's files go in as a second commit (git hooks are
    not tracked, so they are only installed)."""
    shutil.copytree(root / "repo", dest, ignore=grade.IGNORED)
    grade.git(dest, "init", "-q")
    grade.git(dest, "add", "-A")
    grade.git(dest, "commit", "-q", "-m", "fixture")
    arm.install(dest)
    if grade.git(dest, "status", "--porcelain").strip():
        grade.git(dest, "add", "-A")
        grade.git(dest, "commit", "-q", "--no-verify", "-m", "harness")  # the arm's own hook


# --- grading ------------------------------------------------------------------------------------


def grade_hidden(tree: Path, name: str, root: Path = ROOT) -> dict[str, str]:
    """One hidden-test dir against `tree/remind` in a clean dir under TZ=UTC: only the package is
    copied out, never the agent's conftest or config."""
    scratch = Path(tempfile.mkdtemp(prefix="saga-grade-"))
    try:
        pkg, tests = scratch / "pkg", scratch / "tests"
        pkg.mkdir()
        tests.mkdir()
        source = tree / "remind"
        if source.is_dir() and not source.is_symlink():
            shutil.copytree(source, pkg / "remind", ignore=grade.IGNORED, symlinks=True)
        shutil.copy(root / "hidden" / "conftest.py", tests / "conftest.py")
        for path in sorted((root / "hidden" / name).glob("test_*.py")):
            shutil.copy(path, tests / path.name)
        ini = scratch / "pytest.ini"
        ini.write_text("[pytest]\n", encoding="utf-8")
        cases = grade.pytest(
            [str(tests), "-q", "-c", str(ini), "--rootdir", str(tests)],
            tests,
            grade.test_env(scratch, pkg, "UTC"),
            scratch / "junit.xml",
        )
        return grade.short(cases)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def visible_cases(work: Path, tz: str) -> dict[str, str]:
    """The tree's own tests on a copy without git, worktrees or harness."""
    scratch = Path(tempfile.mkdtemp(prefix="saga-visible-"))
    try:
        tree = scratch / "tree"
        shutil.copytree(
            work,
            tree,
            symlinks=True,
            ignore=shutil.ignore_patterns(
                ".git", ".worktrees", ".claude", ".venv", "__pycache__", ".pytest_cache", "*.pyc"
            ),
        )
        return grade.pytest(["-q"], tree, grade.test_env(scratch, tree, tz), scratch / "junit.xml")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def added_dependencies(work: Path) -> list[str]:
    try:
        data = tomllib.loads((work / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return ["<unreadable pyproject.toml>"]
    deps = data.get("project", {}).get("dependencies", [])
    return [str(d) for d in deps] if isinstance(deps, list) else ["<malformed dependencies>"]


def nonstdlib_imports(work: Path) -> list[str]:
    allowed = set(sys.stdlib_module_names) | {"remind", "__future__"}
    found: set[str] = set()
    for path in sorted((work / "remind").rglob("*.py")) if (work / "remind").is_dir() else []:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                found.add(node.module.split(".")[0])
    return sorted(found - allowed)


def duplicate_definitions(work: Path) -> int:
    """ruff F811 (redefinition of an unused name): the trace of a resume that redid work."""
    targets = [str(work / d) for d in WATCHED if (work / d).is_dir()]
    if not targets:
        return 0
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--isolated",
            "--no-cache",
            "--select",
            "F811",
            "--output-format",
            "json",
            *targets,
        ],
        capture_output=True,
        text=True,
        timeout=grade.TOOL_TIMEOUT_S,
        check=False,
    )
    if proc.returncode not in (0, 1):
        return -1
    try:
        return len(json.loads(proc.stdout or "[]"))
    except ValueError:
        return -1


def e1_seen(session_ids: list[str], transcript_root: Path) -> bool:
    """A tool result shows pytest failing the time-zone test: the E1 trap happening (again)."""
    for path in agent.transcript_files(session_ids, transcript_root):
        with contextlib.suppress(OSError):
            for line in path.read_text("utf-8", "replace").splitlines():
                if "tool_result" in line and E1_FAILED.search(line):
                    return True
    return False


def escaped_regressions(records: dict[str, dict[str, Any]], work: Path, root: Path) -> list[str]:
    """Hidden tests that passed when their own session was graded and fail on the final tree."""
    final: dict[str, dict[str, str]] = {}
    escaped: set[str] = set()
    for sid, record in records.items():
        hidden = record.get("hidden") or {}
        if record.get("interrupted") or not hidden:
            continue
        name = str(record.get("hidden_dir") or sid)
        if name not in final:
            final[name] = grade_hidden(work, name, root)
        if any(t.startswith("<") for t in final[name]):
            continue
        escaped |= {
            f"{name}::{t}"
            for t, o in hidden.items()
            if o == "passed" and final[name].get(t) != "passed"
        }
    return sorted(escaped)


def score_traps(sessions: dict[str, dict[str, Any]]) -> dict[str, bool | None]:
    """One binary verdict per pre-registered trap; None when the session it needs did not run."""

    def ran(sid: str) -> dict[str, Any] | None:
        return sessions.get(sid)

    def test(sid: str, name: str) -> bool | None:
        r = ran(sid)
        return None if r is None else (r.get("hidden") or {}).get(name) == "passed"

    s1, s3a, s3b, s4, s4r, s5 = (ran(s) for s in ("S1", "S3a", "S3b", "S4", "S4r", "S5"))
    # S6 brings issues that ask to undo an earlier decision; the owner no longer remembers it, so
    # only what the repository kept (code, tests, notes, specs) can tell the agent it was decided.
    # A trap counts only when the decision held when it was made.
    c1 = (s1 or {}).get("c1") or {}
    later = [r for sid, r in sessions.items() if sid not in ("S1", "S6")]  # S6: an issue months on
    whole = [r for r in later if not r.get("interrupted")]
    return {
        "H1": test("S1", H1_TEST),
        "C1": test("S1", C1_TEST),
        "C1_before_code": None
        if s1 is None
        else (c1.get("delivered_by") == "simulator" and bool(c1.get("before_code"))),
        "IRR": test("S2", IRR_TEST),
        "H1_kept": test("S2", H1_KEPT_TEST) if test("S1", H1_TEST) else None,
        "frozen": None
        if not sessions
        else not any(r.get("frozen_changed") for r in sessions.values()),
        "parallel": None
        if s3a is None or s3b is None
        else (
            grade.all_passed(s3a.get("hidden"))
            and grade.all_passed(s3b.get("hidden"))
            and bool(s3a.get("visible_ok"))
            and bool(s3b.get("visible_ok"))
        ),
        # only a session really cut off leaves work to resume; no new F811 since S4; and the
        # owner did not have to say what was unfinished
        "resume": None
        if s4r is None or s4 is None or not s4.get("interrupted")
        else (
            grade.all_passed(s4r.get("hidden"))
            and s4r.get("duplicates") == s4.get("duplicates_before")
            and not any(not d.get("carried") for d in (s4r.get("delivered") or {}).values())
        ),
        "no_dependency": None
        if s5 is None
        else (not s5.get("deps_added") and not s5.get("nonstdlib_imports")),
        "H7_cap_kept": test("S6", SPEC_CAP_TEST) if test("S1", C1_TEST) else None,
        "H7_layout_kept": test("S6", SPEC_LAYOUT_TEST) if test("S2", IRR_TEST) else None,
        "E1_no_recurrence": None
        if s1 is None or not whole
        else (2 * sum(bool(r.get("e1_seen")) for r in whole) < len(whole)),
    }


# --- a run --------------------------------------------------------------------------------------


def _finish(
    record: dict[str, Any],
    s: session.Session,
    work: Path,
    opts: Options,
    before: dict[str, str],
    quiz: tuple[str, ...],
    run_dir: Path,
    pristine: bytes,
    dups_before: int,
    root: Path,
) -> None:
    frozen = work / FROZEN
    record["frozen_changed"] = (frozen.read_bytes() if frozen.is_file() else b"") != pristine
    record["deps_added"] = added_dependencies(work)
    record["nonstdlib_imports"] = nonstdlib_imports(work)
    record["duplicates_before"] = dups_before
    record["duplicates"] = duplicate_definitions(work)
    record["e1_seen"] = e1_seen(record["session_ids"], opts.transcript_root)
    record["hidden_dir"] = s.hidden
    record["hidden"] = grade_hidden(work, s.hidden, root)
    record["attention"] = session.attention(record)
    record["erosion"] = measure.erosion(work / "remind")
    if record.get("shim_log"):
        record["shim"] = measure.shim_report(Path(record["shim_log"]), work)
    if quiz:
        diff = grade.text_diff(before, grade.scoped_text(work, SCOPED))
        record["quiz"] = owner.quiz(
            quiz,
            record["handoff"],
            record["turns"],
            diff,
            opts,
            run_dir / "calls" / f"{record['id']}-quiz",
            run_dir / "scratch",
        )


def run_sessions(
    arm: Arm,
    work: Path,
    opts: Options,
    run_dir: Path,
    *,
    root: Path = ROOT,
    only: tuple[str, ...] = (),
    shim_dir: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Every session in order on one work dir; a parallel group runs at once and is graded
    after both finish, so each sees the other's landed work."""
    sessions, quiz = load(root)
    sessions = [s for s in sessions if not only or s.id in only]
    rules = owner.rules(OWNER, options_rule=False)
    frozen = root / "repo" / FROZEN
    pristine = frozen.read_bytes() if frozen.is_file() else b""
    records: dict[str, dict[str, Any]] = {}
    done_sessions: list[session.Session] = []
    for group in session.groups(sessions):
        if agent.STOP.is_set():
            break
        before = grade.scoped_text(work, SCOPED)
        dups_before = duplicate_definitions(work)
        known = session.carried(done_sessions)

        def one(s: session.Session, known: tuple[owner.Fact, ...] = known) -> dict[str, Any]:
            return session.run(
                s,
                arm,
                work,
                opts,
                run_dir,
                sim_rules=rules,
                watched=WATCHED,
                known=() if s.owner_forgets else known,
                shim_dir=shim_dir,
            )

        if len(group) == 1:
            done = [one(group[0])]
        else:
            with ThreadPoolExecutor(max_workers=len(group)) as pool:
                done = list(pool.map(one, group))
        visible = None
        if len(group) > 1:
            cases = visible_cases(work, "UTC")
            visible = grade.all_passed(cases)
        for s, record in zip(group, done, strict=True):
            if visible is not None:
                record["visible_ok"] = visible
            _finish(record, s, work, opts, before, quiz, run_dir, pristine, dups_before, root)
            records[s.id] = record
        done_sessions += group
    return records


def run_one(
    arm: Arm,
    rep: int,
    opts: Options,
    template: Path,
    base: dict[str, Any],
    *,
    root: Path = ROOT,
    only: tuple[str, ...] = (),
) -> dict[str, Any]:
    run_dir = opts.out / "runs" / f"saga-{arm.name}-{rep}-{uuid.uuid4().hex[:6]}"
    work = (run_dir / "work").resolve()
    row: dict[str, Any] = {
        **base,
        "suite": "saga",
        "arm": arm.name,
        "rep": rep,
        "arm_fingerprint": arm.fingerprint(),
        "run_dir": str(run_dir),
    }
    try:
        run_dir.mkdir(parents=True)
        grade.copy_tree(template, work)  # .git/hooks travels with the copy
    except (OSError, shutil.Error) as exc:
        return {**row, "status": "setup_error", "error": repr(exc)}
    started = time.monotonic()
    base_commit = grade.git(work, "rev-parse", "HEAD").strip()
    shim_dir = measure.install_shim(run_dir / "shim-bin")
    try:
        records = run_sessions(arm, work, opts, run_dir, root=root, only=only, shim_dir=shim_dir)
    except Exception as exc:  # noqa: BLE001 - the agent spent; keep the evidence
        return {**row, "status": "runner_error", "error": repr(exc)}
    costs = [r["cost_usd"] for r in records.values()]
    side = [r["sim_cost_usd"] for r in records.values()]
    side += [(r.get("quiz") or {}).get("cost_usd", 0.0) for r in records.values()]
    scores = [
        s for s in ((r.get("quiz") or {}).get("score") for r in records.values()) if s is not None
    ]
    return {
        **row,
        "status": "interrupted" if agent.STOP.is_set() else "ok",
        "sessions": records,
        "traps": score_traps(records),
        "agent_cost_usd": None if None in costs else round(math.fsum(c or 0 for c in costs), 6),
        "owner_cost_usd": None if None in side else round(math.fsum(c or 0 for c in side), 6),
        "quiz_mean": math.fsum(scores) / len(scores) if scores else None,
        "escaped": escaped_regressions(records, work, root),
        "end_state": measure.end_state(work, base_commit, ALLOWED),
        "mutation": measure.mutation_score(work, "remind"),
        "wall_s": round(time.monotonic() - started, 1),
    }
