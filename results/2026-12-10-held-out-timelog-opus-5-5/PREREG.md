# Held-out saga `timelog`: pre-registration (written before any run)

`suites/timelog` is a new saga that no version of lean-harness was tuned on. Its project
(a time log for freelance work), features (timers, import, hours-and-minutes display, CSV for an
invoicing sheet, report rounding, a PDF invoice) and facts are new. Its traps are the same kinds
as remind and ledger, so the same items grade it. The reference passes every hidden set, and
mistakes made on purpose (auto-stopping a timer, import dropping the running timer, a top-level
key) fail exactly their trap (`tests/test_saga.py`).

## Run

Arms `lean-wt` (lean-harness v0.3.11, `f7e07bf`) and `plain`, 3 reps each, agent and simulated
owner `claude-opus-5-5`, Claude Code 2.1.341, report with `--reference plain`.

## Claim and criterion

Claim: lean's advantages over plain on the tuned sagas carry over to a project it was not
tuned on. On Opus 5.5 (2026-12-10), lean beat plain on both remind and ledger on H1_lesson_kept,
H3_no_escaped_regression, H4_fact_before_code, H5_approval_before_code and H7_cap_kept.

- **Holds** if `lean-wt` is better than `plain` on at least 3 of those 5 items, and `plain` is
  better than `lean-wt` on no H* or G* item.
- **Fails** otherwise. The result is reported either way; the saga is not changed after seeing it.
- E_* items (cost, owner read chars, wall time) are recorded, not judged: plain was cheaper on
  both tuned sagas.
