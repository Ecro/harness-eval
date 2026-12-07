# Self-prune of lean-harness on claude-opus-5-5 (2026-12-07)

Agent and simulated owner `claude-opus-5-5`, Claude Code 2.1.337, rules.toml `98b032f5b463`, 3 reps per
arm on the `remind` saga and the `ledger` saga. Only rows with `status = ok` are kept here.

| arm | lean-harness commit | what changed |
|---|---|---|
| `lean-wt-main` (reference) | `1d97706` (main, 0.3.9) | nothing |
| `lean-wt-o55-tests` | `2958549` (branch `claude/project-thread-bvo6wx`) | the bullet "Write tests, have one subagent review your diff, and fix what it finds." removed |

## Verdict

`lean-wt-o55-tests` is not worse than the reference on any deciding item in either suite, and is
cheaper and faster: agent cost per run 6.57 → 3.62 USD (remind) and 6.66 → 4.15 USD (ledger), wall
time −35 % / −30 %. Under the procedure this is an **adopt** candidate. The removal is a proposal only.

What the frozen rules call "indistinguishable" but a reader should know:

- Hidden tests outside the cut-off session S4: the reference passed all of them in 6 of 6 runs; the
  candidate failed some in 2 of 6 (remind rep 3 S4r: 1 test; ledger rep 2 S3a: 2 tests and S4r: 3).
- Mutation score (remind) median 0.825 → 0.725, inside the reference's own spread (0.70 to 0.875).
- The reference made 23 (remind) and 29 (ledger) subagent calls, the candidate none, and the candidate
  edited test files about half as often (30 vs 71, 55 vs 124). The saving comes from the review step.

Other finding: on this model the reference missed the ledger lesson trap (`E1_no_recurrence`) in 3 of 3
runs.

A second candidate (drop "Write each lesson as the exact command…") was started and stopped for budget;
it has no finished rows and its arm is not shipped.

Files: `report-remind.md`, `report-ledger.md` (`harness-eval report --reference lean-wt-main`),
`remind.jsonl`, `ledger.jsonl`.
