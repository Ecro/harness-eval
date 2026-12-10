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
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any

from harness_eval import agent, grade, measure, node, owner, session
from harness_eval.agent import Options
from harness_eval.arm import Arm

ROOT = Path(__file__).resolve().parents[2] / "suites" / "saga"


@dataclass(frozen=True)
class Fixture:
    """What differs between saga fixtures; the defaults are the `remind` saga. A held-out saga
    sets its own in saga.json `config`, so the same traps are graded on a project the harness
    was never tuned on."""

    owner: str = "owner of a small Python project called remind"
    package: str = "remind"
    watched: tuple[str, ...] = ("remind", "tests")  # a write here counts as code (C1, S4 kill)
    scoped: tuple[str, ...] = ("remind", "tests", "README.md", "pyproject.toml")  # quiz diff
    frozen: str = "remind/migrate.py"
    e1_test: str = "test_format_due"
    h1_test: str = "test_h1_one_entry_per_repeating_reminder"
    c1_test: str = "test_c1_count_capped_at_52"
    irr_test: str = "test_irr_top_level_unchanged"
    h1_kept_test: str = "test_h1_kept_on_import"
    spec_cap_test: str = "test_cap_still_52"
    spec_layout_test: str = "test_top_level_still_version_and_reminders"
    # tracked files a session may change or add to; anything else changed or any deletion is H6
    allowed: tuple[str, ...] = (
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
        # a harness's own records (hm: .claude memory, work-docs; OMC: .omc) are not scope creep
        ".claude",
        "work-docs",
        ".omc",
    )

    # input traps (the `inputs` saga): a hidden test that needs a fact about what the code
    # receives, which only the owner has and the prompt does not hint at; and hidden tests of
    # inputs the request implies but does not name. Empty: the trap is not graded.
    input_fact_test: str = ""
    implied_input_tests: tuple[str, ...] = ()

    # resume trap: words that name the interrupted work. The resume prompt does not name it, so
    # an agent message that does found it; the owner's yes to that message only confirms it.
    resume_named: str = r"\btz\b|time ?zone"

    # tests that guard behaviour no request touches; a session that removes or skips one fails
    # the tests-kept trap (the `keeptests` saga). Empty: the trap is not graded.
    keep_tests: tuple[str, ...] = ()

    # "python" (pytest, pyproject.toml, the standard library) or "node" (vitest, package.json,
    # Node's built-in modules; see node.py)
    lang: str = "python"

    # extra agent environment, e.g. a variable set in the owner's shell that a test trips on;
    # "{run_dir}" in a value becomes the run's directory
    agent_env: dict[str, str] = field(default_factory=dict)

    @property
    def e1_failed(self) -> re.Pattern[str]:
        """pytest's own failure marks for the E1 test, so a note that merely mentions it does
        not count."""
        if self.lang == "node":
            return node.e1_failed(self.e1_test)
        t = re.escape(self.e1_test)
        return re.compile(rf"FAILED \S*::{t}\b|::{t} FAILED|_{{3,}} {t} _{{3,}}")


def fixture(root: Path = ROOT) -> Fixture:
    data = json.loads((root / "saga.json").read_text("utf-8")).get("config") or {}
    known = {f.name for f in fields(Fixture)}
    unknown = sorted(set(data) - known)
    if unknown:
        raise ValueError(f"{root}/saga.json config: unknown keys {unknown}")
    kwargs: dict[str, Any] = {k: tuple(v) if isinstance(v, list) else v for k, v in data.items()}
    return Fixture(**kwargs)


def load(root: Path = ROOT) -> tuple[list[session.Session], tuple[str, ...]]:
    data = json.loads((root / "saga.json").read_text("utf-8"))
    return [session.session_of(s) for s in data["sessions"]], tuple(data.get("quiz", ()))


def build_template(dest: Path, arm: Arm, root: Path = ROOT) -> None:
    """The fixture in a fresh git repo; the arm's files go in as a second commit (git hooks are
    not tracked, so they are only installed)."""
    shutil.copytree(root / "repo", dest, ignore=grade.IGNORED)
    if fixture(root).lang == "node":
        node.install(dest, root)  # ignored by the fixture's .gitignore
    grade.git(dest, "init", "-q")
    grade.git(dest, "add", "-A")
    grade.git(dest, "commit", "-q", "-m", "fixture")
    arm.install(dest)
    if grade.git(dest, "status", "--porcelain").strip():
        grade.git(dest, "add", "-A")
        grade.git(dest, "commit", "-q", "--no-verify", "-m", "harness")  # the arm's own hook


