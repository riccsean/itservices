"""Command-line interface for the IT Service Desk Triage Assistant."""

from __future__ import annotations

import argparse
import json
import sys

from triage.engine import triage_ticket_ai, triage_ticket_rules


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="IT Service Desk Triage Assistant — classify support tickets.",
    )

    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "-t", "--ticket",
        type=str,
        help="Ticket text provided directly as a string.",
    )
    input_group.add_argument(
        "-f", "--file",
        type=str,
        help="Path to a file containing the ticket text.",
    )

    parser.add_argument(
        "--mode",
        choices=["ai", "rules"],
        default="rules",
        help="Classification mode: 'ai' uses the Anthropic API, 'rules' uses keyword heuristics (default: rules).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="claude-sonnet-4-5-20250929",
        help="Model to use for AI mode (default: claude-sonnet-4-5-20250929).",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print the JSON output.",
    )

    args = parser.parse_args(argv)

    # Determine ticket text.
    if args.ticket:
        ticket_text = args.ticket
    elif args.file:
        try:
            with open(args.file) as fh:
                ticket_text = fh.read()
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            sys.exit(1)
    else:
        # Read from stdin.
        if sys.stdin.isatty():
            print("Enter ticket text (Ctrl+D to finish):", file=sys.stderr)
        ticket_text = sys.stdin.read()

    if not ticket_text.strip():
        print("Error: no ticket text provided.", file=sys.stderr)
        sys.exit(1)

    # Classify.
    if args.mode == "ai":
        result = triage_ticket_ai(ticket_text, model=args.model)
    else:
        result = triage_ticket_rules(ticket_text)

    # Output.
    indent = 2 if args.pretty else None
    print(json.dumps(result, indent=indent, ensure_ascii=False))


if __name__ == "__main__":
    main()
