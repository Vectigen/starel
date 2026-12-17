"""Export the complete fixed cross-grid audit to a fresh directory."""

import argparse
import csv
import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from .bobcat import BANDS, SHA256, load_bobcat
from .checks import verify_examples
from .experiment import ARMS, DRAWS, fit_arms
from .geometry import geometry
from .metrics import summarize
from .panels import load_library

ROOT = Path(__file__).resolve().parents[2]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(output: Path, report: dict, tables: dict[str, list[dict]]):
    output.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for name, table in tables.items():
        path = output / name
        with path.open("x", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
        hashes[name] = sha(path)
    (output / "summary.json").write_text(
        json.dumps(dict(report, table_sha256=hashes), indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diamondback", required=True, type=Path, help="Prepared grid directory")
    parser.add_argument(
        "--bobcat", type=Path, help="Pinned archive. Download from Zenodo if omitted"
    )
    parser.add_argument("--output", required=True, type=Path, help="New output directory")
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output path must be new")
    lib = load_library(args.diamondback)
    bobcat = load_bobcat(args.bobcat)
    rows = list(fit_arms(lib, bobcat))
    checks = verify_examples(lib, bobcat, rows)
    panels, changes = summarize(rows)
    limits, pairs = geometry(lib)
    inputs = dict(
        lib.provenance,
        bobcat_sha256=SHA256,
        design_sha256=sha(ROOT / "docs/cross-grid-protocol.md"),
    )
    report = dict(
        schema_version=1,
        scope="Synthetic photometry. Shared Sonora model heritage.",
        inputs=inputs,
        bands=BANDS,
        arms=ARMS,
        draws=DRAWS,
        scalar_checks=checks,
        panels=panels,
        geometry=limits,
    )
    decisions = [dict(asdict(r), accepted=int(r.accepted), covered=int(r.covered)) for r in rows]
    export(
        args.output,
        report,
        {"decisions.csv": decisions, "changes.csv": changes, "alternatives.csv": pairs},
    )
    print(f"Exported {len(rows)} decisions, {checks} scalar checks and {len(pairs)} pair tests")
    for name in ("clear", "cloudy", "bobcat", "blend"):
        print(name, panels[name]["paired"])


if __name__ == "__main__":
    main()
