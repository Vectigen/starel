"""Recount the published intervals from their original decision records."""

import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

from starel.paired import COLUMNS
from starel.second_look import check_transfer

SOURCE = Path(__file__).resolve().parents[1] / "results/blend-transfer/decisions.csv"
DIGEST = "211898dd250a6903d3ed36349a48b0bc36e57484b4b953988aa5996d469927d2"
MARGINS = {"single": (881, 477), "mixture": (826, 808), "widen": (914, 913)}


def paired_rows(raw):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    for row in csv.DictReader(io.StringIO(raw.decode())):
        writer.writerow(
            [
                row["arm"],
                row["panel"],
                row["temperature"] + "@" + row["metallicity"],
                row["draw"],
                row["temperature"],
                row["estimate"],
                row["lower"],
                row["upper"],
                row["accepted"],
            ]
        )
    return out.getvalue().encode()


def verify():
    """Compare every matrix cell with intersections of the recorded outcome sets."""
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected source digest")
    report = check_transfer(paired_rows(raw), second="blend", kind="simulation")
    groups = defaultdict(set)
    for row in csv.DictReader(io.StringIO(raw.decode())):
        value = "covered" if int(row["covered"]) else "missed"
        if not int(row["accepted"]):
            value = "rejected"
        key = (row["temperature"], row["metallicity"], row["draw"])
        groups[row["arm"], row["panel"], value].add(key)

    if set(report["cases"]) != set(MARGINS):
        raise ValueError("Unexpected methods")
    for arm, result in report["cases"].items():
        if result["states"] != 36 or result["draws_per_state"] != 32:
            raise ValueError(f"Changed design for {arm}")
        if (result["first_successes"], result["second_successes"]) != MARGINS[arm]:
            raise ValueError(f"Published margins differ for {arm}")
        for source in ("covered", "missed", "rejected"):
            for target in ("covered", "missed", "rejected"):
                a = groups[arm, "single_star", source]
                b = groups[arm, "blend", target]
                if len(a & b) != result["transitions"][source][target]:
                    raise ValueError(f"Transition mismatch for {arm} {source} to {target}")
        before = groups[arm, "single_star", "covered"]
        after = groups[arm, "blend", "covered"]
        for field, changed in [
            ("states_with_loss", before - after),
            ("states_with_gain", after - before),
        ]:
            if result[field] != len({pair[:2] for pair in changed}):
                raise ValueError(f"State count differs for {arm} {field}")
    return report


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
