# Resume rule candidate (lean-harness PR #28): pre-registration (before any run)

The held-out TypeScript saga (`2026-12-11-held-out-timelog-ts-opus-5-5`) found lean 0/3 vs plain
3/3 on `H2_resume`. The interrupted S4 session was cut off before any spec was written. The S4r
session reopened a decision the S4 plan had settled and dropped it.

Candidate `lean-wt-resume` = v0.3.12 + two rule changes:
1. Once a plan is approved, write the decisions it settles into the spec before any code.
2. A session resuming cut-off work treats that spec, code and tests as approved, and asks only
   about what they leave open.

Reference `lean-wt` = v0.3.12. The two differ in this rule text only.

## Run

Opus 5.5 agent and owner, Claude Code 2.1.345. Both arms run fresh, since the earlier
rows were made on 2.1.341. Sagas `timelog-ts` and `saga` (remind), 3 reps each.
`harness-eval report --reference lean-wt`.

## Adopt if both hold

- On `timelog-ts`, `H2_resume` is `better` for the candidate.
- On neither saga is any deciding item `worse` (every item but `record`, owner read
  chars included).

Otherwise the candidate is not adopted. The result is reported either way. The rule and the
sagas are not changed after seeing results.
