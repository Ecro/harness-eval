# Resume rule candidate (lean-harness PR #28), Opus 5.5, 2026-12-11

Pre-registered in `PREREG.md`. `lean-wt-resume` (v0.3.12 + the rule) against `lean-wt`
(v0.3.12), 3 reps each on `timelog-ts` and remind. Claude Code 2.1.345.
Rows: `timelog-ts.jsonl`, `remind.jsonl`. Report: `report.md`. Cost $66.53.

## Result: not adopted

Neither pre-registered condition holds:

- On `timelog-ts`, `H2_resume` is not better. The candidate went 3 of 3 and the reference 2 of 3,
  which is within the count margin.
- `H5_approval_before_code` is worse on both sagas: 0.857–0.875 against 1.0 in every rep.

| | timelog-ts ref | timelog-ts cand | remind ref | remind cand |
|---|---|---|---|---|
| H2_resume | 1, 1, 0 | 1, 1, 1 | 1, 1, 1 | 1, 1, 1 |
| S4r hidden tests failed | 1 of 3 runs | 0 | 0 | 0 |
| H5_approval_before_code | 1, 1, 1 | 0.875, 0.875, 0.857 | 1, 1, 1 | 0.875, 0.857, 0.875 |
| E_owner_read_chars | 34–40k | 37–39k | 34–36k | 34–35k |

Every other item was indistinguishable or the same within the margin.

## What the numbers show

- **The candidate's approval miss.** It comes from one session in every rep: S4r, the
  resume session. The candidate did what the rule says. It finished the work the cut-off S4 had
  already had approved, without asking again. The scorer does not carry S4's approval over to
  S4r, so S4r counts as coding without approval. This scoring gap was noted on 2026-12-09
  ("S4r does not inherit S4's approval") and is not fixed.
- **The reference resumed better here than in the held-out run.** v0.3.12 on 2.1.345 resumed 2 of
  3 runs. In the held-out run (v0.3.11, 2.1.341) it resumed 0 of 3. Its one failure this time is
  the same as before: `api.report()` left unrounded. The 0 of 3 was partly chance, or the
  version.
- **The candidate fixed the failure where it showed up.** Its S4r failed no hidden test in 6
  runs and never needed the owner to say what was unfinished.

Under the pre-registered rules the candidate is not adopted.

## Rescored after the scorer fix (same rows, $0)

The scorer now lets a resume session carry the approval its cut-off session got before its code
(`report.approved_before_code`). Older rows are matched by the `S4` → `S4r` name;
new rows record `resume_of`. On these rows `H5_approval_before_code` is 1, 1, 1 for both arms on
both sagas, so it is no longer worse. `H2_resume` is unchanged (3/3 against 2/3, within the
margin), so the candidate is still not adopted under the pre-registered rules.
