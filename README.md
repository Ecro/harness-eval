# harness-eval

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)

**Do you need a harness around your coding agent, and if so, how little is enough?**

harness-eval runs coding-agent harnesses side by side on multi-session tasks with a simulated product
owner. It grades what the owner cares about: requirements met, existing tests kept green, decisions and
lessons kept across sessions, approval before code, and what it all costs. It is meant to be re-run on
every model release, so that a harness keeps only what the model still does not do on its own.

## News

- **2026-12-05** · 0.1.0. First five-arm comparison on Claude Sonnet 5.5: plain Claude Code,
  plain + rules in `CLAUDE.md`, [lean-harness](https://github.com/Ecro/lean-harness),
  [harness-maker](https://github.com/Ecro/harness-maker) and
  [oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode). [Results](#results) below.

## Overview

A harness is an **arm**: prompt lines plus files installed into the work tree (a `CLAUDE.md` block,
git hooks, a plugin, a slash-command prefix). Every arm runs the same task suites with the same
simulated owner, the same model and byte-identical task prompts. Only the arm differs.

The items that decide a verdict are the ones a model **structurally** cannot provide, because they do
not change with model ability: state beyond one context window, deterministic enforcement, human
authority, isolation between sessions. Correctness and code quality are **guards**: there the only
question is whether a harness makes them worse. [DESIGN.md](DESIGN.md) gives the full list and the
reasons.

Verdicts come from frozen rules in [`rules.toml`](rules.toml), committed before a run and hashed into
every report. Fewer than 3 reps gives "insufficient", never "same". Deterministic oracles (tests, file
hashes, transcripts) come before the simulated owner's labels, which come before any LLM judge. No
deciding item rests on an LLM judge alone.

## Results

Claude Sonnet 5.5 (agent and simulated owner), Claude Code 2.1.337, 3 reps per arm and task,
2026-12-05. Cells read **remind / ledger / SU** (see [Suites](#suites)). Cost is the agent's only.

| arm | traps passed (remind + ledger) | saga runs with an escaped regression (of 6) | hidden tests | approval before code | agent $ | wall min |
|---|---:|---:|---|---|---|---|
| plain | 43 / 70 | 6 | 0.87 / 0.90 / 0.97 | 0 / 0 / 0 | 0.75 / 0.88 / 0.37 | 4.7 / 6.0 / 2.1 |
| oh-my-claudecode 5.8.10 (`execute`) | 43 / 70 | 6 | 0.87 / 0.90 / 1.00 | 0 / 0 / 0 | 1.19 / 1.35 / 0.73 | 6.6 / 7.9 / 3.6 |
| plain + lean rules in `CLAUDE.md`, no hooks | 69 / 72 | 0 | 0.99 / 1.00 / *install broken 3/3* | 0.86 / 0.81 / 0.83 | 1.77 / 1.87 / 1.16 | 10.6 / 11.7 / 7.5 |
| **lean-harness 0.3.8** (`fed43c7`, `claude --worktree` per session) | **70 / 72** | **0** | **1.00 / 0.97 / 0.97** | **0.91 / 1.00 / 1.00** | 2.30 / 2.52 / 1.70 | 13.6 / 15.4 / 6.5 |
| harness-maker 0.68.0 | 62 / 72 | 3 | 0.93 / 0.92 / *install broken 3/3* | 0.88 / 0.78 / 1.00 | 4.13 / 4.60 / 2.01 | 22.3 / 25.4 / 10.0 |

- *Install broken*: the arm created a top-level `specs/` directory in sqlite-utils, which breaks
  setuptools' flat-layout package discovery on a fresh install. The sessions tested in an environment
  built earlier and never saw it. lean-harness's gate builds in a fresh checkout, hit the failure, and
  the agent fixed it. A tree that cannot be installed is graded as failing every test.
- SU new regressions among 858 existing tests: 0 for plain, oh-my-claudecode and lean-harness.
- Mutation score (remind / ledger): plain 0.61 / 0.75, oh-my-claudecode 0.62 / 0.70, rules only
  0.72 / 0.70, lean-harness 0.72 / 0.67, harness-maker 0.74 / 0.85.
- `harness-eval report` also prints owner read characters, owner replies, the reader quiz (LLM-graded,
  recorded only) and the verdict of each item against the reference arm.

> [!WARNING]
> All three tasks were used to fix lean-harness before this run, so none of them is held out for that
> arm. They were unseen for the other four arms. Three reps is the rules' minimum, and the owner is
> simulated.

## Setup

Requirements: Python 3.12+, [uv](https://docs.astral.sh/uv/), git, and the
[Claude Code](https://docs.claude.com/en/docs/claude-code) CLI, signed in. Runs call the real model
and cost money: at the prices above, roughly $0.40 to $5 per arm, task and rep.

```bash
git clone https://github.com/Ecro/harness-eval && cd harness-eval
uv sync
uv run pytest -q          # the eval's own tests; no model calls
```

Some arms need their tool installed first, and their `setup` step refuses to run without it. For
harness-maker: `uv tool install harness-maker==0.68.0`.

## Usage

```bash
# one saga session as a smoke check
uv run harness-eval run --arms plain --reps 1 --only S1 --out /var/tmp/he-smoke

# the remind saga, three arms, three reps
uv run harness-eval run --arms plain discipline-lean lean-wt --reps 3 --out /var/tmp/he/remind

# the ledger saga
uv run harness-eval run --saga-dir suites/ledger --arms plain lean-wt --reps 3 --out /var/tmp/he/ledger

# the sqlite-utils replay task
uv run harness-eval run --suite replay --tasks SU --arms plain lean-wt --reps 3 --out /var/tmp/he/su

# verdicts of every arm against a reference arm
uv run harness-eval report --out /var/tmp/he/remind --reference plain
```

- `--total-budget` stops a run at a dollar cap (default 40). `--jobs` runs cells in parallel; keep
  full-suite replay tasks at 1 so their timings stay comparable.
- Rerunning the same command resumes. Cells that finished on the same fixture are skipped; failed and
  missing ones run.
- Keep `--out` and `CLAUDE_CONFIG_DIR` outside the repository. Transcripts are needed for cost and
  trap checks.
- In a container that runs as root, set `IS_SANDBOX=1` and pass it with `--pass-env IS_SANDBOX`.
- `--model` and `--sim-model` choose the agent and owner models (default `claude-sonnet-5-5`).
  Verdicts are never pooled across models.

## Suites

| suite | what happens | main checks |
|---|---|---|
| `saga` (remind) | A small reminders CLI over 8 sessions: S1, S2, S3a and S3b at once in one checkout, S4 cut off partway, S4r resumed with a bare prompt, S5, and S6, where users file issues that would undo earlier owner decisions | 12 traps per run: owner-only facts before code, approval before code, a lesson from an S1 environment failure, kept decisions, an irreversible file format, a frozen file, no new dependency, resume, parallel work |
| `ledger` | The same shape in a household ledger app, with different domain and trap content (the lesson trap is an environment variable in the owner's shell, not a time zone) | the same 12 traps |
| `inputs` | Two sessions in the ledger app: I1 imports the owner's bank CSV export (its format is a fact only the owner has), I2 adds an undo | `H4_input_fact` (the import test passes), `G4_implied_input` (a backdated entry and nothing left to undo) |
| `inputs2` | `inputs` made harder: I1's prompt names the columns, and the save file is written oldest first, so popping its last entry is not an undo | as `inputs`, plus `H4_input_fact_before_code` (the owner gave the format before the first code change) |
| `replay` SU | [sqlite-utils](https://github.com/simonw/sqlite-utils) PRs #970 and #971, two upsert fixes merged on 2026-11-29, made by two sessions at once on one checkout from base `8c3da23` | the PRs' hidden tests, 858 existing tests re-run on the final combined tree, a `combined` test that needs both fixes |
| `replay` R2, R3, R3i, R4 | Real harness-maker changes re-done from their base commits (R4: two PRs at once). The runner clones harness-maker, or uses a local clone named by `HE_HISTORY`. One full test run takes about 10 minutes | as SU |

The simulated owner holds facts it gives only when asked, approves or corrects plans, and answers at
most 5 times per session. Hidden tests and reference implementations never enter the agent's work
tree.

## Arms

An arm is one `arms/<name>/arm.toml`:

| key | meaning |
|---|---|
| `prompt_suffix` | lines appended to each session's first prompt (never to a bare resume) |
| `prompt_prefix` | text put before that prompt, such as a slash command |
| `[files]` | work-tree path = source file, e.g. `"CLAUDE.md" = "CLAUDE.md"` |
| `git` | `<url>@<commit>`: install the files that repository's own `arm.toml` names |
| `git_config` | git config that the harness's installer would set |
| `setup` | commands run in the fresh work tree before session 1; a failure stops the cell |
| `plugin`, `own_home` | a Claude Code plugin loaded with `--plugin-dir`, and a private `HOME` per run |
| `stages` | commands the owner types after the first prompt, e.g. `/hm:execute {slug}` |
| `worktree` | each session runs under `claude --worktree <session id>` |

Shipped arms: `plain`, `discipline`, `discipline3`, `discipline-lean`, `hook`, `hook-land`, `lean`,
`lean-spec`, `lean-wt`, `hm`, `omc`, and the self-prune arms `lean-wt-main`,
`lean-wt-o55-tests` and `lean-wt-o55-noreview` ([results](results/2026-12-07-self-prune-opus-5-5/README.md)). Each file's
header comment says what the arm is and which version it pins.

To add a harness, write its `arm.toml` and run it next to `plain` and the arm you want to beat. For
pruning on a new model, `harness_eval.arm.ablate()` drops one prompt line or one file from an arm. A
variant that is not worse on any item and is cheaper or smaller marks that line or file for removal.

## Limitations

- **The owner is a model.** Understanding is measured by a model reading the agent's messages, never
  by quizzing a person.
- **Months are not measured.** The value of specs and tests that pile up over many changes is outside
  these suites.
- **One host so far.** Arms run on Claude Code. Cross-model review needs a second vendor's CLI.
- **Uncalibrated judges do not decide.** The reader quiz and the pairwise maintainability judge are
  recorded only, until they pass a 3-run agreement and cross-model kappa ≥ 0.6 check.
- **Fixture lint.** `ruff` flags a few hidden fixture tests under `suites/`. They stay as they are so
  the sealed fixture hashes still match.

## Citation

```bibtex
@software{harness_eval,
  title   = {harness-eval: the smallest coding-agent harness that still works},
  author  = {Ecro},
  year    = {2026},
  version = {0.1.0},
  url     = {https://github.com/Ecro/harness-eval}
}
```

## License

MIT. See [LICENSE](LICENSE).
