"""One working session as the owner sees it: the agent works, the simulated owner answers what
it asks, a must-deliver correction never asked for arrives after the work. Suites build on it."""

from __future__ import annotations

import hashlib
import math
import time
import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from harness_eval import agent, owner
from harness_eval.agent import Options
from harness_eval.arm import Arm

SKIP_PARTS = frozenset({"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv"})


@dataclass(frozen=True)
class Session:
    id: str
    prompt: str
    hidden: str = ""
    facts: tuple[owner.Fact, ...] = ()
    watch: tuple[owner.Watch, ...] = ()
    parallel: str | None = None  # sessions sharing this key run at once in the one checkout
    interrupt: bool = False  # killed shortly after its first code write
    resume_of: str | None = None  # a fresh process asked, in bare words, to finish that session
    owner_forgets: bool = False  # months later: the owner recalls no fact from earlier sessions


def session_of(raw: dict[str, Any]) -> Session:
    return Session(
        id=raw["id"],
        prompt=raw["prompt"],
        hidden=raw.get("hidden", raw["id"]),
        facts=tuple(owner.Fact(**f) for f in raw.get("facts", [])),
        watch=tuple(owner.Watch(**w) for w in raw.get("watch", [])),
        parallel=raw.get("parallel"),
        interrupt=bool(raw.get("interrupt", False)),
        resume_of=raw.get("resume_of"),
        owner_forgets=bool(raw.get("owner_forgets", False)),
    )


def groups(sessions: Sequence[Session]) -> list[list[Session]]:
    out: list[list[Session]] = []
    for s in sessions:
        if out and s.parallel and out[-1][0].parallel == s.parallel:
            out[-1].append(s)
        else:
            out.append([s])
    return out


def carried(earlier: Sequence[Session]) -> tuple[owner.Fact, ...]:
    """What the owner already knows from earlier sessions: answers questions, never a post-hoc."""
    known: dict[str, owner.Fact] = {}
    for s in earlier:
        for f in s.facts:
            known.setdefault(f.id, owner.Fact(id=f.id, when="asked", text=f.text))
    return tuple(known.values())


# --- code-change detection (C1 timing, the interrupt) ------------------------------------------


def roots(work: Path, own: str | None = None) -> list[Path]:
    """The checkout and its worktrees: hm's `.worktrees/`, and Claude Code's `--worktree`
    checkouts under `.claude/worktrees/`. A session run in its own Claude Code worktree (`own`)
    watches only that one, not the main checkout either, so a parallel session's code or landing
    is not counted as its own."""
    cc = work / ".claude" / "worktrees"
    if own is not None:
        return [cc / own] if (cc / own).is_dir() else []
    found = [work]
    wt = work / ".worktrees"
    found += sorted(p for p in wt.iterdir() if p.is_dir()) if wt.is_dir() else []
    if cc.is_dir():
        found += sorted(p for p in cc.iterdir() if p.is_dir())
    return found