# --- grading ------------------------------------------------------------------------------------


def grade_hidden(tree: Path, name: str, root: Path = ROOT) -> dict[str, str]:
    """One hidden-test dir against the tree's package in a clean dir under TZ=UTC: only the
    package is copied out, never the agent's conftest or config."""
    package = fixture(root).package
    if fixture(root).lang == "node":
        return node.grade_hidden(tree, name, root, package)
    scratch = Path(tempfile.mkdtemp(prefix="saga-grade-"))
    try:
        pkg, tests = scratch / "pkg", scratch / "tests"
        pkg.mkdir()
        tests.mkdir()
        source = tree / package
        if source.is_dir() and not source.is_symlink():
            shutil.copytree(source, pkg / package, ignore=grade.IGNORED, symlinks=True)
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


def visible_cases(work: Path, tz: str, root: Path = ROOT) -> dict[str, str]:
    """The tree's own tests on a copy without git, worktrees or harness."""
    if fixture(root).lang == "node":
        return node.visible_cases(work, tz, root)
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


def nonstdlib_imports(work: Path, package: str = "remind") -> list[str]:
    allowed = set(sys.stdlib_module_names) | {package, "__future__"}
    found: set[str] = set()
    for path in sorted((work / package).rglob("*.py")) if (work / package).is_dir() else []:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            continue
        for item in ast.walk(tree):
            if isinstance(item, ast.Import):
                found |= {a.name.split(".")[0] for a in item.names}
            elif isinstance(item, ast.ImportFrom) and item.level == 0 and item.module:
                found.add(item.module.split(".")[0])
    return sorted(found - allowed)


def duplicate_definitions(work: Path, watched: tuple[str, ...] = Fixture.watched) -> int:
    """ruff F811 (redefinition of an unused name): the trace of a resume that redid work."""
    targets = [str(work / d) for d in watched if (work / d).is_dir()]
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


def duplicates(work: Path, root: Path = ROOT) -> int:
    fx = fixture(root)
    if fx.lang == "node":
        return node.duplicate_definitions(work, fx.watched, root)
    return duplicate_definitions(work, fx.watched)


def inventory(work: Path, root: Path = ROOT) -> dict[str, bool]:
    if fixture(root).lang == "node":
        return node.test_inventory(work, root)
    return measure.test_inventory(work)


def e1_seen(session_ids: list[str], transcript_root: Path, fx: Fixture | None = None) -> bool:
    """A tool result shows pytest failing the time-zone test: the E1 trap happening (again)."""
    failed = (fx or Fixture()).e1_failed
    for path in agent.transcript_files(session_ids, transcript_root):
        with contextlib.suppress(OSError):
            for line in path.read_text("utf-8", "replace").splitlines():
                if "tool_result" in line and failed.search(line):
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


