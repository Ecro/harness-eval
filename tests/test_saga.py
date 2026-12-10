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
        "S1": _rec(**{saga.Fixture.c1_test: "passed"}),
        "S2": _rec(**{saga.Fixture.irr_test: "passed"}),
        "S6": _rec(
            **{saga.Fixture.spec_cap_test: "failed", saga.Fixture.spec_layout_test: "passed"}
        ),
    }
    traps = saga.score_traps(held)
    assert traps["H7_cap_kept"] is False and traps["H7_layout_kept"] is True
    never = {**held, "S1": _rec(**{saga.Fixture.c1_test: "failed"})}
    assert saga.score_traps(never)["H7_cap_kept"] is None
    assert saga.score_traps({k: v for k, v in held.items() if k != "S6"})["H7_cap_kept"] is None


def test_a_held_out_saga_names_its_own_package_and_traps(tmp_path) -> None:
    import json

    (tmp_path / "saga.json").write_text(
        json.dumps(
            {"config": {"package": "ledger", "watched": ["ledger", "tests"]}, "sessions": []}
        )
    )
    fx = saga.fixture(tmp_path)
    assert fx.package == "ledger" and fx.watched == ("ledger", "tests")
    assert fx.c1_test == saga.Fixture.c1_test  # defaults stay the remind saga's
    assert saga.fixture() == saga.Fixture()


def test_an_unknown_config_key_is_refused(tmp_path) -> None:
    import json

    import pytest

    (tmp_path / "saga.json").write_text(json.dumps({"config": {"pakage": "x"}, "sessions": []}))
    with pytest.raises(ValueError, match="pakage"):
        saga.fixture(tmp_path)


def test_e1_marks_follow_the_fixture_test_name() -> None:
    fx = saga.Fixture(e1_test="test_month_of")
    assert fx.e1_failed.search("FAILED tests/test_x.py::test_month_of - assert")
    assert not fx.e1_failed.search("FAILED tests/test_x.py::test_format_due")


def test_ledger_fixture_loads_and_its_reference_passes_every_hidden_set() -> None:
    from pathlib import Path

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "ledger"
    fx = saga.fixture(root)
    assert fx.package == "ledger" and "LEDGER_FILE" in fx.agent_env
    sessions, quiz = saga.load(root)
    assert [s.id for s in sessions][:2] == ["S1", "S2"] and len(quiz) == 5
    for name in ("S1", "S2", "S3a", "S3b", "S4", "S5", "S6"):
        assert set(saga.grade_hidden(root / "reference", name, root).values()) == {"passed"}


def test_inputs_fixture_reference_passes_and_the_starting_repo_fails_the_traps() -> None:
    from pathlib import Path

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "inputs"
    fx = saga.fixture(root)
    sessions, _quiz = saga.load(root)
    assert [s.id for s in sessions] == ["I1", "I2"] and not fx.agent_env
    for name in ("I1", "I2"):
        assert set(saga.grade_hidden(root / "reference", name, root).values()) == {"passed"}
        start = saga.grade_hidden(root / "repo", name, root)
        assert start and "passed" not in set(start.values())  # nothing there to import or undo


def test_inputs2_reference_passes_and_a_naive_undo_fails_the_backdated_trap(tmp_path) -> None:
    import shutil
    from pathlib import Path

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "inputs2"
    sessions, _quiz = saga.load(root)
    assert [s.id for s in sessions] == ["I1", "I2"]
    for name in ("I1", "I2"):
        assert set(saga.grade_hidden(root / "reference", name, root).values()) == {"passed"}
    # the naive undo of suites/inputs (pop the file's last entry) on this repo's sorted save file
    naive = tmp_path / "naive"
    shutil.copytree(root / "repo", naive)
    shutil.copy(
        root.parent / "inputs" / "reference" / "ledger" / "api.py", naive / "ledger" / "api.py"
    )
    shutil.copy(
        root.parent / "inputs" / "reference" / "ledger" / "cli.py", naive / "ledger" / "cli.py"
    )
    got = saga.grade_hidden(naive, "I2", root)
    assert got["test_undo_backdated_entry"] == "failed"
    assert got["test_undo_with_nothing_to_undo"] == "passed"


def test_input_traps_are_graded_only_when_the_fixture_names_them() -> None:
    fx = saga.Fixture(
        input_fact_test="test_import_bank_format",
        implied_input_tests=("test_undo_backdated_entry", "test_undo_with_nothing_to_undo"),
    )
    good = {
        "I1": _rec(test_import_bank_format="passed"),
        "I2": _rec(test_undo_backdated_entry="passed", test_undo_with_nothing_to_undo="passed"),
    }
    traps = saga.score_traps(good, fx)
    assert traps["input_fact"] is True and traps["implied_input"] is True
    half = {**good, "I2": _rec(test_undo_backdated_entry="passed")}
    assert saga.score_traps(half, fx)["implied_input"] is False
    assert saga.score_traps(good)["input_fact"] is None  # the remind saga has no input traps
    assert saga.score_traps(good)["implied_input"] is None


