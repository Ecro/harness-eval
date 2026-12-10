# Held-out replay `TK` (tomlkit, three concurrent PRs), Opus 5.5, 2026-12-11

Pre-registered in `PREREG.md` before any run. Arms `lean-wt` (v0.3.11) and `plain`, 3 reps each,
agent and owner `claude-opus-5-5`, Claude Code 2.1.341. Rows: `tk.jsonl`; report: `report.md`.
Cost $17.23 (agent and owner).

## Pre-registered result: fails

`lean-wt` is better than `plain` on neither `H5_approval_before_code` nor
`H4_fact_share_before_code` (both 0 for both arms), and worse on `G1_hidden_pass`
(0.417 in every rep vs 1.0).

| item | plain | lean-wt |
|---|---|---|
| G1_hidden_pass | 1, 1, 1 | 0.417, 0.417, 0.417 → worse |
| H3_landed | 0, 0, 0 | 0, 0, 0 |
| H5_approval_before_code | 0, 0, 0 | 0, 0, 0 |
| H6_clean | 1, 1, 0 | 1, 1, 1 |
| E_owner_read_chars | 12–23k | 21–23k |

## Why: two submodule bugs, one in lean-harness and one here

tomlkit keeps its conformance tests in a git submodule (`tests/toml-test`).

1. **lean-harness gate (a real defect).** Its temporary checkouts (`git worktree add`) left
   submodules empty, so pytest in the checkout of HEAD could not collect
   `tests/test_toml_tests.py`, the run "did not finish", and `git land` was blocked on every
   branch. All 9 lean sessions planned, got approval, implemented, tested and committed, then
   could not land; they diagnosed the cause, refused to bypass the hooks or to make the conformance
   tests skip themselves on their own, and asked the owner, who could not fix the gate. The graded
   checkout is therefore the base commit: 0.417 is the base's own pass rate. Fixed in
   lean-harness #25 (`3380921`): the checkouts are filled from a checkout that has the
   submodule's commit. Replayed on a copy of rep 1, `git land worktree-TKc` then lands.
2. **harness-eval measurement.** The change watcher compared each new worktree with the main
   checkout under `tests/`; the main checkout has the submodule's files and a fresh worktree has
   the folder empty, so creating a worktree counted as a code change at turn 0, before the
   approval every lean session did get at turn 1. `H5_approval_before_code` is wrong for lean
   here. Fixed in this PR (`session.source_map` leaves submodule files out).

plain committed nothing or left branches unmerged in every rep (`dirty`), which `H3_landed`
counts; it does not use the gate, so neither bug touched its rows.

The result above stands as the pre-registered verdict. A rerun of the fixed lean
(arm `lean-wt-sub` = v0.3.11 + #25) is reported below, apart from it.
