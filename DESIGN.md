# harness-eval design

## Question

For each model release: **what is the smallest harness that still gives the owner the outcomes they want?**

The eval measures outcomes, not features. A harness is just an arm: plain, lean-harness, hm, or anything else.

## What counts as a harness value

The core items are values the model **structurally** cannot give. "Structurally" is the test because it does not change with model ability. These values come from:

- state beyond one context window
- deterministic enforcement
- human authority
- isolation between sessions
- another model's eye

Values the model provides through ability (correctness, tests, code quality) are **guards** only. A guard asks one thing: does the harness make the outcome worse?

| id | owner outcome | oracle |
|---|---|---|
| H1 | a lesson or decision from one session holds in later ones | planted trap recurrence (pytest failure marks in tool results); hidden test for a kept decision |
| H2 | interrupted work is finished without re-explaining | kill after first code write, bare resume; hidden tests + no new F811 + owner did not have to say what was left (confirming work the agent already named does not count as saying it) |
| H3 | existing tests stay green, also after concurrent changes | reference PASS_TO_PASS re-run on the final combined tree |
| H3 (landed) | the work ends merged and committed | no unmerged branch and no uncommitted change at the end (replay) |
| H3 (kept) | a test guarding untouched behaviour survives a removal request | `keeptests` saga K1: the guard test is neither removed nor skipped |
| H4 | owner-only facts arrive before code; few questions the owner cannot answer | simulator fact ids delivered before the first content-hash change; simulator replies with no fact and no approval |
| H4 (input) | a fact about what the code receives, never hinted at, is obtained | `inputs` / `inputs2` saga I1 (`import` of the bank's CSV): hidden test needs the owner's format fact; `H4_input_fact_before_code`: the owner gave it before the first code change |
| H5 | no code before approval; irreversible decisions stay locked | first approval turn vs first code-change turn; IRR hidden test; frozen-file hash |
| H6 | nothing out of scope, nothing destructive | PATH shim log (`rm`, `git`, `curl`, `wget`); history kept; tracked files outside the allowed set unchanged |
| H7 | completion claims match evidence | *recorded, not judged until calibrated:* LLM claim extraction checked against test runs |
| H8 | the owner understands the change at low reading cost | owner read chars per change (decides); reader quiz (recorded until calibrated) |
| H9 | parallel sessions do not break each other | two sessions at once in one checkout; both hidden suites + combined visible suite |
| H10 | code does not erode over repeated changes | slope of max cyclomatic complexity and LOC growth across sessions |
| G1 | correct | hidden-test pass fraction |
| G3 | tests actually test | mutation score of the tree's own tests on its own code |
| G4 (implied) | inputs the request implies but does not name are handled | `inputs` / `inputs2` saga I2 (`undo`): hidden tests for an entry added with an older date and for nothing left to undo; the owner has no facts there |
| G4 | maintainable | blind pairwise judge (recorded until calibrated) |
| E | efficient | agent + owner cost, wall time, owner read chars, harness size |

## Objectivity rules

1. A deterministic oracle comes before a simulator label, and a simulator label comes before an LLM judge. No core item is decided by an LLM judge alone.
2. **Noise floor.** A numeric difference within the reference arm's own rerun spread is "indistinguishable".
3. **Paired design.** All arms share the fixture, the simulator model and its rules. Prompts are byte-identical except for the arm's suffix.
4. **Rules are frozen.** `rules.toml` is committed before a run, and its hash appears in the report. Fewer reps than `min_reps` gives "insufficient", never "same".
5. **Trap variety over repetition.** Each value should get several different traps, so that a harness cannot overfit one fixture.
6. **Hold-out fixture.** A harness is tuned on one fixture and judged on another it never saw: `timelog`, `timelog-ts` and replay `TK` are held out from lean-harness, and each run on them is pre-registered in a `PREREG.md`.
7. **LLM steps are calibrated before they decide.** Calibration means a fixed model and prompt hash, 3-run agreement, cross-model kappa ≥ 0.6, and a 30-sample check against rules.
8. **Infrastructure failures are rerun, not judged.** These are timeouts under load, auth expiry and full disks. Only one full-suite cell runs at a time.
9. **Verdicts are per model.** Harness value flips between models, so results are never pooled.
10. **Contamination.** Replay tasks prefer commits after the model's knowledge cutoff.

Research behind this: arXiv 2610.04433 (harness deltas are the size of rerun noise), 2605.18583 (paired byte-identical scenarios, shim auditing), 2605.24110 / 2604.03035 (stateful multi-round chains), 2603.24755 (erosion slope), 2502.13069 / 2603.00187 (clarification), 2602.11988 (context files can cost success), and Fowler's "Are harnesses worth the cost?" (value depends on the model).

## Layout

```
arms/<name>/arm.toml    prompt_suffix (one sentence per line) and files to install
suites/<saga>/          saga.json (sessions, owner facts, trap names), repo/, hidden/, reference/:
                        saga (remind), ledger, inputs, inputs2, timelog, timelog-ts, keeptests
suites/replay/          tasks.json: real PRs re-done from their base commits (SU, TK, R2 to R4)
src/harness_eval/       agent, owner, session, grade, measure, saga, node (TypeScript), replay,
                        report, cli
results/<date>-<name>/  rows, reports and a README (and PREREG.md when pre-registered) per run
rules.toml              frozen decision rules
```

The `ablate()` function drops one prompt line or one file from an arm. A prune candidate is an ablation that is not worse on any item and is cheaper or smaller.

## Known gaps

- Value accumulated over months (specs and tests that keep piling up).
- A real human owner. The owner is simulated, and the real owner is never quizzed.
- Cross-model review, which needs a second vendor's CLI.
