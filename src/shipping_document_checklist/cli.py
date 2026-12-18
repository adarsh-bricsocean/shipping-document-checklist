"""Command-line interface: ``doc-checklist``."""

from __future__ import annotations

import argparse
import json
import sys

from .core import SUPPORTED_CARGO_TYPES, checklist_to_dict, format_checklist_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="doc-checklist",
        description=(
            "Generate an indicative export shipping document checklist by "
            "destination country/region and cargo type."
        ),
    )
    parser.add_argument(
        "--destination",
        required=True,
        help="Destination country or region, e.g. Ghana, UAE, Germany",
    )
    parser.add_argument(
        "--cargo-type",
        default="general",
        help=(
            "Cargo type: " + ", ".join(SUPPORTED_CARGO_TYPES)
            + " (aliases such as dg, perishable, carbon-black also work). "
            "Default: general"
        ),
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.format == "json":
            print(json.dumps(checklist_to_dict(args.destination, args.cargo_type), indent=2))
        else:
            print(format_checklist_text(args.destination, args.cargo_type))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
