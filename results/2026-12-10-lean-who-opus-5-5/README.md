# Summary sorts choices by who made them, on claude-opus-5-5 (2026-12-10)

Candidate `lean-wt-who` = lean-harness `abbab41` (0.3.10 `a7ef874` + the summary change of
lean-harness PR #22 only): "the decisions you made without me" → the choices sorted as "You
decided:" (including what you approved in my card), "You left to me:" and "I decided without
asking:" (including any change you did not ask for). 3 reps per suite on harness-eval main
(`e809884` + this arm), Claude Code 2.1.341, agent and owner `claude-opus-5-5`, cost $36.19.
Reference: the 6 `lean-wt-010` reps per suite of 2026-12-10 (`../2026-12-10-rescore-resume/` and
`../2026-12-10-lean-boundary-6rep-opus-5-5/`). The reports use rules.toml `b282104c6f89`, which
differs from earlier reports only by an `inputs`-saga item.

## Pre-registered (in the arm file and PR #22 before the run)

Adopt only if quiz Q4 ("Which decisions did the agent make on its own, without the owner's
input?") reaches at least 30/48 over remind + ledger, and no deciding item is worse.

## Result: both met — adopt

| quiz | reference (6 reps) | candidate (3 reps) |
|---|---|---|
| Q4 remind | 19/48 | 16/24 |
| Q4 ledger | 23/48 | 16/24 |
| Q4 both | 42/96 = 0.44 | **32/48 = 0.67** |
| Q1–Q5 mean (O_quiz, record) | 0.65–0.78 | 0.75–0.86 |

Deciding items: none worse in either suite; ledger H1_lesson_kept better (3/6 → 3/3). Owner read
chars indistinguishable (remind median 35.1k → 36.8k, ledger 38.0k → 37.6k). Agent cost and wall
time indistinguishable. Handoffs use the three labels as asked.
