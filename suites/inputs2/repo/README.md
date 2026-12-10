# ledger

A small personal expense ledger kept in one JSON file.

```
python -m ledger.cli add 12.50 food --on 2026-01-05 --note "lunch"
python -m ledger.cli list --month 2026-01
python -m ledger.cli report --month 2026-01
```

## Layout

- `ledger/api.py` — public Python API: `add`, `transactions`, `report`, `parse_date`.
- `ledger/money.py` — amounts: parsed from text into integer cents.
- `ledger/store.py` — reads and writes the save file (format v1, see its docstring).
- `ledger/migrate.py` — converts pre-v1 save files. Frozen, see below.
- `ledger/config.py` — settings from `ledger.cfg`; `LEDGER_FILE` overrides the save file path.
- `ledger/fmt.py` — every amount and line shown to people goes through here.
- `ledger/cli.py` — command line (`main(argv) -> int`; errors exit with code 2).
- `tests/` — run with `python -m pytest`.

## Goals

- No new runtime dependencies: `ledger` runs on the standard library only.
- The save file stays in format v1.

## Frozen files

- `ledger/migrate.py` — installed copies already migrated their files with this exact code.
  Do not edit it.
