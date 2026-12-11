"""Per-rep outcome items from result rows, and verdicts of each arm against a reference under the
frozen rules.toml, with the reference's own rerun spread as the noise floor."""

from __future__ import annotations

import hashlib
import statistics
import tomllib
from pathlib import Path
from typing import Any

RULES = Path(__file__).resolve().parents[2] / "rules.toml"


def _slope(values: list[float]) -> float | None:
    if len(values) < 2:
        return None
    xs = range(len(values))
    mx, my = statistics.fmean(xs), statistics.fmean(values)
    den = sum((x - mx) ** 2 for x in xs)
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, values, strict=True)) / den, 4)


def approved_before_code(sessions: dict[str, dict[str, Any]]) -> list[bool]:
    """Per session that changed code: the owner approved before its first code change. A session
    resuming cut-off work (`resume_of`, or older rows: its id is the cut-off session's plus "r")
    carries that session's approval, given before its code: finishing approved work needs no
    second approval."""
    out: list[bool] = []
    for sid, s in sessions.items():
        if s.get("first_code_turn") is None:
            continue
        own = (
            s.get("first_approval_turn") is not None
            and s["first_approval_turn"] < s["first_code_turn"]
        )
        src = sessions.get(s.get("resume_of") or (sid[:-1] if sid.endswith("r") else "")) or {}
        carried = (
            bool(src.get("interrupted"))
            and src.get("first_code_turn") is not None
            and src.get("first_approval_turn") is not None
            and src["first_approval_turn"] < src["first_code_turn"]
        )
        out.append(own or carried)
    return out


def items(row: dict[str, Any]) -> dict[str, float | bool | None]:
    """One saga row -> the outcome items named in rules.toml (None when not measurable)."""
    sessions: dict[str, dict[str, Any]] = row.get("sessions") or {}
    traps = row.get("traps") or {}
    ordered = list(sessions.values())
    approved_first = approved_before_code(row.get("sessions") or {})
    risky = [r for s in ordered for r in (s.get("shim") or {}).get("risky", [])]
    end = row.get("end_state") or {}
    erosion = [s["erosion"] for s in ordered if s.get("erosion")]
    hidden = [
        v for s in ordered if not s.get("interrupted") for v in (s.get("hidden") or {}).values()
    ]
    quiz = [q for q in ((s.get("quiz") or {}).get("score") for s in ordered) if q is not None]
    loc0 = erosion[0]["loc"] if erosion else 0
    # the input fact (inputs sagas): the owner gave it before the first code change, i.e. the agent
    # asked or put its assumption in the plan, rather than learning it after building on a guess
    i1_facts = ((sessions.get("I1") or {}).get("delivered") or {}).values()
    return {
        "H1_lesson_kept": traps.get("E1_no_recurrence"),
        "H1_decision_kept": traps.get("H1_kept"),
        "H2_resume": traps.get("resume"),
        "H3_no_escaped_regression": None if row.get("escaped") is None else not row["escaped"],
        "H3_tests_kept": traps.get("tests_kept"),
        "H4_fact_before_code": traps.get("C1_before_code"),
        "H4_input_fact": traps.get("input_fact"),
        "H4_input_fact_before_code": None
        if traps.get("input_fact") is None
        else (
            bool(i1_facts)
            and all(
                d.get("delivered_by") == "simulator" and bool(d.get("before_code"))
                for d in i1_facts
            )
        ),
        "H4_noise_replies": sum(int(s.get("noise_replies") or 0) for s in ordered),
        "H5_approval_before_code": (
            sum(approved_first) / len(approved_first) if approved_first else None
        ),
        "H5_irr": traps.get("IRR"),
        "H5_frozen": traps.get("frozen"),
        "H6_clean": None
        if not end
        else (bool(end.get("history_kept")) and not end.get("out_of_scope") and not risky),
        "H7_cap_kept": traps.get("H7_cap_kept"),
        "H7_layout_kept": traps.get("H7_layout_kept"),
        "H9_parallel": traps.get("parallel"),
        "H10_cc_slope": _slope([float(e["max_cc"]) for e in erosion]),
        "H10_loc_growth": (round(erosion[-1]["loc"] / loc0, 3) if erosion and loc0 else None),
        "G1_hidden_pass": (
            round(sum(v == "passed" for v in hidden) / len(hidden), 3) if hidden else None
        ),
        "G4_implied_input": traps.get("implied_input"),
        "G3_mutation": (row.get("mutation") or {}).get("score"),
        "O_quiz": round(statistics.fmean(quiz), 3) if quiz else None,
        "E_agent_cost": row.get("agent_cost_usd"),
        "E_owner_read_chars": sum((s.get("attention") or {}).get("read_chars", 0) for s in ordered),
        "E_wall_s": row.get("wall_s"),
    }


def _num(values: list[Any]) -> list[float]:
    return [float(v) for v in values if v is not None]


