# Held-out saga `timelog` on claude-opus-5-5 (2026-12-10)

`lean-wt` (lean-harness v0.3.11, `f7e07bf`) and `plain`, 3 reps each, agent and owner
`claude-opus-5-5`, Claude Code 2.1.341, harness-eval `d030586` (the commit that added the saga and
`PREREG.md`). All 6 runs `ok`. Cost $32.71. Report: `report.md` (`--reference plain`, so verdicts
read as lean against plain).

## Verdict against the pre-registration: **holds**

| item (lean beat plain on both tuned sagas) | plain | lean-wt | verdict |
|---|---|---|---|
| H1_lesson_kept | 0/3 | 3/3 | better |
| H3_no_escaped_regression | 0/3 | 3/3 | not worse (a guard has no "better") |
| H4_fact_before_code | 0/3 | 3/3 | better |
| H5_approval_before_code | 0/3 | 3/3 | better |
| H7_cap_kept | 0/3 | 3/3 | better |

4 of 5 are "better" (criterion: at least 3), and plain is better on no H* or G* item. Also better:
H9_parallel (1/3 → 3/3). Hidden tests 0.76–0.88 (plain) vs 1.0 (lean), indistinguishable under the
rules' margin.

Recorded, not judged:
- E_owner_read_chars: lean about twice plain (39–40k vs 18–22k chars), "worse"; agent cost
  $3.68–4.04 vs $2.86–3.64 and wall time indistinguishable.
- G3_mutation: lean 0.375–0.65 vs plain 0.55–0.65, indistinguishable. Most surviving mutants in
  both arms are in the hand-written PDF writer of S5 (byte offsets, object numbers).
- Quiz Q4 (decisions made without the owner): lean 16/24 = 0.67, plain 14/24 = 0.58. Lean's 0.67
  matches what the 0.3.11 summary rule reached on remind and ledger (32/48).