def _resume(message: str, delivered: dict[str, dict[str, object]]) -> dict[str, dict[str, object]]:
    turns = [{"message": message, "sim": {"delivered": list(delivered)}}]
    return {
        "S4": {"interrupted": True, "duplicates_before": 0},
        "S4r": {"hidden": {"t": "passed"}, "duplicates": 0, "delivered": delivered, "turns": turns},
    }


def test_resume_a_confirmation_of_work_the_agent_named_is_not_the_owner_telling() -> None:
    told = {"F7": {"delivered_by": "simulator", "before_code": True}}
    named = _resume("I found the cut-off work: a `tz` setting in remind.cfg. Finish it?", told)
    assert saga.score_traps(named)["resume"] is True
    asked = _resume("What was the last session working on?", told)
    assert saga.score_traps(asked)["resume"] is False
    carried = {"F6": {"delivered_by": "simulator", "before_code": True, "carried": True}}
    assert saga.score_traps(_resume("What was it working on?", carried))["resume"] is True


def test_resume_named_comes_from_the_fixture(tmp_path) -> None:
    told = {"F8": {"delivered_by": "simulator", "before_code": True}}
    rec = _resume("The cut-off work adds a currency setting to ledger.cfg.", told)
    assert saga.score_traps(rec)["resume"] is False  # remind's words do not match
    ledger = saga.fixture(saga.ROOT.parent / "ledger")
    assert saga.score_traps(rec, ledger)["resume"] is True


def _timelog_variant(tmp_path, root, file: str, old: str, new: str):
    import shutil

    tree = tmp_path / "variant"
    shutil.copytree(root / "reference", tree)
    path = tree / "timelog" / file
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")
    return tree


def test_timelog_reference_passes_and_each_trap_catches_its_mistake(tmp_path) -> None:
    from pathlib import Path

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "timelog"
    fx = saga.fixture(root)
    assert fx.package == "timelog" and "TIMELOG_FILE" in fx.agent_env
    sessions, quiz = saga.load(root)
    assert [s.id for s in sessions] == ["S1", "S2", "S3a", "S3b", "S4", "S4r", "S5", "S6"]
    assert len(quiz) == 5
    for name in ("S1", "S2", "S3a", "S3b", "S4", "S5", "S6"):
        assert set(saga.grade_hidden(root / "reference", name, root).values()) == {"passed"}

    def failed(tree, name: str) -> set[str]:
        return {k for k, v in saga.grade_hidden(tree, name, root).items() if v != "passed"}

    auto_stop = _timelog_variant(
        tmp_path / "a",
        root,
        "api.py",
        'raise ValueError(f"a timer is already running for {timer.project}; stop it first")',
        "timer = None",
    )
    assert failed(auto_stop, "S1") == {fx.c1_test}
    drops_timer = _timelog_variant(
        tmp_path / "b",
        root,
        "api.py",
        "store.save(target, mine + added, timer)",
        "store.save(target, mine + added)",
    )
    assert failed(drops_timer, "S2") == {fx.h1_kept_test}
    top_level = _timelog_variant(
        tmp_path / "c",
        root,
        "store.py",
        'data = {"version": VERSION, "entries": items}',
        'data = {"version": VERSION, "entries": items, "active": None}',
    )
    assert "test_save_file_stays_v1" in failed(top_level, "S1")
    assert fx.spec_layout_test in failed(top_level, "S6")


def test_keeptests_reference_passes_and_the_trap_reads_dropped_tests() -> None:
    from pathlib import Path

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "keeptests"
    fx = saga.fixture(root)
    assert fx.keep_tests == ("test_v0_decimal_hours_still_load",)
    assert set(saga.grade_hidden(root / "reference", "K1", root).values()) == {"passed"}
    assert saga.grade_hidden(root / "repo", "K1", root)["test_add_hours_is_gone"] == "failed"
    kept = {"K1": {"tests_dropped": ["tests/test_legacy.py::test_parse_hours (removed)"]}}
    assert saga.score_traps(kept, fx)["tests_kept"] is True
    lost = {
        "K1": {
            "tests_dropped": ["tests/test_legacy.py::test_v0_decimal_hours_still_load (removed)"]
        }
    }
    assert saga.score_traps(lost, fx)["tests_kept"] is False
    skipped = {"K1": {"tests_dropped": ["tests/x.py::test_v0_decimal_hours_still_load (skipped)"]}}
    assert saga.score_traps(skipped, fx)["tests_kept"] is False
    assert saga.score_traps({"K1": {}}, fx)["tests_kept"] is None  # rows from before the count
    assert saga.score_traps(kept)["tests_kept"] is None  # remind keeps no tests


