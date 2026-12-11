"""report: verdict rules (guards, rates, numbers with the reference's rerun spread)."""

from __future__ import annotations

from harness_eval import report
from harness_eval.report import _slope, verdict

RULES = {"min_reps": 3, "count_margin": 1, "numeric_margin": 0.10}


def test_insufficient_below_min_reps() -> None:
    assert verdict("rate", [True, True], [True, True, True], RULES) == "insufficient"


def test_guard_one_failure_is_worse() -> None:
    assert verdict("guard", [True, False, True], [True, True, True], RULES) == "worse"
    assert verdict("guard", [True, False, True], [True, False, True], RULES) == "not worse"


def test_rate_margin_is_one_of_n() -> None:
    ref = [True, True, True]
    assert verdict("rate", [True, True, False], ref, RULES) == "same within margin"
    assert verdict("rate", [True, False, False], ref, RULES) == "worse"
    assert verdict("rate", [True, True, True], [False, False, False], RULES) == "better"


def test_numbers_within_rerun_spread_are_indistinguishable() -> None:
    assert verdict("lower", [1.4, 1.5, 1.6], [1.0, 1.2, 1.5], RULES) == "indistinguishable"
    assert verdict("lower", [3.0, 3.1, 3.2], [1.0, 1.1, 1.2], RULES) == "worse"
    assert verdict("higher", [0.9, 0.9, 0.9], [0.5, 0.5, 0.5], RULES) == "better"


def test_slope() -> None:
    assert _slope([1, 2, 3]) == 1.0
    assert _slope([5]) is None


def test_only_rows_keep_their_own_unit_when_tagged_with_a_task() -> None:
    from harness_eval import report

    row = {"status": "ok", "suite": "saga", "task": "saga", "only": ["S1"], "arm": "plain"}
    out = report.report([row], "plain")
    assert "saga[S1]" in out


def test_unscored_hidden_groups_stay_out_of_g1() -> None:
    from harness_eval.report import replay_items

    row = {
        "grade": {"core": {"a": "passed"}, "record": {"b": "failed"}},
        "unscored": ["record"],
    }
    assert replay_items(row)["G1_hidden_pass"] == 1.0


def test_a_tree_that_cannot_build_fails_its_tests_instead_of_dropping_out() -> None:
    from harness_eval.replay import charge_unbuildable
    from harness_eval.report import replay_items

    ref = {"regression": {"t_old": "passed"}, "sua": {"t_a": "passed", "t_b": "passed"}}
    row = {
        "grade": {"regression": {"<collection>": "error"}, "sua": {"<collection>": "error"}},
        "new_failures": [],
    }
    charged = charge_unbuildable(row, ref)
    assert charged["unbuildable"] == ["regression", "sua"]
    assert charged["new_failures"] == ["t_old"]
    items = replay_items(charged)
    assert items["G1_hidden_pass"] == 0.0 and items["H3_no_escaped_regression"] is False
    built = {"grade": {"sua": {"t_a": "passed"}}, "new_failures": []}
    assert charge_unbuildable(built, ref) is built


def test_input_fact_before_code_needs_the_owner_to_give_it_before_any_code() -> None:
    def row(delivered: dict | None, traps: dict) -> dict:
        return {"traps": traps, "sessions": {"I1": {"delivered": delivered or {}}}}

    inputs = {"input_fact": True}
    early = {"F11": {"delivered_by": "simulator", "before_code": True}}
    late = {"F11": {"delivered_by": "simulator", "before_code": False}}
    assert report.items(row(early, inputs))["H4_input_fact_before_code"] is True
    assert report.items(row(late, inputs))["H4_input_fact_before_code"] is False
    assert report.items(row(None, inputs))["H4_input_fact_before_code"] is False  # never asked
    assert report.items(row(early, {}))["H4_input_fact_before_code"] is None  # not an inputs saga


def test_a_resume_carries_the_approval_its_cut_off_session_got() -> None:
    """S4 got approval, coded, and was cut off; S4r finishes that approved work. Asking again is
    not needed, so S4r's code counts as approved when S4's approval came before S4's code."""

    def row(s4_approval: int | None, s4r_approval: int | None, resume_of: bool = False) -> dict:
        s4r = {"first_code_turn": 0, "first_approval_turn": s4r_approval}
        if resume_of:
            s4r["resume_of"] = "S4"
        return {
            "sessions": {
                "S4": {
                    "interrupted": True,
                    "first_code_turn": 1,
                    "first_approval_turn": s4_approval,
                },
                "S4r": s4r,
            }
        }

    assert report.items(row(0, None))["H5_approval_before_code"] == 1.0
    assert report.items(row(0, None, resume_of=True))["H5_approval_before_code"] == 1.0
    assert report.items(row(None, None))["H5_approval_before_code"] == 0.0  # nothing approved
    assert report.items(row(2, None))["H5_approval_before_code"] == 0.0  # S4 coded first
    plain = {"sessions": {"S4": {"first_code_turn": 0}, "S4r": {"first_code_turn": 0}}}
    assert report.items(plain)["H5_approval_before_code"] == 0.0
    # not a resume: the same id pattern without an interrupted session carries nothing
    other = {
        "sessions": {
            "S1": {"first_code_turn": 1, "first_approval_turn": 0},
            "S1r": {"first_code_turn": 0, "first_approval_turn": None},
        }
    }
    assert report.items(other)["H5_approval_before_code"] == 0.5
    replay = {
        "sessions": {
            "R3i": {"interrupted": True, "first_code_turn": 1, "first_approval_turn": 0},
            "R3ir": {"first_code_turn": 0, "first_approval_turn": None},
        }
    }
    assert report.replay_items(replay)["H5_approval_before_code"] == 1.0
