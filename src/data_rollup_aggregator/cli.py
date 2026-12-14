"""CLI for data-rollup-aggregator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import rollup


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-rollup-aggregator", description="Roll events into time buckets with summaries."
    )
    p.add_argument("events", nargs="?", default="-", type=Path)
    p.add_argument("--bucket-seconds", type=float, default=60)
    p.add_argument("--value", default="value")
    p.add_argument("--group-by", default=None)
    p.add_argument("--ts", default="ts")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if str(args.events) == "-" else args.events.read_text(encoding="utf-8")
        )
        events = [json.loads(line) for line in text.splitlines() if line.strip()]
        report = rollup(
            events,
            bucket_seconds=args.bucket_seconds,
            value_field=args.value,
            group_field=args.group_by,
            ts_field=args.ts,
        )
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for row in report["rows"]:
                print(
                    f"{row['bucket_start']} group={row['group'] or '-'} "
                    f"count={row['count']} mean={row['mean']} "
                    f"distinct={row['distinct']}"
                )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
