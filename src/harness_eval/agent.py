"""Run one headless Claude Code call in its own process group, and price what it spent."""

from __future__ import annotations

import contextlib
import itertools
import json
import math
import os
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SETTING_SOURCES = "project,local"  # never `user`: the operator's own settings must not leak in
POLL_S = 0.5
REAP_S = 10
# The agent sees only these (plus LC_*); anything else needs --pass-env.
AGENT_ENV = (
    "PATH",
    "HOME",
    "USER",
    "LOGNAME",
    "LANG",
    "TERM",
    "TMPDIR",
    "TZ",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "ANTHROPIC_BASE_URL",
    "CLAUDE_CODE_OAUTH_TOKEN",
    "CLAUDE_CONFIG_DIR",
    "HTTPS_PROXY",
    "HTTP_PROXY",
    "NO_PROXY",
    "ALL_PROXY",
    "https_proxy",
    "http_proxy",
    "no_proxy",
    "all_proxy",
    "SSL_CERT_FILE",
    "SSL_CERT_DIR",
    "REQUESTS_CA_BUNDLE",
    "NODE_EXTRA_CA_CERTS",
)
STOP = threading.Event()  # set on Ctrl-C or when the budget is spent
_LIVE: set[int] = set()
_LIVE_LOCK = threading.Lock()


@dataclass(frozen=True)
class Options:
    out: Path
    claude_bin: str = "claude"
    model: str = "claude-sonnet-5-5"
    sim_model: str = "claude-sonnet-5-5"
    max_turns: int = 300
    timeout_s: int = 7200
    max_budget_usd: float = 20.0  # per agent call
    sim_budget_usd: float = 0.5
    total_budget_usd: float = 40.0
    pass_env: tuple[str, ...] = ()
    max_replies: int = 5
    interrupt_delay_s: float = 5.0
    agent_tz: str = "Asia/Seoul"
    transcript_root: Path = field(default_factory=lambda: transcript_root())


def transcript_root() -> Path:
    config = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(config) / "projects" if config else Path.home() / ".claude" / "projects"


def agent_env(extra: tuple[str, ...] = (), tz: str | None = None) -> dict[str, str]:
    keep = {*AGENT_ENV, *extra}
    env = {k: v for k, v in os.environ.items() if k in keep or k.startswith("LC_")}
    if tz:
        env["TZ"] = tz
    return env


def kill_all() -> None:
    with _LIVE_LOCK:
        pids = list(_LIVE)
    for pid in pids:
        _killpg(pid)


def _killpg(pid: int) -> None:
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(pid, signal.SIGKILL)


def invoke(
    argv: list[str],
    cwd: Path,
    log_base: Path,
    timeout_s: int,
    env: dict[str, str],
    *,
    stdin: Path | None = None,
    should_kill: Callable[[], bool] | None = None,
) -> tuple[str, int | None, bool]:
    """(stdout, exit code or None on timeout/kill, killed). Output goes to log_base.stdout and
    .stderr so parallel calls never share a file."""
    log_base.parent.mkdir(parents=True, exist_ok=True)
    out_path, err_path = log_base.with_suffix(".stdout"), log_base.with_suffix(".stderr")
    killed, code = False, None
    with contextlib.ExitStack() as stack:
        out_f = stack.enter_context(out_path.open("w"))
        err_f = stack.enter_context(err_path.open("w"))
        in_f: Any = stack.enter_context(stdin.open("rb")) if stdin else subprocess.DEVNULL
        proc = subprocess.Popen(
            argv,
            cwd=cwd,
            env=env,
            stdin=in_f,
            stdout=out_f,
            stderr=err_f,
            text=True,
            start_new_session=True,
        )
        with _LIVE_LOCK:
            _LIVE.add(proc.pid)
        deadline = time.monotonic() + timeout_s
        try:
            while not STOP.is_set() and time.monotonic() < deadline:
                if should_kill is not None and should_kill():
                    killed = True
                    break
                try:
                    code = proc.wait(timeout=POLL_S)
                    break
                except subprocess.TimeoutExpired:
                    continue
        finally:
            _killpg(proc.pid)
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=REAP_S)
            with _LIVE_LOCK:
                _LIVE.discard(proc.pid)
    if killed:
        code = None
    return out_path.read_text("utf-8", "replace"), code, killed


