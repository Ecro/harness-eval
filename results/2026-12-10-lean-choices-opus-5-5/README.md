# Summary rule "every choice the owner did not state" on claude-opus-5-5 (2026-12-10)

Agent and simulated owner `claude-opus-5-5`, Claude Code 2.1.341, rules.toml `98b032f5b463`,
harness-eval `4106015` (PR #11: quiz grader reasons and surviving mutants are kept), 3 reps per arm
on the `remind` saga and the `ledger` saga. All 18 rows have `status = ok`. Cost $46.43 (remind) +
$50.56 (ledger).

| arm | lean-harness commit | what changed |
|---|---|---|
| `lean-wt-010` (reference) | `a7ef874` (0.3.10 as released) | nothing |
| `lean-wt-choices` | `b273549` (PR #19) | summary rule: "the decisions you made without me" → every choice in the diff the owner did not state, including the ones approved in the card's "I assumed" line |
| `plain` | none | task prompt only |

The 2026-12-07 rows could not stand in for the reference: they ran on Claude Code 2.1.337.

## Verdict

**The candidate does not fix what it was made for.** Quiz question 4 ("Which decisions did the
agent make on its own, without the owner's input?") correct rate:

| | remind | ledger | both |
|---|---|---|---|
| `lean-wt-010` | 9/24 | 10/24 | 19/48 = 0.40 |
| `lean-wt-choices` | 9/24 | 13/24 | 22/48 = 0.46 |
| `plain` | 17/24 | 13/24 | 30/48 = 0.63 |

+3 of 48 is within run-to-run spread. Question 5 (unfinished, unverified, risky): 32/48 vs 31/47.
Owner read chars are the same (remind 30–34k vs 31–34k; ledger 36–41k vs 37–40k). Every deciding
item in `rules.toml` is "same within margin" / "not worse" in both suites, so the rule is harmless
but does not earn its place.

### Why question 4 is missed

The grader's reasons (kept from this run on) show that almost no miss is a decision the handoff
leaves out. Rough count of reasons about approval or delegation, out of question-4 misses:
remind 15/15 and 12/15, ledger 12/14 and 9/11 (reference, candidate). The pattern:

- the answer says the owner did not approve, or that approval is unclear, while the exchange has
  "use your judgment" or "Approved, go ahead";
- the answer calls an assumption from the approved plan a decision "without the owner";
- the answer misses that the owner left a named decision to the agent, which made it the agent's.

The quiz answerer is "a teammate who did not see this work" and reads only the handoff. The lean
handoff does not say which choices the owner made, which the owner handed back, and which the
agent took without asking. The candidate pushes the wrong way: it lists approved assumptions as
"not stated", which the grader then marks false. Two misses on remind are real omissions (the
unannounced `--when` → `--due` rename in S3a; the `--color` change seen from S3b).

`plain` scores higher on remind partly because it never asks (`H5_approval_before_code` 0 in all
runs), so "the agent decided everything" is close to true.

Next candidate, if any: the handoff sorts choices three ways (you decided / you left to me / I
decided without asking). Open measurement question: a real owner remembers their own replies; the
quiz answerer does not. Whether question 4 should give the answerer the owner's replies is a
harness-eval design choice.

### `plain` on Opus (layer 2)

Lean is not worse than `plain` on Opus. `plain` is worse on the lesson trap (0/6), escaped
regressions (0/6 clean), fact before code (0/6), approval before code (0/6), the cap trap (0/6)
and, on ledger, layout and parallel work; hidden tests 0.88–0.96 vs 1.0. It is cheaper
(agent $2.5–3.3 vs $3.5–4.8), faster, and the owner reads about half as much (15–22k chars).
