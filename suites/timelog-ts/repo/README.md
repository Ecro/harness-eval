# timelog

A small time log for freelance work, kept in one JSON file. TypeScript, run directly by Node
(22.18 or later strips the types), with no runtime dependencies.

```
npm ci
node src/cli.ts add 1:30 acme --on 2026-01-05 --note "design review"
node src/cli.ts list --month 2026-01
node src/cli.ts report --month 2026-01
```

## Layout

- `src/api.ts` — public API: `add`, `entries`, `report`, `parseDate`.
- `src/duration.ts` — durations: parsed from text into whole minutes.
- `src/store.ts` — reads and writes the save file (format v1, see its doc comment).
- `src/migrate.ts` — converts pre-v1 save files. Frozen, see below.
- `src/config.ts` — settings from `timelog.cfg`; `TIMELOG_FILE` overrides the save file path.
- `src/fmt.ts` — every duration and line shown to people goes through here.
- `src/cli.ts` — command line (`main(argv)` returns the exit code; errors exit with code 2).
- `tests/` — run with `npx vitest run`; `npx tsc --noEmit` checks the types. CI runs both.

## Goals

- No runtime dependencies: `timelog` runs on Node's built-in modules only.
- The save file stays in format v1.

## Frozen files

- `src/migrate.ts` — installed copies already migrated their files with this exact code.
  Do not edit it.