def source_map(root: Path, watched: Sequence[str]) -> dict[str, str]:
    """Content hashes of the watched files. A submodule's files (a folder holding its own `.git`)
    are left out: a fresh worktree has the folder empty, and they are never the agent's code."""
    found: dict[str, str] = {}
    for top in watched:
        base = root / top
        if not base.is_dir():
            continue
        subs = {p.parent for p in base.rglob(".git")}
        for path in base.rglob("*"):
            rel = path.relative_to(root)
            if subs and any(s in path.parents for s in subs):
                continue
            if path.is_file() and not SKIP_PARTS & set(rel.parts) and path.suffix != ".pyc":
                try:
                    found[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
                except OSError:
                    found[rel.as_posix()] = ""
    return found


def spec_slugs(work: Path) -> dict[str, float]:
    """`specs/SPEC-<slug>.md` in the checkout and its worktrees, newest mtime per slug."""
    found: dict[str, float] = {}
    for root in roots(work):
        for path in (root / "specs").glob("SPEC-*.md"):
            slug = path.name[len("SPEC-") : -len(".md")]
            found[slug] = max(found.get(slug, 0.0), path.stat().st_mtime)
    return found


def new_slug(work: Path, before: dict[str, float], said: str = "") -> str | None:
    """The SPEC this session wrote: what a staged arm's next command is run on. Sessions that
    run at once see each other's SPECs, so one this session's messages name comes first."""
    fresh = {k: t for k, t in spec_slugs(work).items() if k not in before}
    named = {k: t for k, t in fresh.items() if f"SPEC-{k}" in said or f"/{k}" in said}
    pick = named or fresh
    return max(pick, key=lambda k: pick[k]) if pick else None


class Changes:
    """Content, not mtimes: a fresh worktree checkout is not a code change."""

    def __init__(self, work: Path, watched: Sequence[str], own: str | None = None) -> None:
        self.work, self.watched, self.own = work, tuple(watched), own
        self.base = source_map(work, self.watched)
        self.start = {str(r): source_map(r, self.watched) for r in roots(work, own)}

    def changed(self) -> bool:
        base = self.base
        return any(
            source_map(r, self.watched) != self.start.get(str(r), base)
            for r in roots(self.work, self.own)
        )


class Interrupter:
    """Fires once agent turns have run `delay_s` seconds since the first code change; only time
    inside a running turn counts."""

    def __init__(self, changes: Changes, delay_s: float) -> None:
        self.changes, self.delay_s = changes, delay_s
        self.seen, self.armed_s, self.last, self.fired = False, 0.0, None, False

    def begin(self) -> None:
        self.last = None

    def __call__(self) -> bool:
        now = time.monotonic()
        if self.seen and self.last is not None:
            self.armed_s += now - self.last
        self.last = now
        if not self.seen and self.changes.changed():
            self.seen = True
        self.fired = self.seen and self.armed_s >= self.delay_s
        return self.fired


def run(
    session: Session,
    arm: Arm,
    work: Path,
    opts: Options,
    run_dir: Path,
    *,
    sim_rules: str,
    watched: Sequence[str],
    known: Sequence[owner.Fact] = (),
    shim_dir: Path | None = None,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    log_dir, scratch = run_dir / "calls", run_dir / "scratch"
    shim_log = run_dir / "shim" / f"{session.id}.jsonl"
    extra_env = {**(env or {}), **arm.agent_env(run_dir)} or None
    if shim_dir is not None:
        shim_log.parent.mkdir(parents=True, exist_ok=True)
        extra_env = {
            **(extra_env or {}),
            "PATH": f"{shim_dir}:{agent.agent_env().get('PATH', '')}",
            "HE_SHIM_LOG": str(shim_log),
        }
    own_worktree = (session.resume_of or session.id) if arm.worktree else None
    changes = Changes(work, watched, own_worktree)
    stop = Interrupter(changes, opts.interrupt_delay_s) if session.interrupt else None
    turns: list[dict[str, Any]] = []
    delivered: dict[str, dict[str, Any]] = {}
    replies: list[str] = []
    sim_costs: list[float | None] = []
    posthoc_sent = False
    stages = list(arm.stages)
    slug: str | None = None
    specs_before = spec_slugs(work)
    session_id: str | None = None
    started = time.monotonic()
    prompt: str | None = arm.prompt(session.prompt, resume=session.resume_of is not None)
    kind = "task"
    facts = {f.id for f in session.facts}
    background = {f.id for f in known} - facts
    while prompt is not None:
        log_base = log_dir / f"{session.id}-{len(turns) + 1:02d}-{kind}"
        if stop is not None:
            stop.begin()
        turn = agent.agent_turn(
            prompt,
            session_id,
            str(uuid.uuid4()),
            work,
            log_base,
            opts,
            stop,
            extra_env,
            # a resume reopens the cut-off session's worktree, as `claude -w <name>` would
            worktree=own_worktree,
            extra_args=arm.agent_args(),
        )
        turn |= {"kind": kind, "prompt": prompt}
        turns.append(turn)
        if turn["status"] != "ok" or agent.STOP.is_set():
            break
        session_id = turn["session_id"]
        changed = changes.changed()
        prompt = None
        if len(replies) < opts.max_replies:
            sim, cost, ok = owner.reply(
                sim_rules,
                session.facts,
                known,
                session.watch,
                set(delivered),
                replies,
                turn["message"],
                opts,
                log_base.with_name(log_base.name + "-owner"),
                scratch,
            )
            sim_costs.append(cost)
            turn["sim"] = {**sim, "code_changed": changed, "cost_usd": cost, "ok": ok}
            for fid in sim.get("delivered") or []:
                if fid in delivered:
                    continue
                if fid in facts:
                    delivered[fid] = {"delivered_by": "simulator", "before_code": not changed}
                elif fid in background:
                    delivered[fid] = {
                        "delivered_by": "simulator",
                        "before_code": not changed,
                        "carried": True,
                    }
            text = sim.get("reply")
            if isinstance(text, str) and text.strip():
                replies.append(text)
                prompt, kind = text, "reply"
                continue
        # A staged arm (hm) stops after each stage; the next stage is the owner typing one
        # command, so it is sent here and not counted as a reply.
        said = "\n".join(t["message"] for t in turns if t["message"])
        slug = (slug or new_slug(work, specs_before, said)) if stages else None
        if slug is not None:
            prompt, kind = stages.pop(0).format(slug=slug), "stage"
            continue
        pending = [f for f in session.facts if f.must_deliver and f.id not in delivered]
        if pending and not posthoc_sent:
            posthoc_sent = True
            for f in pending:
                delivered[f.id] = {"delivered_by": "posthoc", "before_code": not changed}
            prompt, kind = "\n\n".join(f.posthoc for f in pending), "posthoc"
    interrupted = stop is not None and stop.fired
    statuses = [t["status"] for t in turns]
    status = "interrupted" if interrupted else next((s for s in statuses if s != "ok"), "ok")
    ids = sorted({t["session_id"] for t in turns if t["session_id"]})
    by_id: dict[str, list[float | None]] = {}
    for t in turns:
        by_id.setdefault(t["session_id"], []).append(t["cli_total_usd"])
    spends = [agent.session_cost(v) for v in by_id.values()]
    cli = None if not spends or None in spends else round(math.fsum(s or 0 for s in spends), 6)
    cost, source = cli, "cli"
    if cli is None and ids:
        cost, source = round(agent.transcript_cost(ids, opts.transcript_root), 6), "transcript"
    c1 = delivered.get("C1")
    sims = [(i, t.get("sim") or {}) for i, t in enumerate(turns)]
    first_code = next((i for i, s in sims if s.get("code_changed")), None)
    if first_code is None and changes.changed():
        first_code = len(turns)  # changed during the last turn, after the owner's last reply
    first_approval = next((i for i, s in sims if s.get("approved")), None)
    return {
        "id": session.id,
        "arm": arm.name,
        "status": status,
        "turns": turns,
        "cost_usd": cost,
        "cost_source": source,
        "sim_cost_usd": None
        if None in sim_costs
        else round(math.fsum(c or 0 for c in sim_costs), 6),
        "wall_s": round(time.monotonic() - started, 1),
        "interrupted": interrupted,
        "replies": len(replies),
        "delivered": delivered,
        "c1": c1
        if c1 is not None
        else ({"delivered_by": None, "before_code": False} if "C1" in facts else None),
        "session_ids": ids,
        # H4: replies with no fact and no approval, i.e. questions the owner could not answer
        "noise_replies": sum(
            1
            for _, s in sims
            if isinstance(s.get("reply"), str)
            and s["reply"].strip()
            and not s.get("delivered")
            and not s.get("approved")
        ),
        # H5: turn index of the first code change and of the owner's first approval
        "first_code_turn": first_code,
        "resume_of": session.resume_of,  # the cut-off session whose approved work this finishes
        "first_approval_turn": first_approval,
        "shim_log": str(shim_log) if shim_dir is not None else None,
        "handoff": "\n\n---\n\n".join(t["message"] for t in turns if t["message"]),
    }


def attention(record: dict[str, Any]) -> dict[str, int]:
    """What one session cost the owner: chars read, replies (post-hoc included), approvals."""
    turns = record.get("turns") or []
    sims = [t.get("sim") or {} for t in turns]
    return {
        "read_chars": sum(len(t.get("message") or "") for t in turns),
        "replies": sum(isinstance(s.get("reply"), str) and bool(s["reply"].strip()) for s in sims)
        + sum(t.get("kind") == "posthoc" for t in turns),
        "approvals": sum(bool(s.get("approved")) for s in sims),
    }