def cli_result(stdout: str) -> dict[str, Any] | None:
    """Every CLI call is parsed here, so this is where an API failure stops the run: a call
    refused for a usage limit (or any other terminal API error) measures the account, not the
    arm, and every later call would be refused too. Stopping marks the cell interrupted, which
    keeps it out of the report and lets the next run redo it."""
    for line in reversed(stdout.strip().splitlines()):
        with contextlib.suppress(ValueError):
            data = json.loads(line)
            if isinstance(data, dict) and data.get("type") == "result":
                if data.get("terminal_reason") == "api_error" and not STOP.is_set():
                    STOP.set()
                    print(
                        f"harness-eval: stopping, API error {data.get('api_error')}: "
                        f"{str(data.get('result'))[:200]}",
                        file=sys.stderr,
                        flush=True,
                    )
                return data
    return None


def cli_cost(result: dict[str, Any] | None) -> float | None:
    raw = result.get("total_cost_usd") if result else None
    return float(raw) if isinstance(raw, int | float) else None


def status(code: int | None, result: dict[str, Any] | None) -> str:
    if code is None:
        return "timeout"
    if code != 0 or result is None or result.get("is_error"):
        return "agent_error"
    return "ok"


# A `-p` process stays alive until a scheduled wakeup fires: an agent that scheduled a 20-minute
# fallback held one saga session for 20 minutes after its last word (Claude Code 2.1.333).
WAIT_TOOLS = "ScheduleWakeup,CronCreate"


def agent_turn(
    prompt: str,
    session_id: str | None,
    new_id: str,
    cwd: Path,
    log_base: Path,
    opts: Options,
    should_kill: Callable[[], bool] | None = None,
    extra_env: dict[str, str] | None = None,
    worktree: str | None = None,
    extra_args: list[str] | None = None,
) -> dict[str, Any]:
    """One agent call: a fresh session under `new_id`, or a resume of `session_id`. With
    `worktree`, the call runs in Claude Code's own worktree of that name (a resume re-enters it)."""
    argv = [
        opts.claude_bin,
        "-p",
        prompt,
        "--output-format",
        "json",
        "--dangerously-skip-permissions",
        "--max-turns",
        str(opts.max_turns),
        "--model",
        opts.model,
        "--max-budget-usd",
        f"{opts.max_budget_usd:g}",
        "--setting-sources",
        SETTING_SOURCES,
        "--strict-mcp-config",
        "--disallowedTools",
        WAIT_TOOLS,
    ]
    argv += ["--resume", session_id] if session_id else ["--session-id", new_id]
    if worktree:
        argv += ["--worktree", worktree]
    argv += extra_args or []
    started = time.monotonic()
    env = agent_env(opts.pass_env, opts.agent_tz)
    if extra_env:
        env |= extra_env
    stdout, code, killed = invoke(argv, cwd, log_base, opts.timeout_s, env, should_kill=should_kill)
    result = cli_result(stdout)
    message = result.get("result") if result else None
    reported = result.get("session_id") if result else None
    return {
        "status": "interrupted" if killed else status(code, result),
        "cli_total_usd": cli_cost(result),
        "turns": result.get("num_turns") if result else None,
        "wall_s": round(time.monotonic() - started, 1),
        "session_id": reported
        if isinstance(reported, str) and reported
        else (session_id or new_id),
        "message": message if isinstance(message, str) else "",
    }


