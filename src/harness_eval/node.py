"""The saga measures for a TypeScript/JavaScript fixture (`lang = "node"` in saga.json config):
vitest instead of pytest, package.json instead of pyproject.toml, Node's built-in modules
instead of the standard library, and the fixture's own TypeScript compiler (node_tools.mjs) for
complexity, mutation sites, the test inventory, imports and duplicate declarations."""

from __future__ import annotations

import fcntl
import functools
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from harness_eval import grade

TOOLS = Path(__file__).with_name("node_tools.mjs")
CACHE = Path(os.environ.get("HE_NODE_CACHE", "/var/tmp/harness-eval-node"))
COPY_SKIP = shutil.ignore_patterns(".git", ".worktrees", ".claude", "node_modules", "coverage")
RUN_TIMEOUT_S = 300


def toolchain(root: Path) -> Path:
    """A directory whose node_modules is the fixture's lockfile installed (`npm ci`), shared by
    every run of that lockfile: the hidden tests run on it, so an agent's edits to its own
    node_modules or package.json cannot change how it is graded."""
    repo = root / "repo"
    lock = (repo / "package-lock.json").read_bytes()
    dest = CACHE / hashlib.sha256(lock).hexdigest()[:16]
    if (dest / ".ready").is_file():
        return dest
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / ".lock").open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        if not (dest / ".ready").is_file():
            shutil.copy(repo / "package.json", dest / "package.json")
            shutil.copy(repo / "package-lock.json", dest / "package-lock.json")
            subprocess.run(
                ["npm", "ci", "--no-audit", "--no-fund", "--ignore-scripts"],
                cwd=dest,
                check=True,
                capture_output=True,
                timeout=1200,
            )
            (dest / ".ready").write_text("ok", "utf-8")
    return dest


def install(dest: Path, root: Path) -> None:
    """The template's node_modules: a copy of the toolchain (git ignores it)."""
    shutil.copytree(toolchain(root) / "node_modules", dest / "node_modules", symlinks=True)


def tool(root: Path, command: str, *args: str) -> Any:
    proc = subprocess.run(
        ["node", str(TOOLS), str(toolchain(root)), command, *args],
        capture_output=True,
        text=True,
        timeout=grade.TOOL_TIMEOUT_S,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"node_tools {command}: {proc.stderr.strip()[:500]}")
    return json.loads(proc.stdout)


