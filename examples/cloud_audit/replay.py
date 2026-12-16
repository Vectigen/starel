"""Replay the published synthetic studies without modifying their records."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory

from .__main__ import ROOT, sha
from .bobcat import SIZE, URL
from .recount import recount

STUDIES = {
    "cross-grid": "",
    "blend-transfer": ".transfer",
    "optical-probe": ".probe",
    "receiver-stress": ".stress",
    "rotation": ".rotation",
}
REFERENCE = ROOT / "examples/results"


def checked_summary(folder: Path):
    result = json.loads((folder / "summary.json").read_text())
    for file, digest in result["table_sha256"].items():
        if Path(file).name != file or sha(folder / file) != digest:
            raise ValueError(f"Table checksum failed for {folder.name}/{file}")
    return result


def compare(expected, actual, path="result"):
    if type(actual) is not type(expected):
        raise ValueError(f"Type mismatch at {path}")
    if isinstance(expected, dict):
        if set(expected) != set(actual):
            raise ValueError(f"Keys changed at {path}")
        for name in expected:
            compare(expected[name], actual[name], f"{path}.{name}")
    elif isinstance(expected, list):
        for i, (a, b) in enumerate(zip(expected, actual, strict=True)):
            compare(a, b, f"{path}[{i}]")
    elif isinstance(expected, float):
        if not math.isclose(expected, actual, abs_tol=1e-8, rel_tol=1e-9):
            raise ValueError(f"Numerical mismatch at {path}")
    elif expected != actual:
        raise ValueError(f"Mismatch at {path}")


def compare_table(left: Path, right: Path):
    with left.open(newline="") as a, right.open(newline="") as b:
        for i, (x, y) in enumerate(zip(csv.reader(a), csv.reader(b), strict=True)):
            if x == y:
                continue
            for p, q in zip(x, y, strict=True):
                if p == q:
                    continue
                if i == 0 or p.isdecimal() or q.isdecimal():
                    raise ValueError(f"Discrete mismatch in {left} on line {i+1}")
                compare(float(p), float(q), f"{left.name}:{i+1}")


def check(folder: Path):
    ref = REFERENCE / folder.name
    expected, actual = checked_summary(ref), checked_summary(folder)
    for name in expected.pop("table_sha256"):
        compare_table(ref / name, folder / name)
    actual.pop("table_sha256")
    # A recomputed input ledger can differ in the last binary digits. It is
    # compared row-by-row before checking downstream receiver summaries.
    if "ledger_sha256" in expected["inputs"]:
        for summary, base in ((expected, ref.parent), (actual, folder.parent)):
            if summary["inputs"].pop("ledger_sha256") != sha(base / "blend-transfer/decisions.csv"):
                raise ValueError("Incorrect upstream hash")
    compare(expected, actual, folder.name)


def command(*args):
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
        PYTHONHASHSEED="0",
    )
    subprocess.run([sys.executable, *args], env=env, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archives",
        type=Path,
        help="Offline folder containing photometry.zip and evolution_and_photometery.tar.gz",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Download the two grids and recompute the five studies.",
    )
    args = parser.parse_args()
    for study in STUDIES:
        checked_summary(REFERENCE / study)
    n, error = recount()
    print(
        f"Verified all table hashes and {n:,} decisions. Worst p discrepancy {error:.3g}",
        flush=True,
    )
    if not args.full and args.archives is None:
        return
    with TemporaryDirectory(prefix="tierra-replay-") as wd:
        path = Path(wd)
        grid = path / "grid"
        if args.archives is not None:
            source = args.archives.resolve()
            bobcat = source / "evolution_and_photometery.tar.gz"
            inputs = ["--archive", source / "photometry.zip"]
        else:
            inputs = []
            bobcat = path / "bobcat.tar.gz"
            with urllib.request.urlopen(URL, timeout=30) as stream:
                bobcat.write_bytes(stream.read(SIZE + 1))
        command("-m", "scripts.prepare_sonora_photometry", "--output", grid, *inputs)
        for study, suffix in STUDIES.items():
            target = path / study
            if study in ("cross-grid", "blend-transfer"):
                inputs = ["--diamondback", grid, "--bobcat", bobcat]
            else:
                inputs = ["--transfer", path / "blend-transfer"]
            command("-m", "examples.cloud_audit" + suffix, *inputs, "--output", target)
            check(target)
            print(f"Verified {study} tables and summary", flush=True)
        recount(path)
        print("Independent conditional decisions agree with the regenerated observations.")


if __name__ == "__main__":
    main()
