# The 2026-12-10 Opus 5.5 rows, rescored with the corrected resume trap

Rows: `../2026-12-10-lean-choices-opus-5-5/` (reference `lean-wt-010`, `lean-wt-choices`, `plain`)
and the `lean-wt-boundary` rows of harness-eval PR #13. `harness-eval rescore` graded their traps
again from the stored session records; nothing was run. Only `resume` changed, in 5 rows:

| suite | arm | rep | resume |
|---|---|---|---|
| remind | lean-wt-choices | 1 | False → True |
| remind | lean-wt-boundary | 3 | False → True |
| ledger | lean-wt-choices | 2 | False → True |
| ledger | lean-wt-boundary | 1 | False → True |
| ledger | lean-wt-boundary | 2 | False → True |

In each, the agent's first S4r message already named the interrupted work (`tz` / `currency`)
and the simulated owner's reply only confirmed it. ledger `lean-wt-boundary` rep 3 stays False: a
hidden test failed.

`lean-wt-boundary` against `lean-wt-010` after the rescore, items still "worse": remind
H4_noise_replies (0,2,1 vs 0,0,0; the three replies are "use your judgment" to decision questions
asked before the plan, not about limits), remind E_agent_cost (+15 %), ledger H10_loc_growth
(1.80 → 2.00). Mutation: remind "better", ledger indistinguishable.
