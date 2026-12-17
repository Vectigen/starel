"""Independent recurrence for the rotation test, with no model fitting."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "results"


def recurrence(first, second):
    """Normalize successive weight ratios instead of summing log factorials."""
    a, b, c, d = first
    e, f, g, h = second
    low = max(-a, -d, -f, -g)
    high = min(b, c, e, h)
    # Move i photons into the first diagonal and out of the second.
    i = np.arange(low, high, dtype=float)
    ratios = (
        ((b - i) / (a + i + 1))
        * ((c - i) / (d + i + 1))
        * ((e - i) / (f + i + 1))
        * ((h - i) / (g + i + 1))
    )
    logs = np.r_[0.0, np.cumsum(np.log(ratios))]

    def tail(x):
        w = np.exp(x - x.max())
        return float(w[-low:].sum() / w.sum())

    return tail(logs), tail(logs + 0.12 * np.arange(len(logs)))


def recount(root: Path = ROOT):
    def data(study, file):
        with (root / study / file).open(newline="") as f:
            yield from csv.DictReader(f)

    def key(x):
        return x["panel"], x["draw"], x["temperature"], x["metallicity"]

    predictions = {(x["arm"], key(x)): x for x in data("blend-transfer", "decisions.csv")}
    cases = json.loads((root / "rotation/summary.json").read_text())["cases"]
    results = defaultdict(dict)
    worst = 0.0
    for x in data("rotation", "photons.csv"):
        first, second = ([int(x[f"{s}_{i}"]) for i in range(4)] for s in ("first", "second"))
        for method, p in zip(("nominal", "guarded"), recurrence(first, second), strict=True):
            saved = float(x[method])
            worst = max(worst, abs(p - saved))
            if abs(p - saved) > 1e-9 or (p <= 0.01) != (saved <= 0.01):
                raise ValueError("Independent photon check disagreed")
            choice = "mixture" if p <= 0.01 else "single"
            results[x["case"], method][key(x)] = predictions[choice, key(x)]
    for case, methods in cases.items():
        for method, report in methods.items():
            events = results[case, method]
            if len(events) != 2304:
                raise ValueError("Incomplete rotation trial")
            for source in ("single_star", "blend"):
                subset = [r for k, r in events.items() if k[0] == source]
                scores = report[source]
                if sum(r["arm"] == "mixture" for r in subset) != scores["triggers"]:
                    raise ValueError("Trigger count mismatch")
                mae = fmean(abs(float(r["estimate"]) - float(r["temperature"])) for r in subset)
                if abs(mae - scores["mean_absolute_error_k"]) > 1e-9:
                    raise ValueError("Temperature error mismatch")
                selected = [
                    r
                    for r in subset
                    if float(r["score"]) <= float(r["threshold"])
                    and float(r["upper"]) - float(r["lower"]) <= 300
                ]
                good = sum(
                    float(r["lower"]) <= float(r["temperature"]) <= float(r["upper"])
                    for r in selected
                )
                if (len(selected), good) != (scores["accepted"], scores["accepted_covered"]):
                    raise ValueError("Conditional coverage mismatch")
            shift = fmean(
                abs(float(r["estimate"]) - float(events["blend", d, t, z]["estimate"]))
                for (s, d, t, z), r in events.items()
                if s == "single_star"
            )
            if abs(shift - report["absolute_shift_k"]) > 1e-9:
                raise ValueError("Paired temperature shift mismatch")
    return sum(len(v) for v in results.values()), worst


if __name__ == "__main__":
    n, error = recount()
    print(f"Verified {n:,} conditional decisions. Maximum tail discrepancy {error:.3g}")
