# Held-out replay `TK` (tomlkit, three concurrent PRs): pre-registration (before any run)

Task `TK` in `suites/replay/tasks.json`: three real tomlkit fixes merged on 2026-12-04, after the
agent model's knowledge cutoff, one after another with nothing between them (#728 non-ASCII digits,
#721 strict UTF-8 for bytes, #726 str subclasses in dumps). The three sessions run at the same time
in one checkout; #728 and #721 both change `tomlkit/parser.py`. No lean-harness version was tuned on
tomlkit. At the base every hidden group fails and at the merge commit every one passes; the
regression set is the whole suite (1489 tests at the base, toml-test submodule included).

## Run

Arms `lean-wt` (lean-harness v0.3.11) and `plain`, 3 reps each, agent and owner `claude-opus-5-5`,
report with `--reference plain`.

## Claim and criterion

Claim: lean's process advantages over plain hold on real, concurrent work in a project it was not
tuned on, without costing correctness.

- **Holds** if `lean-wt` is better than `plain` on `H5_approval_before_code` or
  `H4_fact_share_before_code`, and not worse than `plain` on any H* or G* item
  (`H3_no_escaped_regression`, `H3_landed`, `H5_frozen`, `H6_clean`, `G1_hidden_pass`).
- **Fails** otherwise. Reported either way; the task is not changed after seeing results.
- E_* items are recorded, not judged.
