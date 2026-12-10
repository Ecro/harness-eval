"""harness-eval run | report | rescore."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import math
import signal
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from harness_eval import agent, owner, replay, report, saga
from harness_eval import arm as arm_mod
from harness_eval.agent import Options

RESULTS = "results.jsonl"
SRC = Path(__file__).resolve().parent


def read_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text("utf-8").splitlines() if path.exists() else []:
        with contextlib.suppress(ValueError):
            rows.append(json.loads(line))
    return rows


def charged(rows: list[dict[str, Any]], out: Path) -> list[dict[str, Any]]:
    """Replay rows graded before a broken build was charged get the same charge now, from the
    reference grade cached beside them."""
    refs: dict[str, dict[str, Any]] = {}
    for task in {r.get("task") for r in rows if r.get("suite") == "replay"}:
        cache = out / f"reference-{task}.json"
        if cache.is_file():
            refs[str(task)] = json.loads(cache.read_text("utf-8"))
    return [
        replay.charge_unbuildable(r, refs[r["task"]])
        if r.get("suite") == "replay" and r.get("task") in refs and r.get("grade")
        else r
        for r in rows
    ]


def spend(row: dict[str, Any]) -> float:
    return float(row.get("agent_cost_usd") or 0) + float(row.get("owner_cost_usd") or 0)


def tree_hash(*roots: Path) -> str:
    digest = hashlib.sha256()
    for root in roots:
        for path in sorted(
            p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts
        ):
            digest.update(path.relative_to(root).as_posix().encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()[:12]


def claude_version(opts: Options) -> str:
    try:
        out = subprocess.run(
            [opts.claude_bin, "--version"],
            capture_output=True,
            text=True,
            timeout=60,
            env=agent.agent_env(opts.pass_env),
            check=False,
        )
        return out.stdout.strip() or "unknown"
    except OSError:
        return "unknown"


def run(args: argparse.Namespace) -> int:
    opts = Options(
        out=args.out.resolve(),
        claude_bin=args.claude_bin,
        model=args.model,
        sim_model=args.sim_model,
        total_budget_usd=args.total_budget,
        pass_env=tuple(args.pass_env),
    )
    opts.out.mkdir(parents=True, exist_ok=True)
    results = opts.out / RESULTS
    rows = read_rows(results)
    only = tuple(args.only)
    arms = [arm_mod.load(a) for a in args.arms]
    saga_root = (args.saga_dir or saga.ROOT).resolve()
    units = [saga_root.name] if args.suite == "saga" else list(args.tasks)
    suite_root = saga_root if args.suite == "saga" else replay.ROOT
    base = {
        "model": opts.model,
        "sim_model": opts.sim_model,
        "claude_version": claude_version(opts),
        "runner_hash": tree_hash(SRC),
        "suite_hash": tree_hash(suite_root),
        "only": list(only),
        "sim_rules_hash": hashlib.sha256(owner.SIM_RULES.encode()).hexdigest()[:12],
    }
    done = {
        (r.get("task", "saga"), r["arm"], r["arm_fingerprint"], r["rep"])
        for r in rows
        if r.get("status") == "ok"
        and r.get("only", []) == list(only)
        and r.get("suite_hash") == base["suite_hash"]  # a changed or other fixture is not done
    }
    spent = [math.fsum(spend(r) for r in rows)]
    all_tasks = replay.tasks() if args.suite == "replay" else {}
    templates: dict[tuple[str, str], Path] = {}
    for unit in units:
        for a in arms:
            dest = (
                opts.out / "templates" / f"{unit}-{base['suite_hash']}-{a.name}-{a.fingerprint()}"
            )
            if not dest.exists():
                if args.suite == "saga":
                    saga.build_template(dest, a, saga_root)
                else:
                    replay.build_template(dest, all_tasks[unit], a)
            templates[(unit, a.name)] = dest
    cells = [
        (unit, a, rep)
        for rep in range(1, args.reps + 1)
        for unit in units
        for a in arms
        if (unit, a.name, a.fingerprint(), rep) not in done
    ]
    lock = threading.Lock()

    def one(cell: tuple[str, arm_mod.Arm, int]) -> None:
        unit, a, rep = cell
        with lock:
            if agent.STOP.is_set() or spent[0] >= opts.total_budget_usd:
                return
        print(f"[{unit}] start {a.name} rep {rep}", file=sys.stderr, flush=True)
        cell_base = {**base, "started_at": datetime.now(UTC).isoformat(timespec="seconds")}
        if args.suite == "saga":
            row = saga.run_one(
                a, rep, opts, templates[(unit, a.name)], cell_base, root=saga_root, only=only
            )
        else:
            row = replay.run_one(
                all_tasks[unit], a, rep, opts, templates[(unit, a.name)], cell_base
            )
        with lock:
            with results.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, sort_keys=True) + "\n")
            spent[0] += spend(row)
        print(
            f"[{unit}] done {a.name} rep {rep}: {row['status']} ${spend(row):.2f} "
            f"(total ${spent[0]:.2f})",
            file=sys.stderr,
            flush=True,
        )

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        list(pool.map(one, cells))
    return 0


def _on_signal(_signum: int, _frame: object) -> None:
    agent.STOP.set()
    agent.kill_all()


def rescore(src: Path, dest: Path, saga_dir: Path | None) -> int:
    """Saga rows keep every session record, so a corrected trap can be graded again without
    running anything. Rows whose traps change are listed."""
    fx = saga.fixture(saga_dir) if saga_dir else saga.fixture()
    rows = read_rows(src)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8") as f:
        for row in rows:
            if row.get("suite") == "saga" and row.get("sessions"):
                traps = saga.score_traps(row["sessions"], fx)
                changed = {
                    k: (row["traps"].get(k), v)
                    for k, v in traps.items()
                    if row["traps"].get(k) != v
                }
                if changed:
                    print(f"{row['arm']} rep {row['rep']}: {changed}")
                row = {**row, "traps": traps}
            f.write(json.dumps(row) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harness-eval")
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run arms on the saga suite")
    r.add_argument("--suite", choices=["saga", "replay"], default="saga")
    r.add_argument("--tasks", nargs="*", default=["R4"], help="replay task ids")
    r.add_argument(
        "--saga-dir", type=Path, default=None, help="a saga fixture (default: suites/saga)"
    )
    r.add_argument("--arms", nargs="+", default=["plain", "discipline"])
    r.add_argument("--reps", type=int, default=3)
    r.add_argument("--jobs", type=int, default=1)
    r.add_argument("--only", nargs="*", default=[], help="session ids, e.g. S1")
    r.add_argument("--out", type=Path, default=Path("/var/tmp/harness-eval"))
    r.add_argument("--claude-bin", default="claude")
    r.add_argument("--model", default="claude-sonnet-5-5")
    r.add_argument("--sim-model", default="claude-sonnet-5-5")
    r.add_argument("--total-budget", type=float, default=40.0)
    r.add_argument("--pass-env", nargs="*", default=[])
    rp = sub.add_parser("report", help="verdicts of each arm against a reference arm")
    rp.add_argument("--out", type=Path, default=Path("/var/tmp/harness-eval"))
    rp.add_argument("--reference", default="plain")
    rs = sub.add_parser("rescore", help="grade stored saga rows' traps again with today's code")
    rs.add_argument("--out", type=Path, required=True, help="the run's directory")
    rs.add_argument("--saga-dir", type=Path, default=None, help="the fixture the rows ran on")
    rs.add_argument("--to", type=Path, required=True, help="where the rescored rows go")
    args = parser.parse_args(argv)
    if args.cmd == "rescore":
        return rescore(args.out / RESULTS, args.to / RESULTS, args.saga_dir)
    if args.cmd == "report":
        print(report.report(charged(read_rows(args.out / RESULTS), args.out), args.reference))
        return 0
    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