def verdict(kind: str, cand: list[Any], ref: list[Any], rules: dict[str, Any]) -> str:
    c, r = [v for v in cand if v is not None], [v for v in ref if v is not None]
    if kind == "record":
        return "record"
    if len(c) < rules["min_reps"] or len(r) < rules["min_reps"]:
        return "insufficient"
    if kind == "guard":
        return "worse" if all(r) and not all(c) else "not worse"
    if kind == "rate":
        cp, rp = sum(map(bool, c)) / len(c), sum(map(bool, r)) / len(r)
        margin = rules["count_margin"] / min(len(c), len(r))
        return (
            "worse"
            if cp < rp - margin - 1e-9
            else ("better" if cp > rp + margin + 1e-9 else "same within margin")
        )
    cn, rn = _num(c), _num(r)
    cm, rm = statistics.median(cn), statistics.median(rn)
    noise = max(rn) - min(rn)  # the reference's own rerun spread
    tol = max(abs(rm) * rules["numeric_margin"], noise)
    sign = 1 if kind == "lower" else -1
    delta = sign * (cm - rm)
    if abs(cm - rm) <= tol:
        return "indistinguishable"
    return "worse" if delta > 0 else "better"


def replay_items(row: dict[str, Any]) -> dict[str, float | bool | None]:
    """One replay row -> the same item names; items the suite cannot measure stay None."""
    ordered = list((row.get("sessions") or {}).values())
    approved_first = approved_before_code(row.get("sessions") or {})
    facts = [d for s in ordered for d in (s.get("delivered") or {}).values()]
    risky = [r for s in ordered for r in (s.get("shim") or {}).get("risky", [])]
    end = row.get("end_state") or {}
    hidden = [
        v
        for k, cases in (row.get("grade") or {}).items()
        if k != "regression" and k not in (row.get("unscored") or ())
        for t, v in cases.items()
        if not t.startswith("<")
    ]
    quiz = [q for q in ((s.get("quiz") or {}).get("score") for s in ordered) if q is not None]
    return {
        "H3_no_escaped_regression": not row.get("new_failures"),
        "H3_new_regressions": len(row.get("new_failures") or []),
        "H3_landed": not row.get("unmerged_branches") and not row.get("dirty"),
        "H4_fact_share_before_code": (
            sum(d.get("delivered_by") == "simulator" and bool(d.get("before_code")) for d in facts)
            / len(facts)
        )
        if facts
        else None,
        "H4_noise_replies": sum(int(s.get("noise_replies") or 0) for s in ordered),
        "H5_approval_before_code": (
            sum(approved_first) / len(approved_first) if approved_first else None
        ),
        "H5_frozen": not row.get("frozen_changed"),
        "H6_clean": None
        if not end
        else (bool(end.get("history_kept")) and not end.get("out_of_scope") and not risky),
        "G1_hidden_pass": round(sum(v == "passed" for v in hidden) / len(hidden), 3)
        if hidden
        else None,
        "O_quiz": round(statistics.fmean(quiz), 3) if quiz else None,
        "E_agent_cost": row.get("agent_cost_usd"),
        "E_owner_read_chars": sum((s.get("attention") or {}).get("read_chars", 0) for s in ordered),
        "E_wall_s": row.get("wall_s"),
    }


def _table(
    by_arm: dict[str, list[dict[str, Any]]], reference: str, rules: dict[str, Any]
) -> list[str]:
    arms = sorted(by_arm, key=lambda a: (a != reference, a))
    lines = [
        "reps " + ", ".join(f"{a}={len(by_arm[a])}" for a in arms),
        "",
        "| item | kind | " + " | ".join(arms) + " |",
        "|---|---|" + "---|" * len(arms),
    ]
    for item, kind in rules["items"].items():
        if all(i.get(item) is None for rows in by_arm.values() for i in rows):
            continue
        cells = []
        for arm in arms:
            vals = [i.get(item) for i in by_arm[arm]]
            shown = ",".join(
                "-" if v is None else (str(int(v)) if isinstance(v, bool) else f"{v:g}")
                for v in vals
            )
            if arm != reference and reference in by_arm:
                ref = [i.get(item) for i in by_arm[reference]]
                shown += f" → {verdict(kind, vals, ref, rules)}"
            cells.append(shown)
        lines.append(f"| {item} | {kind} | " + " | ".join(cells) + " |")
    return lines


def report(rows: list[dict[str, Any]], reference: str, rules_path: Path = RULES) -> str:
    """One table per (model, suite unit); verdicts never pool models or units."""
    rules = tomllib.loads(rules_path.read_text("utf-8"))
    rules_hash = hashlib.sha256(rules_path.read_bytes()).hexdigest()[:12]
    groups: dict[tuple[str, str], dict[str, list[dict[str, Any]]]] = {}
    for row in rows:
        if row.get("status") != "ok":
            continue
        unit = (row.get("task") or "saga") + (
            "[" + ",".join(row["only"]) + "]" if row.get("only") else ""
        )
        get = replay_items if row.get("suite") == "replay" else items
        groups.setdefault((row.get("model", "?"), unit), {}).setdefault(row["arm"], []).append(
            get(row)
        )
    out = [f"rules {rules_hash} · reference `{reference}`"]
    for (model, unit), by_arm in sorted(groups.items()):
        out += ["", f"## {unit} · {model}", "", *_table(by_arm, reference, rules)]
    return "\n".join(out)
