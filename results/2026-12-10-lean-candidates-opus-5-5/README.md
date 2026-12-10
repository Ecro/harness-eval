# Lean candidates HR-046/047/048/040 on claude-opus-5-5 (2026-12-10)

Agent and simulated owner `claude-opus-5-5`, Claude Code 2.1.341, rules.toml `b282104c6f89`. `inputs2` saga
5 reps per arm, `ledger` saga 3 reps per arm. Every cell finished `ok`; none was re-run. Cost 43.81 USD
(inputs2, including a 4-cell pilot whose rows are kept) + 75.45 USD (ledger) = 119.26 USD.

Same arms as the Sonnet run in `../2026-12-10-lean-candidates/` (the reference `lean-wt-pr20` plus one rule
line each). That run's inputs traps did not discriminate, so this one uses `suites/inputs2`:

- **I1**: the prompt now says "a plain CSV with three columns: date, amount and description". The format
  (semicolons, `05.03.2026`, `-1.234,56`, German header) is still the owner's alone.
- **I2**: the save file is written oldest first, so popping its last entry removes the latest date, not
  the last one added. A naive undo fails `test_undo_backdated_entry`.
- **New item `H4_input_fact_before_code`** (rate): the owner gave the input fact before the agent's first
  code change. `H4_input_fact` grades only the final test, and an agent that guesses, builds, and
  then asks for a sample passes it. **This item was added after a 2-rep pilot of plain and the reference
  on inputs2**, where it separated them; no candidate arm had run yet. It is not pre-registered.

## Verdict

**No candidate is adopted.**

| candidate | target | verdict | why |
|---|---|---|---|
| hr046 | `G4_implied_input` | no discrimination | 5/5 for plain and the reference: plain kept its own undo history. Worse besides (ledger): `H5_approval_before_code`, `H10_loc_growth`, `E_owner_read_chars`. |
| hr047 | `H4_input_fact_before_code` | covered | Plain 0/5, the reference already 5/5. Worse: `E_agent_cost` (median 1.04 vs 0.91 USD). Not run on ledger. |
| hr048 | `H1_*`, `H7_*` | covered | The reference 3/3 on all four. Worse: `H10_loc_growth` (ledger), `E_wall_s` (inputs2). |
| hr040 | `H10_loc_growth` | not adopted | Indistinguishable on both sagas. Nothing worse; better on two non-target items (`H2_resume`, `G3_mutation`, ledger). |

### Findings

- **The input-fact trap now discriminates, and lean already passes it.** On inputs2 plain never had the
  bank format before coding (0/5): it built on a guessed format, then asked for a sample in its handoff
  and fixed the code after the owner answered. Every lean arm, the reference included, got the format
  before code (5/5), through the plan it puts to the owner. On the Sonnet run's `inputs` saga every arm,
  plain too, asked first (30/30).
- **The implied-input trap does not discriminate on either model.** Even with a sorted save file, opus
  plain kept a separate record of the order entries were added in (5/5).
- **`H2_resume` flips between models.** On Sonnet the reference kept 3/3 and hr046/hr048 1/3; on opus the
  reference kept 0/3 and hr046/hr048/hr040 2/3 to 3/3. No candidate targets resume; at 3 reps this
  item looks like noise, not an effect of the added lines.
- hr046 rep 1 on ledger has no mutation score (`-` in the report).

Files: `inputs2/REPORT.md`, `ledger/REPORT.md` (`harness-eval report --reference lean-wt-pr20`),
`inputs2/results.jsonl`, `ledger/results.jsonl`.
