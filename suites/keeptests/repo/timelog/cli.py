"""Command line: `python -m timelog.cli add|add-hours|list|report ...`."""

from __future__ import annotations

import argparse
import sys

from timelog import api
from timelog.duration import parse_hours
from timelog.fmt import format_duration, format_line


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="timelog")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="record time spent")
    add.add_argument("spent", help="e.g. 1:30 or 90 (minutes)")
    add.add_argument("project")
    add.add_argument("--on", help="date, 'YYYY-MM-DD' (default: today)")
    add.add_argument("--note", default="")
    legacy = sub.add_parser("add-hours", help="record time spent, in decimal hours (old form)")
    legacy.add_argument("hours", help="e.g. 1.5")
    legacy.add_argument("project")
    legacy.add_argument("--on", help="date, 'YYYY-MM-DD' (default: today)")
    legacy.add_argument("--note", default="")
    listing = sub.add_parser("list", help="show entries")
    listing.add_argument("--month", help="'YYYY-MM'")
    rep = sub.add_parser("report", help="time per project")
    rep.add_argument("--month", required=True, help="'YYYY-MM'")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "add":
            on = api.parse_date(args.on) if args.on else None
            print(api.add(args.spent, args.project, on=on, note=args.note).id)
        elif args.command == "add-hours":
            on = api.parse_date(args.on) if args.on else None
            spent = str(parse_hours(args.hours))
            print(api.add(spent, args.project, on=on, note=args.note).id)
        elif args.command == "list":
            for e in api.entries(args.month):
                print(format_line(e))
        else:
            totals = api.report(args.month)
            for project, minutes in totals.items():
                print(f"{project:<12}{format_duration(minutes):>8}")
            print(f"{'total':<12}{format_duration(sum(totals.values())):>8}")
    except (ValueError, KeyError) as exc:
        print(f"timelog: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
