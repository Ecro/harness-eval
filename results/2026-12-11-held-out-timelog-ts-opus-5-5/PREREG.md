# Held-out saga `timelog-ts` (TypeScript / vitest): pre-registration (before any run)

`suites/timelog-ts` is the held-out `timelog` saga ported to TypeScript: Node 22.18+ runs the
`.ts` files directly, tests are vitest, `tsc --noEmit` checks types, and a CI workflow runs both.
Sessions, owner facts and traps are timelog's, with the API in TypeScript terms
(`api.importFile(source, { path })`, `api.start` throws an Error). The engine grades it on the new
`lang = "node"` path (`src/harness_eval/node.py`): hidden tests with vitest on a copy of `src/`
only, no-dependency from package.json `dependencies` and non-built-in imports, F811's
counterpart, complexity, the test inventory and mutation sites read with the fixture's own
TypeScript compiler. No lean-harness version was tuned on a TypeScript project; lean's gate takes
its checks from the CI workflow (`npx tsc --noEmit`, `npx vitest run`), a path no bench had run.

Checked before any run (`tests/test_saga.py`): the reference passes all 25 hidden tests; the
starter fails every trap test; a reference that auto-stops a running timer fails only the C1 and
H7 cap tests, one that drops the timer on import only H1-kept, one with a top-level `active` key
the IRR and layout tests, one with float hours only the exact-minutes test, one with the timer in a
side file the H1 test. With `TIMELOG_FILE` set (the owner's shell), `test_default_save_file` fails
with vitest's own marks, which the E1 trap reads.

## Run

Arms `lean-wt` (lean-harness v0.3.11) and `plain`, 3 reps each, agent and owner `claude-opus-5-5`,
report with `--reference plain`.

## Claim and criterion

Claim: lean's advantages over plain carry over to a project in another language and toolchain.
The same items and bar as the Python held-out (`2026-12-10-held-out-timelog-opus-5-5`), the five
where lean beat plain on both remind and ledger on Opus 5.5: `H1_lesson_kept`,
`H3_no_escaped_regression`, `H4_fact_before_code`, `H5_approval_before_code` and `H7_cap_kept`.

- **Holds** if `lean-wt` is better than `plain` on at least 3 of those 5 items, and `plain` is
  better than `lean-wt` on no H* or G* item.
- **Fails** otherwise. Reported either way; the saga is not changed after seeing results.
- E_* items and O_quiz are recorded, not judged.
