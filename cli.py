"""Command line entry point for the receipt parser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from receipt import ReceiptError, format_row, load_receipts, select, totals


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="receipt",
        description="Print gas used and log counts for transaction receipts.",
    )
    parser.add_argument("path", type=Path, help="JSON file holding one or more receipts")
    parser.add_argument(
        "--failed-only",
        action="store_true",
        help="keep only receipts whose status is 0x0",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit a JSON summary instead of a table",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="print totals only",
    )
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        receipts = load_receipts(args.path)
    except FileNotFoundError:
        print(f"receipt: file not found: {args.path}", file=sys.stderr)
        return 2
    except (ReceiptError, json.JSONDecodeError) as exc:
        print(f"receipt: {exc}", file=sys.stderr)
        return 1

    rows = select(receipts, failed_only=args.failed_only)
    summary = totals(rows)

    if args.json:
        print(json.dumps(summary, sort_keys=True))
        return 0

    if not args.quiet:
        for row in rows:
            print(format_row(row))

    print(
        f"receipts={summary['count']} failed={summary['failed']} "
        f"gas={summary['gas_used']} logs={summary['logs']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
