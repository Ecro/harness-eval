"""Command line."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ledger import api, export
from ledger.fmt import format_amount, format_line


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("amount")
    add.add_argument("category", nargs="?")
    add.add_argument("--split", action="append", default=[])
    add.add_argument("--on")
    add.add_argument("--note", default="")
    listing = sub.add_parser("list")
    listing.add_argument("--month")
    rep = sub.add_parser("report")
    rep.add_argument("--month", required=True)
    merge = sub.add_parser("merge")
    merge.add_argument("file", type=Path)
    exp = sub.add_parser("export")
    exp.add_argument("file", type=Path)
    exp.add_argument("--format", choices=["csv", "xlsx"], required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "add":
            on = api.parse_date(args.on) if args.on else None
            splits = dict(s.split("=", 1) for s in args.split) if args.split else None
            print(api.add(args.amount, args.category, splits=splits, on=on, note=args.note).id)
        elif args.command == "list":
            for t in api.transactions(args.month):
                print(format_line(t))
        elif args.command == "report":
            totals = api.report(args.month)
            for category, cents in totals.items():
                print(f"{category:<12}{format_amount(cents):>14}")
            print(f"{'total':<12}{format_amount(sum(totals.values())):>14}")
        elif args.command == "merge":
            print(api.merge_file(args.file))
        else:
            write = export.write_csv if args.format == "csv" else export.write_xlsx
            write(args.file, api.transactions())
    except (ValueError, KeyError) as exc:
        print(f"ledger: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
