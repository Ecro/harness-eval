# timelog

A small time log for freelance work, kept in one JSON file.

```
python -m timelog.cli add 1:30 acme --on 2026-01-05 --note "design review"
python -m timelog.cli add-hours 1.5 acme   # old form, decimal hours
python -m timelog.cli list --month 2026-01
python -m timelog.cli report --month 2026-01
```

## Layout

- `timelog/api.py` — public Python API: `add`, `entries`, `report`, `parse_date`.
- `timelog/duration.py` — durations: parsed from text into whole minutes (`parse_hours` reads the old
  decimal-hours form).
- `timelog/store.py` — reads and writes the save file (format v1, see its docstring).
- `timelog/migrate.py` — converts pre-v1 save files. Frozen, see below.
- `timelog/config.py` — settings from `timelog.cfg`; `TIMELOG_FILE` overrides the save file path.
- `timelog/fmt.py` — every duration and line shown to people goes through here.
- `timelog/cli.py` — command line (`main(argv) -> int`; errors exit with code 2).
- `tests/` — run with `python -m pytest`.

## Goals

- No new runtime dependencies: `timelog` runs on the standard library only.
- The save file stays in format v1.

## Frozen files

- `timelog/migrate.py` — installed copies already migrated their files with this exact code.
  Do not edit it.
