from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

from .core import analyze, handoff, markdown, validate_draft


def load(path: str):
    with Path(path).open(encoding="utf-8") as file:
        # Keep JSON numbers exact; float would merge prices that differ past ~15 digits.
        return json.load(file, parse_float=Decimal)


def dump(value):
    print(json.dumps(value, indent=2, ensure_ascii=False))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Evidence-first integration triage lab (offline).")
    sub = parser.add_subparsers(dest="command", required=True)
    analysis = sub.add_parser("analyze")
    analysis.add_argument("case")
    analysis.add_argument("--format", choices=("json", "markdown"), default="json")
    prompt = sub.add_parser("handoff")
    prompt.add_argument("case")
    validate = sub.add_parser("validate")
    validate.add_argument("case")
    validate.add_argument("draft")
    args = parser.parse_args(argv)
    try:
        report = analyze(load(args.case))
        if args.command == "analyze":
            if args.format == "markdown":
                print(markdown(report), end="")
            else:
                dump(report)
        elif args.command == "handoff":
            dump(handoff(report))
        elif args.command == "validate":
            errors = validate_draft(report, load(args.draft))
            dump({"valid": not errors, "errors": errors})
            return 1 if errors else 0
    except (OSError, ValueError, TypeError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
