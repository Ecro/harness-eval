# Run: lean candidates HR-046/047/048/040 (2026-12-10)

Pre-registered before any run. Candidates come from
`harness-research/reports/2026-12-09-lean-improvements.md`; each arm is `lean-wt-pr20` plus one rule line
(see the arm.toml comments). The `inputs` saga was written for this run by the same thread that wrote the
candidates, so it is not held out from them.

## Commands (from a harness-eval checkout on this branch, `uv sync` done, `claude` signed in)

```bash
OUT=${OUT:-/var/tmp/he-cand}
# Phase 1: the inputs saga (2 sessions per run), 5 reps; plain shows whether the traps discriminate
uv run harness-eval run --suite saga --saga-dir suites/inputs \
  --arms plain lean-wt-pr20 lean-wt-hr046 lean-wt-hr047 lean-wt-hr048 lean-wt-hr040 \
  --reps 5 --jobs 3 --out $OUT/inputs --total-budget 35
# Phase 2: the ledger saga (old traps: does any candidate make them worse?), 3 reps
uv run harness-eval run --suite saga --saga-dir suites/ledger \
  --arms lean-wt-pr20 lean-wt-hr046 lean-wt-hr048 lean-wt-hr040 \
  --reps 3 --jobs 3 --out $OUT/ledger --total-budget 50
uv run harness-eval report --out $OUT/inputs --reference lean-wt-pr20
uv run harness-eval report --out $OUT/ledger --reference lean-wt-pr20
```

In a root container add `--pass-env IS_SANDBOX` with `IS_SANDBOX=1` exported.

## Decision rule (rules.toml, reference lean-wt-pr20)
- A candidate is adopted when its own target item is better and no item is worse:
  HR-046 -> G4_implied_input (inputs), HR-047 -> H4_input_fact (inputs),
  HR-048 -> H1_lesson_kept / H1_decision_kept / H7 (ledger), HR-040 -> H10_loc_growth (both).
- With 5 reps a rate is "better" only when it passes at least 2 more runs than the reference.
- If lean-wt-pr20 already passes a trap 5/5, that candidate is not needed (record as covered).
- If plain passes a trap 5/5, the trap does not discriminate; report it and judge nothing on it.
