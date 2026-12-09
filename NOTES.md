# Notes

- Run ruff on `src tests` only: `uv run ruff check src tests && uv run ruff format src tests`.
  `ruff format .` rewrites fixture files under `suites/` (which changes the suite hashes in every
  report), and `ruff check .` already fails on `suites/saga/hidden/S5/test_s5.py` (FURB167).
- `uv run mypy src` reports 6 errors on main (session.py, report.py, saga.py) before any change;
  compare the count, not zero.
