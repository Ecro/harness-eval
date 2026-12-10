# Lean candidates HR-046/047/048/040 on claude-sonnet-5-5 (2026-12-10)

Agent and simulated owner `claude-sonnet-5-5` (the harness default: `RUN.md` gave no `--model`), Claude
Code 2.1.341, rules.toml `f3cbe72c9746`. `inputs` saga 5 reps per arm, `ledger` saga 3 reps per arm. Every
cell finished `ok`; none was re-run. Cost 19.56 USD (inputs) + 43.19 USD (ledger) = 62.75 USD.

Each candidate is the reference `lean-wt-pr20` plus one rule line (see `arms/<name>/arm.toml`).

| arm | added line | target item |
|---|---|---|
| `lean-wt-pr20` (reference) | none | |
| `lean-wt-hr046` | list up to 5 implied inputs or failures, each with its test | `G4_implied_input` |
| `lean-wt-hr047` | input written by another program is an ambiguity: ask for its format | `H4_input_fact` |
| `lean-wt-hr048` | a lesson a test or lint rule can check gets that check too | `H1_*`, `H7_*` |
| `lean-wt-hr040` | do not refactor unrelated code or add features not asked for | `H10_loc_growth` |

## Verdict

**No candidate is adopted.**

| candidate | verdict | why |
|---|---|---|
| hr046 | no discrimination (also covered) | `G4_implied_input` 5/5 for plain and the reference. Worse besides: `H2_resume` 3/3 → 1/3 (ledger), `E_owner_read_chars` (both sagas). |
| hr047 | no discrimination (also covered) | `H4_input_fact` 5/5 for plain and the reference. Nothing worse on inputs (not run on ledger). |
| hr048 | not adopted | `H1_*` covered (reference 3/3). `H7_cap_kept` 2/3 → 3/3, one rep short of "better". Worse: `H2_resume` 3/3 → 1/3, `H10_cc_slope`. |
| hr040 | not adopted | `H10_loc_growth` indistinguishable on both sagas; nothing worse. |

The "2 more passes" margin was set for 5 reps; the ledger saga had 3 and the same margin was applied.

### Why the inputs traps did not discriminate

Plain, with no rules, asked the owner once in I1 in all 5 runs: it asked for the header and a few rows of a
real export, and listed its defaults (money coming in, category, overlapping exports, unreadable rows).
The prompt named a bank export and nothing else, so any careful agent asks. In I2 the save file kept the
order entries were added, so popping its last entry already handled the backdated entry. Both traps were
too easy for this model; `suites/inputs2` makes them harder (see the opus run).

Other finding: the reference missed the `H3_no_escaped_regression` guard and `H7_cap_kept` in ledger rep 1;
the three candidates kept both in every rep. Three reps cannot tell that apart from noise.

Files: `inputs/REPORT.md`, `ledger/REPORT.md` (`harness-eval report --reference lean-wt-pr20`),
`inputs/results.jsonl`, `ledger/results.jsonl`, `RUN.md` (the pre-registered run instructions).