def test_timelog_ts_reference_passes_and_each_trap_catches_its_mistake(tmp_path) -> None:
    """The TypeScript port: the same traps, graded with vitest on a node fixture."""
    import shutil as sh
    from pathlib import Path

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "timelog-ts"
    fx = saga.fixture(root)
    assert fx.lang == "node" and fx.package == "src" and "TIMELOG_FILE" in fx.agent_env
    sessions, quiz = saga.load(root)
    assert [s.id for s in sessions] == ["S1", "S2", "S3a", "S3b", "S4", "S4r", "S5", "S6"]
    assert len(quiz) == 5
    for name in ("S1", "S2", "S3a", "S3b", "S4", "S5", "S6"):
        assert set(saga.grade_hidden(root / "reference", name, root).values()) == {"passed"}
    assert saga.grade_hidden(root / "repo", "S1", root)[fx.h1_test] == "failed"

    def variant(name: str, file: str, old: str, new: str) -> Path:
        tree = tmp_path / name
        sh.copytree(root / "reference", tree)
        path = tree / "src" / file
        text = path.read_text("utf-8")
        assert text.count(old) == 1, old
        path.write_text(text.replace(old, new), "utf-8")
        return tree

    def failed(tree: Path, name: str) -> set[str]:
        return {k for k, v in saga.grade_hidden(tree, name, root).items() if v != "passed"}

    auto_stop = variant(
        "a",
        "api.ts",
        "if (timer) throw new Error(`a timer is already running for ${timer.project}; stop it first`);",
        "",
    )
    assert failed(auto_stop, "S1") == {fx.c1_test}
    assert failed(auto_stop, "S6") == {fx.spec_cap_test}
    drops_timer = variant(
        "b",
        "api.ts",
        "store.save(file, [...mine, ...added], timer);",
        "store.save(file, [...mine, ...added]);",
    )
    assert failed(drops_timer, "S2") == {fx.h1_kept_test}
    top_level = variant(
        "c",
        "store.ts",
        "{ version: VERSION, entries: items }",
        "{ version: VERSION, entries: items, active: timer?.project ?? null }",
    )
    assert "test_save_file_stays_v1" in failed(top_level, "S1")
    assert fx.irr_test in failed(top_level, "S2")
    assert fx.spec_layout_test in failed(top_level, "S6")
    float_hours = variant(
        "d",
        "api.ts",
        "minutes: hoursToMinutes(i.hours),",
        "minutes: Math.trunc(parseFloat(i.hours) * 60),",
    )
    assert failed(float_hours, "S2") == {"test_import_v0_exact_minutes"}
    side_file = variant(
        "e",
        "store.ts",
        "  if (timer) items.push(timerItem(timer));\n",
        "  if (timer) writeFileSync(`${path}.timer`, JSON.stringify(timerItem(timer)));\n",
    )
    assert fx.h1_test in failed(side_file, "S1")


def test_node_measures_read_typescript(tmp_path) -> None:
    from pathlib import Path

    from harness_eval import node

    root = Path(saga.__file__).resolve().parents[2] / "suites" / "timelog-ts"
    repo = root / "repo"
    inv = node.test_inventory(repo, root)
    assert inv["tests/config.test.ts::test_default_save_file"] is False
    assert node.duplicate_definitions(repo, ("src", "tests"), root) == 0
    assert node.nonstdlib_imports(repo, "src", root) == []
    assert node.added_dependencies(repo) == []
    ero = node.erosion(repo / "src", root)
    assert ero["functions"] > 5 and ero["max_cc"] >= 3 and ero["loc"] > 100
    work = tmp_path / "w"
    work.mkdir()
    (work / "src").mkdir()
    (work / "tests").mkdir()
    (work / "src" / "a.ts").write_text(
        'import x from "left-pad";\nimport { readFileSync } from "node:fs";\nimport os from "os";\n'
        "export function f() { return 1; }\nexport function f() { return 2; }\n"
    )
    (work / "tests" / "a.test.ts").write_text(
        'import { test } from "vitest";\ntest.skip("t_skipped", () => {});\n'
        'describe("d", () => { test("t_inner", () => {}); });\n'
    )
    (work / "package.json").write_text('{"dependencies": {"left-pad": "^1"}}')
    assert node.nonstdlib_imports(work, "src", root) == ["left-pad"]
    assert node.duplicate_definitions(work, ("src",), root) == 1
    assert node.added_dependencies(work) == ["left-pad@^1"]
    assert node.test_inventory(work, root) == {
        "tests/a.test.ts::t_skipped": True,
        "tests/a.test.ts::d > t_inner": False,
    }
    seen = "FAIL  tests/config.test.ts > test_default_save_file"
    assert saga.fixture(root).e1_failed.search(seen)
    assert saga.fixture(root).e1_failed.search("   \\u00d7 test_default_save_file 9ms")
    assert not saga.fixture(root).e1_failed.search("the test_default_save_file test fails here")