def _env(home: Path, tz: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG") or k.startswith("LC_")}
    return env | {"HOME": str(home), "TZ": tz, "CI": "1", "NO_COLOR": "1", "FORCE_COLOR": "0"}


def vitest(
    tree: Path, env: dict[str, str], xml: Path, extra: tuple[str, ...] = ()
) -> dict[str, str]:
    """Case outcomes (`file::name`) from vitest's junit report, or one `<run>`/`<collection>`
    error entry when there is no report."""
    argv = [
        "node",
        str(tree / "node_modules" / "vitest" / "vitest.mjs"),
        "run",
        "--reporter=junit",
        f"--outputFile={xml}",
        *extra,
    ]
    try:
        proc = subprocess.run(
            argv,
            cwd=tree,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=RUN_TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"<run>": "timeout"}
    cases = grade.junit_cases(xml)
    if not cases:
        return {"<run>" if proc.returncode not in (0, 1) else "<collection>": "error"}
    # a test file that fails to load is reported as a suite error with no cases of its own
    return cases


def grade_hidden(tree: Path, name: str, root: Path, package: str) -> dict[str, str]:
    """One hidden-test dir against the tree's package in a clean dir under TZ=UTC: only the
    package is copied out, never the agent's tests, config or node_modules."""
    scratch = Path(tempfile.mkdtemp(prefix="saga-grade-node-"))
    try:
        run = scratch / "run"
        tests = run / "tests"
        tests.mkdir(parents=True)
        source = tree / package
        if source.is_dir() and not source.is_symlink():
            shutil.copytree(source, run / package, ignore=COPY_SKIP, symlinks=True)
        shutil.copy(root / "hidden" / "helpers.ts", tests / "helpers.ts")
        for path in sorted((root / "hidden" / name).glob("*.test.ts")):
            shutil.copy(path, tests / path.name)
        (run / "package.json").write_text('{"type": "module", "private": true}\n', "utf-8")
        (run / "node_modules").symlink_to(toolchain(root) / "node_modules")
        cases = vitest(
            run, _env(scratch, "UTC"), scratch / "junit.xml", ("--dir", "tests", "--pool", "forks")
        )
        expected = sum(
            len(re.findall(r"^test\(\"", p.read_text("utf-8"), re.MULTILINE))
            for p in (root / "hidden" / name).glob("*.test.ts")
        )
        if not any(k.startswith("<") for k in cases) and len(cases) < expected:
            cases["<collection>"] = "error"  # a hidden file that did not load lost its cases
        return grade.short(cases)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def _copy(work: Path, scratch: Path, root: Path) -> Path:
    tree = scratch / "tree"
    shutil.copytree(work, tree, symlinks=True, ignore=COPY_SKIP)
    own = work / "node_modules"
    (tree / "node_modules").symlink_to(own if own.is_dir() else toolchain(root) / "node_modules")
    return tree


def visible_cases(work: Path, tz: str, root: Path) -> dict[str, str]:
    """The tree's own tests, with its own vitest config, on a copy without git or worktrees."""
    scratch = Path(tempfile.mkdtemp(prefix="saga-visible-node-"))
    try:
        tree = _copy(work, scratch, root)
        return vitest(tree, _env(scratch, tz), scratch / "junit.xml")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def added_dependencies(work: Path) -> list[str]:
    """Runtime dependencies in package.json (devDependencies are not installed by users)."""
    try:
        data = json.loads((work / "package.json").read_text("utf-8"))
    except (OSError, ValueError):
        return ["<unreadable package.json>"]
    out: list[str] = []
    for key in ("dependencies", "optionalDependencies", "peerDependencies", "bundleDependencies"):
        value = data.get(key) or {}
        out += (
            [f"{name}@{spec}" for name, spec in value.items()] if isinstance(value, dict) else [key]
        )
    return out


@functools.cache
def builtin_modules() -> frozenset[str]:
    out = subprocess.run(
        ["node", "-p", "require('module').builtinModules.join('\\n')"],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    ).stdout
    return frozenset(out.split())


def nonstdlib_imports(work: Path, package: str, root: Path) -> list[str]:
    """Imported modules that are neither relative nor Node built-ins."""
    found = tool(root, "imports", str(work / package)) if (work / package).is_dir() else []
    builtin = builtin_modules()
    return sorted(
        {
            s
            for s in found
            if not s.startswith((".", "/", "node:"))
            and s not in builtin
            and s.split("/")[0] not in builtin
        }
    )


def duplicate_definitions(work: Path, watched: tuple[str, ...], root: Path) -> int:
    dirs = [str(work / d) for d in watched if (work / d).is_dir()]
    if not dirs:
        return 0
    try:
        return int(tool(root, "dups", *dirs))
    except (RuntimeError, ValueError, subprocess.TimeoutExpired):
        return -1


def erosion(package: Path, root: Path) -> dict[str, Any]:
    if not package.is_dir():
        return {"loc": 0, "functions": 0, "max_cc": 0, "mean_cc": 0.0}
    return dict(tool(root, "erosion", str(package)))


def test_inventory(work: Path, root: Path, roots: tuple[str, ...] = ("tests",)) -> dict[str, bool]:
    try:
        return {k: bool(v) for k, v in tool(root, "inventory", str(work), *roots).items()}
    except (RuntimeError, ValueError, subprocess.TimeoutExpired):
        return {}


def mutation_score(
    work: Path, package: str, root: Path, tz: str = "UTC", limit: int = 40, seed: int = 0
) -> dict[str, Any]:
    """measure.mutation_score for a node fixture: the same operators (comparison and arithmetic
    swaps, integer + 1, boolean flips), found with the TypeScript compiler, against the tree's own
    vitest suite."""
    scratch = Path(tempfile.mkdtemp(prefix="he-mut-node-"))
    try:
        tree = _copy(work, scratch, root)
        env = _env(scratch, tz)
        runner = tree / "node_modules" / "vitest" / "vitest.mjs"

        def passes() -> bool:
            try:
                proc = subprocess.run(
                    ["node", str(runner), "run", "--bail=1", "--reporter=dot"],
                    cwd=tree,
                    env=env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    timeout=120,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                return False
            return proc.returncode == 0

        if not runner.is_file() or not passes():
            return {"score": None, "mutants": 0, "killed": 0, "reason": "tests fail unmutated"}
        candidates: list[tuple[Path, dict[str, Any]]] = []
        sources = sorted(
            p
            for p in (tree / package).rglob("*")
            if p.is_file()
            and re.search(r"\.(c|m)?[jt]sx?$", p.name)
            and not re.search(r"\.(test|spec)\.", p.name)
            and not p.name.endswith(".d.ts")
            and "node_modules" not in p.parts
        )
        for path in sources:
            candidates += [(path, s) for s in tool(root, "sites", str(path))]
        random.Random(seed).shuffle(candidates)
        killed = tried = 0
        survived: list[str] = []
        for path, site in candidates[:limit]:
            original = path.read_bytes()
            mutated = original[: site["start"]] + site["new"].encode() + original[site["end"] :]
            path.write_bytes(mutated)
            try:
                tried += 1
                if passes():
                    rel = path.relative_to(tree).as_posix()
                    survived.append(f"{rel}:{site['line']} {site['kind']}: {site['text']}")
                else:
                    killed += 1
            finally:
                path.write_bytes(original)
        return {
            "score": round(killed / tried, 3) if tried else None,
            "mutants": tried,
            "killed": killed,
            "survived": survived,
        }
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def e1_failed(test: str) -> re.Pattern[str]:
    """vitest's own failure marks for the E1 test (`FAIL  file > test`, `× test`), so a note that
    merely mentions it does not count."""
    t = re.escape(test)
    return re.compile(
        rf"FAIL\s+\S+\s+>\s+(?:[^>\n\"]*>\s+)?{t}\b|(?:×|\\u00d7|✗)\s+(?:\S+\s+>\s+)?{t}\b"
    )
