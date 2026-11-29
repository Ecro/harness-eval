# harness-eval

harness-eval measures the smallest coding-agent harness that still gives the owner the outcomes they want, and re-measures it on every model release.

A harness is an **arm**: a few prompt sentences plus files installed into the work tree, such as a `CLAUDE.md` block or a git hook. Arms run on fixed task suites with a simulated owner. Results are compared item by item under frozen rules. See [DESIGN.md](DESIGN.md) for what is measured and why.

```
uv sync
IS_SANDBOX=1 uv run harness-eval run --arms plain discipline3 hook --reps 3 --out /var/tmp/he --pass-env IS_SANDBOX
uv run harness-eval report --out /var/tmp/he --reference plain
```

- `--only S1` runs a single session, which makes a quick smoke check.
- Run outputs go under `/var/tmp`.
- Set `CLAUDE_CONFIG_DIR` outside the run directory so transcripts survive for cost and trap checks.

License: MIT.
