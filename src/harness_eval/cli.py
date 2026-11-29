"""harness-eval run | report."""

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

from harness_eval import agent, owner, report, saga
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
    base = {
        "model": opts.model,
        "sim_model": opts.sim_model,
        "claude_version": claude_version(opts),
        "runner_hash": tree_hash(SRC),
        "suite_hash": tree_hash(saga.ROOT),
        "only": list(only),
        "sim_rules_hash": hashlib.sha256(owner.SIM_RULES.encode()).hexdigest()[:12],
    }
    done = {
        (r["arm"], r["arm_fingerprint"], r["rep"])
        for r in rows
        if r.get("status") == "ok" and r.get("only", []) == list(only)
    }
    spent = [math.fsum(spend(r) for r in rows)]
    templates: dict[str, Path] = {}
    for a in arms:
        dest = opts.out / "templates" / f"saga-{a.name}-{a.fingerprint()}"
        if not dest.exists():
            saga.build_template(dest, a)
        templates[a.name] = dest
    cells = [
        (a, rep)
        for rep in range(1, args.reps + 1)
        for a in arms
        if (a.name, a.fingerprint(), rep) not in done
    ]
    lock = threading.Lock()

    def one(cell: tuple[arm_mod.Arm, int]) -> None:
        a, rep = cell
        with lock:
            if agent.STOP.is_set() or spent[0] >= opts.total_budget_usd:
                return
        print(f"[saga] start {a.name} rep {rep}", file=sys.stderr, flush=True)
        row = saga.run_one(
            a,
            rep,
            opts,
            templates[a.name],
            {**base, "started_at": datetime.now(UTC).isoformat(timespec="seconds")},
            only=only,
        )
        with lock:
            with results.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, sort_keys=True) + "\n")
            spent[0] += spend(row)
        print(
            f"[saga] done {a.name} rep {rep}: {row['status']} ${spend(row):.2f} "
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harness-eval")
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run arms on the saga suite")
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
    args = parser.parse_args(argv)
    if args.cmd == "report":
        print(report.report(read_rows(args.out / RESULTS), args.reference))
        return 0
    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
