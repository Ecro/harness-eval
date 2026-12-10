# Boundary-test rule, 6 reps per arm on claude-opus-5-5 (2026-12-10)

Three more reps of `lean-wt-010` (reference, lean-harness `a7ef874`) and `lean-wt-boundary`
(`fc6b530`, lean-harness PR #21) per suite, run on harness-eval `20d0cf3` (with the corrected
resume trap of #14), Claude Code 2.1.341, agent and owner `claude-opus-5-5`. Cost $36.46 (remind) +
$38.44 (ledger). `remind.jsonl` / `ledger.jsonl` hold only these new rows. The reports combine them
with the first three reps of each arm as rescored in `../2026-12-10-rescore-resume/`.

## Verdict

**Not adoptable under the frozen rules: ledger H2_resume is worse (4/6 vs 6/6).** Everything else
is not worse; the cost, noise-reply and LOC-growth items that were "worse" at 3 reps are
indistinguishable at 6.

| item | reference | candidate | verdict |
|---|---|---|---|
| remind G3_mutation | 0.70 median | 0.81 | better |
| ledger G3_mutation | 0.76 | 0.80 | indistinguishable |
| ledger H1_lesson_kept | 3/6 | 5/6 | better |
| ledger H2_resume | 6/6 | 4/6 | **worse** |
| remind E_agent_cost | 3.93 | 4.14 | indistinguishable |
| remind H4_noise_replies | 0,0,0,1,2,1 | 0,2,1,0,0,0 | indistinguishable |

### The two resume failures

Both fail the same hidden test, `test_format_amount_uses_currency` (`format_amount(1250)` should
give `€12.50` once `currency = EUR` is set). In both the agent made `format_amount` take the symbol
as an argument that the CLI fills, instead of reading the setting itself. In one run the agent put
this to the owner in S4 as a decision with that option recommended, because the CSV export also
calls `format_amount` and must stay symbol-free; the owner said "use your judgment". Nothing in the
transcripts ties the choice to the tests rule, and 2 of 6 vs 0 of 6 is within chance (Fisher exact
p ≈ 0.45), but the frozen rule counts it.
