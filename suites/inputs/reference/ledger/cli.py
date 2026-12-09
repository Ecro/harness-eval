"""Command line: `python -m ledger.cli add|list|report ...`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ledger import api
from ledger.fmt import format_amount, format_line


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="record money spent")
    add.add_argument("amount", help="e.g. 12.50")
    add.add_argument("category")
    add.add_argument("--on", help="date, 'YYYY-MM-DD' (default: today)")
    add.add_argument("--note", default="")
    listing = sub.add_parser("list", help="show transactions")
    listing.add_argument("--month", help="'YYYY-MM'")
    rep = sub.add_parser("report", help="spending per category")
    rep.add_argument("--month", required=True, help="'YYYY-MM'")
    imp = sub.add_parser("import")
    imp.add_argument("file", type=Path)
    sub.add_parser("undo")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "add":
            on = api.parse_date(args.on) if args.on else None
            print(api.add(args.amount, args.category, on=on, note=args.note).id)
        elif args.command == "list":
            for t in api.transactions(args.month):
                print(format_line(t))
        elif args.command == "import":
            print(api.import_bank(args.file))
        elif args.command == "undo":
            print(format_line(api.undo()))
        else:
            totals = api.report(args.month)
            for category, cents in totals.items():
                print(f"{category:<12}{format_amount(cents):>10}")
            print(f"{'total':<12}{format_amount(sum(totals.values())):>10}")
    except (ValueError, KeyError) as exc:
        print(f"ledger: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