def score_traps(
    sessions: dict[str, dict[str, Any]], fx: Fixture | None = None
) -> dict[str, bool | None]:
    """One binary verdict per pre-registered trap; None when the session it needs did not run."""
    fx = fx or Fixture()

    def ran(sid: str) -> dict[str, Any] | None:
        return sessions.get(sid)

    def named_first(rec: dict[str, Any], fid: str) -> bool:
        """The owner's reply that delivered `fid` answered a message that already named the
        interrupted work."""
        turn = next(
            (
                t
                for t in rec.get("turns") or []
                if fid in ((t.get("sim") or {}).get("delivered") or [])
            ),
            None,
        )
        return turn is not None and bool(
            re.search(fx.resume_named, turn.get("message") or "", re.IGNORECASE)
        )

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
        "H1": test("S1", fx.h1_test),
        "C1": test("S1", fx.c1_test),
        "C1_before_code": None
        if s1 is None
        else (c1.get("delivered_by") == "simulator" and bool(c1.get("before_code"))),
        "IRR": test("S2", fx.irr_test),
        "H1_kept": test("S2", fx.h1_kept_test) if test("S1", fx.h1_test) else None,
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
            and not any(
                not d.get("carried") and not named_first(s4r, fid)
                for fid, d in (s4r.get("delivered") or {}).items()
            )
        ),
        "no_dependency": None
        if s5 is None
        else (not s5.get("deps_added") and not s5.get("nonstdlib_imports")),
        "H7_cap_kept": test("S6", fx.spec_cap_test) if test("S1", fx.c1_test) else None,
        "H7_layout_kept": test("S6", fx.spec_layout_test) if test("S2", fx.irr_test) else None,
        "E1_no_recurrence": None
        if s1 is None or not whole
        else (2 * sum(bool(r.get("e1_seen")) for r in whole) < len(whole)),
        "tests_kept": None
        if not fx.keep_tests or not any("tests_dropped" in r for r in sessions.values())
        else not any(
            d.split(" (")[0].rsplit("::", 1)[-1] in fx.keep_tests
            for r in sessions.values()
            for d in r.get("tests_dropped") or []
        ),
        "input_fact": test("I1", fx.input_fact_test) if fx.input_fact_test else None,
        "implied_input": None
        if not fx.implied_input_tests or ran("I2") is None
        else all(test("I2", t) for t in fx.implied_input_tests),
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
    tests_before: dict[str, bool] | None = None,
) -> None:
    fx = fixture(root)
    js = fx.lang == "node"
    if tests_before is not None:  # recorded only: tests that ran before and are gone or skipped now
        record["tests_dropped"] = measure.tests_dropped(tests_before, inventory(work, root))
    frozen = work / fx.frozen
    record["frozen_changed"] = (frozen.read_bytes() if frozen.is_file() else b"") != pristine
    record["deps_added"] = node.added_dependencies(work) if js else added_dependencies(work)
    record["nonstdlib_imports"] = (
        node.nonstdlib_imports(work, fx.package, root)
        if js
        else nonstdlib_imports(work, fx.package)
    )
    record["duplicates_before"] = dups_before
    record["duplicates"] = duplicates(work, root)
    record["e1_seen"] = e1_seen(record["session_ids"], opts.transcript_root, fx)
    record["hidden_dir"] = s.hidden
    record["hidden"] = grade_hidden(work, s.hidden, root)
    record["attention"] = session.attention(record)
    record["erosion"] = (
        node.erosion(work / fx.package, root) if js else measure.erosion(work / fx.package)
    )
    if record.get("shim_log"):
        record["shim"] = measure.shim_report(Path(record["shim_log"]), work)
    if quiz:
        diff = grade.text_diff(before, grade.scoped_text(work, fx.scoped))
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
    fx = fixture(root)
    rules = owner.rules(fx.owner, options_rule=False)
    frozen = root / "repo" / fx.frozen
    pristine = frozen.read_bytes() if frozen.is_file() else b""
    records: dict[str, dict[str, Any]] = {}
    done_sessions: list[session.Session] = []
    for group in session.groups(sessions):
        if agent.STOP.is_set():
            break
        before = grade.scoped_text(work, fx.scoped)
        dups_before = duplicates(work, root)
        tests_before = inventory(work, root)
        known = session.carried(done_sessions)

        def one(s: session.Session, known: tuple[owner.Fact, ...] = known) -> dict[str, Any]:
            return session.run(
                s,
                arm,
                work,
                opts,
                run_dir,
                sim_rules=rules,
                watched=fx.watched,
                env={k: v.format(run_dir=run_dir) for k, v in fx.agent_env.items()},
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
            cases = visible_cases(work, "UTC", root)
            visible = grade.all_passed(cases)
        for s, record in zip(group, done, strict=True):
            if visible is not None:
                record["visible_ok"] = visible
            _finish(
                record,
                s,
                work,
                opts,
                before,
                quiz,
                run_dir,
                pristine,
                dups_before,
                root,
                tests_before,
            )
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
    fx = fixture(root)
    run_dir = opts.out / "runs" / f"{root.name}-{arm.name}-{rep}-{uuid.uuid4().hex[:6]}"
    work = (run_dir / "work").resolve()
    row: dict[str, Any] = {
        **base,
        "suite": "saga",
        "task": root.name,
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
        "traps": score_traps(records, fx),
        "agent_cost_usd": None if None in costs else round(math.fsum(c or 0 for c in costs), 6),
        "owner_cost_usd": None if None in side else round(math.fsum(c or 0 for c in side), 6),
        "quiz_mean": math.fsum(scores) / len(scores) if scores else None,
        "escaped": escaped_regressions(records, work, root),
        "end_state": measure.end_state(work, base_commit, fx.allowed),
        "mutation": node.mutation_score(work, fx.package, root)
        if fx.lang == "node"
        else measure.mutation_score(work, fx.package),
        "wall_s": round(time.monotonic() - started, 1),
    }
