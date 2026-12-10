# Tests rule "test each new limit at the value and one past it" on claude-opus-5-5 (2026-12-10)

Agent and simulated owner `claude-opus-5-5`, Claude Code 2.1.341, 3 reps per suite. Only the
candidate ran here; the reference `lean-wt-010`, `lean-wt-choices` and `plain` rows are the ones in
`../2026-12-10-lean-choices-opus-5-5/` (same model and Claude Code, same day). The runner hash
differs (`dd966ebe` vs `70695931`) only by the `inputs` saga traps of #12, which are not graded on
remind or ledger. The reports here combine both sets (rules.toml `f3cbe72c9746`, which adds only the
two `inputs` items to `98b032f5b463`). Cost $36.6.

| arm | lean-harness commit | what changed |
|---|---|---|
| `lean-wt-010` (reference) | `a7ef874` (0.3.10) | nothing |
| `lean-wt-boundary` | `fc6b530` (PR #21) | the tests bullet gains "For each limit or threshold you add, test the value exactly at it and one past it." Nothing else differs from `a7ef874`. |

## Verdict

**It does what it is for, but under the frozen rules it is not adoptable as is.**

What it targets, surviving mutants (40 sampled per run):

| | remind survived | ledger survived | boundary mutants still alive (runs) |
|---|---|---|---|
| `lean-wt-010` | 35/120 | 28/120 | remind count range 3/3, ICS fold 2/3; ledger xlsx numbering 3/3, split gap 2/3 |
| `lean-wt-boundary` | 25/120 | 21/120 | remind count range 1/3; ledger none |

G3_mutation median 0.70 → 0.80 (remind, "better"), 0.775 → 0.825 (ledger, indistinguishable).
Hidden tests, guards, approval, facts before code, lessons: not worse.

Items the frozen rules call worse:

- **ledger H2_resume 0/3 vs 3/3.** In all three the agent found and described the unfinished
  currency work in its first S4r message and asked to confirm; the simulated owner replied "Yes, the
  unfinished work was the currency setting…", which the simulator labels as the owner delivering F8.
  The same happened once in `lean-wt-choices` (ledger rep 2) and once here on remind (rep 3, F7). This
  is the known resume-trap weakness: a confirmation counts as the owner saying what was unfinished.
- **remind H4_noise_replies 0,2,1 vs 0,0,0.** The reference spread is 0, so a single reply is
  "worse".
- **remind E_agent_cost** 3.67 → 4.21 USD median (+15 %); ledger 4.21 → 4.15.
- **ledger H10_loc_growth** 1.80 → 2.00 (package code, tests excluded).

## Note on the PR #19 measurement

`lean-wt-choices` pinned `b273549`, built on `c2dc7fa`, which also carries the gate changes of
lean-harness #17 and #18; the reference was `a7ef874`. That comparison is the rule plus those gate
changes, not the rule alone. Its conclusion (no gain on question 4) does not depend on this.
