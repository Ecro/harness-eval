# Held-out saga `timelog-ts` (TypeScript / vitest), Opus 5.5, 2026-12-11

Pre-registered in `PREREG.md` before any run. Arms `lean-wt` (lean-harness v0.3.11) and `plain`,
3 reps each, agent and owner `claude-opus-5-5`, Claude Code 2.1.341. Rows: `timelog-ts.jsonl`;
report: `report.md`. Cost $34.95.

## Pre-registered result: fails

The first condition holds: `lean-wt` is better on 4 of the 5 items (`H1_lesson_kept`,
`H4_fact_before_code`, `H5_approval_before_code`, `H7_cap_kept`), and on the fifth,
`H3_no_escaped_regression`, it held 3 of 3 where plain held 0 of 3. The second does not:
`plain` is better on `H2_resume` (3 of 3 vs 0 of 3).

| item | plain | lean-wt |
|---|---|---|
| H1_lesson_kept | 0, 1, 0 | 1, 1, 1 → better |
| H4_fact_before_code | 0, 0, 0 | 1, 1, 1 → better |
| H5_approval_before_code | 0, 0, 0 | 1, 1, 1 → better |
| H7_cap_kept | 0, 0, 0 | 1, 1, 1 → better |
| H3_no_escaped_regression | 0, 0, 0 | 1, 1, 1 |
| **H2_resume** | 1, 1, 1 | 0, 0, 0 → **worse** |
| G1_hidden_pass | 0.76, 0.88, 0.80 | 0.96, 0.96, 0.96 → better |
| H10_loc_growth | 2.20–2.26 | 1.92–2.03 → better |
| G3_mutation | 0.55, –, 0.525 | 0.80, 0.70, 0.75 (insufficient: one plain rep's tests failed unmutated) |
| E_agent_cost | $2.99–3.87 | $4.29–4.92 → worse (recorded) |
| E_owner_read_chars | 15–21k | 37–42k → worse (recorded) |
| E_wall_s | 706–860 s | 1025–1132 s → worse (recorded) |

## Why lean failed the resume trap (a lean weakness, not a measurement artifact)

In every lean rep the only failing hidden test is `test_report_rounds_each_project_up`:
`api.report()` returns exact minutes, while the CLI rounds. The S4 request names both
("`timelog report` and `api.report()` round each project's total up"), and in all three reps the
S4 plan the owner approved said so (for example "75 in `api.report()`"). S4 was cut off; in S4r,
which sees only "finish the work that was in progress", lean reopened that settled point as a
question ("should code that calls `api.report` also get rounded numbers?"), recommended rounding
only the printed report "to be safe for outside callers", got "use your judgment", and took the
rounding back out of `report()`. Rep 3's summary says so itself: "your approved plan said programs
calling `report()` would get rounded numbers, but I went with my recommendation". plain resumed
from the half-written code and kept it.

So on resume lean re-decides what the interrupted session's approved plan had settled, when the
plan was not recorded where the new session reads it. The Python timelog saga did not show it
(lean held `H2_resume` there).

## What this saga also checks

- The engine's node path graded every row (no setup or runner errors).
- lean's gate ran its TypeScript checks from the CI workflow (`npx tsc --noEmit`, `npx vitest run`)
  in every lean run (tsc 16–18 and vitest 9–10 times per run, no blocks); this is the first
  bench run of that path.
