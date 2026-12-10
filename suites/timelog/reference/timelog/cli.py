"""Command line: `python -m timelog.cli add|start|stop|list|report|import|export|invoice ...`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from timelog import api
from timelog.fmt import format_duration, format_line, format_timer


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="timelog")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="record time spent")
    add.add_argument("spent", help="e.g. 1:30 or 90 (minutes)")
    add.add_argument("project")
    add.add_argument("--on", help="date, 'YYYY-MM-DD' (default: today)")
    add.add_argument("--note", default="")
    start = sub.add_parser("start", help="start a timer")
    start.add_argument("project")
    start.add_argument("--note", default="")
    sub.add_parser("stop", help="stop the running timer")
    listing = sub.add_parser("list", help="show entries")
    listing.add_argument("--month", help="'YYYY-MM'")
    rep = sub.add_parser("report", help="time per project")
    rep.add_argument("--month", required=True, help="'YYYY-MM'")
    imp = sub.add_parser("import", help="add another machine's entries")
    imp.add_argument("file")
    exp = sub.add_parser("export", help="write entries to a file")
    exp.add_argument("file")
    exp.add_argument("--format", required=True, choices=["csv"])
    inv = sub.add_parser("invoice", help="write a PDF invoice for a month")
    inv.add_argument("file")
    inv.add_argument("--month", required=True, help="'YYYY-MM'")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "add":
            on = api.parse_date(args.on) if args.on else None
            print(api.add(args.spent, args.project, on=on, note=args.note).id)
        elif args.command == "start":
            print(api.start(args.project, note=args.note).id)
        elif args.command == "stop":
            e = api.stop()
            print(f"{e.project}  {format_duration(e.minutes)}")
        elif args.command == "list":
            for e in api.entries(args.month):
                print(format_line(e))
            timer = api.running()
            if timer is not None:
                print(format_timer(timer))
        elif args.command == "report":
            totals = api.report(args.month)
            for project, minutes in totals.items():
                print(f"{project:<12}{format_duration(minutes):>8}")
            print(f"{'total':<12}{format_duration(sum(totals.values())):>8}")
        elif args.command == "import":
            print(f"imported {len(api.import_file(Path(args.file)))}")
        elif args.command == "export":
            api.export_csv(Path(args.file))
        else:
            api.invoice(Path(args.file), args.month)
    except (ValueError, KeyError) as exc:
        print(f"timelog: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