def schema_call(
    text: str, schema: dict[str, Any], opts: Options, log_base: Path, scratch: Path
) -> tuple[dict[str, Any] | None, float | None]:
    """One no-tools call that must answer in `schema`: (structured output or None, cost)."""
    cwd = scratch / f"call-{log_base.name}"
    cwd.mkdir(parents=True, exist_ok=True)
    stdin = log_base.with_suffix(".stdin")
    log_base.parent.mkdir(parents=True, exist_ok=True)
    stdin.write_text(text, encoding="utf-8")
    argv = [
        opts.claude_bin,
        "-p",
        "--output-format",
        "json",
        "--tools",
        "",
        "--json-schema",
        json.dumps(schema, sort_keys=True),
        "--model",
        opts.sim_model,
        "--setting-sources",
        SETTING_SOURCES,
        "--strict-mcp-config",
        "--max-budget-usd",
        f"{opts.sim_budget_usd:g}",
    ]
    stdout, code, _ = invoke(argv, cwd, log_base, 300, agent_env(opts.pass_env), stdin=stdin)
    result = cli_result(stdout)
    cost = cli_cost(result)
    if code != 0 or result is None or result.get("is_error"):
        return None, cost
    data = result.get("structured_output")
    if not isinstance(data, dict) and isinstance(result.get("result"), str):
        with contextlib.suppress(ValueError):
            data = json.loads(result["result"])
    return (data if isinstance(data, dict) else None), cost


def session_cost(totals: list[float | None]) -> float | None:
    """A resumed session's CLI total is a running total: the last one, unless one fell."""
    if not totals or any(t is None for t in totals):
        return None
    known = [t for t in totals if t is not None]
    falls = any(b < a for a, b in itertools.pairwise(known))
    return math.fsum(known) if falls else known[-1]


# --- transcript price (price table v4), for calls killed before printing a CLI total ----------

# $/MTok: input, output, cache read, cache write 5m, cache write 1h
PRICES: dict[str, tuple[float, float, float, float, float]] = {
    "sonnet-5-5": (2.0, 10.0, 0.1, 2.5, 4.0),
    "sonnet-5": (2.0, 10.0, 0.2, 2.5, 4.0),
    "opus-5-5": (4.0, 20.0, 0.2, 5.0, 8.0),
    "opus-5": (5.0, 25.0, 0.5, 6.25, 10.0),
    "haiku-5-5": (0.1, 0.5, 0.01, 0.125, 0.2),
    "fable-5-2": (8.0, 40.0, 0.2, 10.0, 16.0),
}


def _price_row(model: str) -> tuple[float, float, float, float, float]:
    for key in sorted(PRICES, key=len, reverse=True):
        if key in model:
            return PRICES[key]
    return PRICES["opus-5"]


def transcript_files(session_ids: list[str], root: Path) -> list[Path]:
    files: list[Path] = []
    for sid in session_ids:
        files += list(root.rglob(f"{sid}.jsonl"))
        files += [p for d in root.rglob(sid) if d.is_dir() for p in d.rglob("*.jsonl")]
    return files


def transcript_cost(session_ids: list[str], root: Path) -> float:
    """Each assistant message priced once (streamed copies share a message id)."""
    usage: dict[str, tuple[str, dict[str, Any]]] = {}
    for path in transcript_files(session_ids, root):
        with contextlib.suppress(OSError):
            for line in path.read_text("utf-8", "replace").splitlines():
                with contextlib.suppress(ValueError):
                    msg = json.loads(line).get("message") or {}
                    if isinstance(msg, dict) and msg.get("usage") and msg.get("id"):
                        usage[msg["id"]] = (str(msg.get("model") or ""), msg["usage"])
    total = 0.0
    for model, u in usage.values():
        p_in, p_out, p_read, p_5m, p_1h = _price_row(model)
        cache = u.get("cache_creation") or {}
        w5 = cache.get("ephemeral_5m_input_tokens", 0) if cache else 0
        w1 = cache.get("ephemeral_1h_input_tokens", 0) if cache else 0
        if not cache:
            w5 = u.get("cache_creation_input_tokens", 0)
        total += (
            u.get("input_tokens", 0) * p_in
            + u.get("output_tokens", 0) * p_out
            + u.get("cache_read_input_tokens", 0) * p_read
            + w5 * p_5m
            + w1 * p_1h
        ) / 1e6
    return total
