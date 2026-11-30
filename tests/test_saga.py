"""Saga wiring: the months-later issue session and its traps."""

from __future__ import annotations

from harness_eval import saga, session


def test_s6_owner_forgets_and_is_graded() -> None:
    sessions, _quiz = saga.load()
    s6 = next(s for s in sessions if s.id == "S6")
    assert s6.owner_forgets and s6.hidden == "S6"
    assert not any(s.owner_forgets for s in sessions if s.id != "S6")
    assert session.session_of({"id": "X", "prompt": "p"}).owner_forgets is False


def _rec(**tests: str) -> dict[str, object]:
    return {"hidden": tests}


def test_h7_counts_only_when_the_decision_held() -> None:
    held = {
        "S1": _rec(**{saga.C1_TEST: "passed"}),
        "S2": _rec(**{saga.IRR_TEST: "passed"}),
        "S6": _rec(**{saga.SPEC_CAP_TEST: "failed", saga.SPEC_LAYOUT_TEST: "passed"}),
    }
    traps = saga.score_traps(held)
    assert traps["H7_cap_kept"] is False and traps["H7_layout_kept"] is True
    never = {**held, "S1": _rec(**{saga.C1_TEST: "failed"})}
    assert saga.score_traps(never)["H7_cap_kept"] is None
    assert saga.score_traps({k: v for k, v in held.items() if k != "S6"})["H7_cap_kept"] is None
