"""Local CSV examples, reports and exact JSON replay for the Second Look checks."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.resources import files
from pathlib import Path

from starel import paired

from . import check_positions, check_timing, check_transfer
from ._common import KINDS, LIMIT
from ._html import render

_TRACKS = {
    "positions": "Compare fixed sky and detector offsets across observing blocks.",
    "timing": "Bound the lag between a fade and a pointing drift.",
    "transfer": "Count matched retrievals that lose or gain acceptance and coverage.",
}


def configure(parser: argparse.ArgumentParser) -> None:
    actions = parser.add_subparsers(dest="track", required=True)
    example = actions.add_parser("example", help="Print a simulated CSV to edit locally.")
    example.add_argument("sample", choices=tuple(_TRACKS))
    for name, help_text in _TRACKS.items():
        action = actions.add_parser(name, help=help_text, description=help_text)
        action.add_argument("csv", type=Path, help="Path to a local CSV file.")
        if name == "positions":
            action.add_argument(
                "--tolerance-mas", required=True, type=float, help="Radial prediction limit."
            )
        if name == "transfer":
            action.add_argument("--second", required=True, help="Destination panel.")
            action.add_argument("--kind", required=True, choices=KINDS, help="Evidence label.")
        output = action.add_mutually_exclusive_group()
        output.add_argument("--html", action="store_true", help="Print a standalone HTML report.")
        output.add_argument("--verify", type=Path, help="Check against the original JSON report.")


def run(args: argparse.Namespace) -> int:
    try:
        if args.track == "example":
            sample = files(__package__).joinpath(args.sample + ".csv")
            sys.stdout.write(sample.read_text(encoding="utf-8"))
            return 0
        limit = paired.LIMIT if args.track == "transfer" else LIMIT
        with args.csv.open("rb") as source:
            raw = source.read(limit + 1)
        if args.track == "positions":
            result = check_positions(raw, tolerance_mas=args.tolerance_mas)
        elif args.track == "timing":
            result = check_timing(raw)
        else:
            result = check_transfer(raw, second=args.second, kind=args.kind)
        if args.html:
            print(render(result))
            return 0
        text = json.dumps(result, indent=2, sort_keys=True, allow_nan=False)
        if args.verify is None:
            print(text)
            return 0
        with args.verify.open("rb") as original:
            expected = original.read(2 * len(text) + 4).replace(b"\r\n", b"\n")
        if expected not in (text.encode(), (text + "\n").encode()):
            print(
                "Replay differs. Check CSV bytes, version, settings and results.", file=sys.stderr
            )
            return 1
        print("Exact JSON replay matched. Calibration and interpretation require separate review.")
        return 0
    except (OSError, ValueError) as error:
        print(f"Cannot run Second Look check — {error}", file=sys.stderr)
        return 2
