"""Rebuild public comparisons without network or raw spectra. Check every result field."""

import csv
import json
import math
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np

from . import OUTPUT
from .controls import run as inject
from .support import support
from .validate import external, run


def audit(actual, reference):
    with actual.open() as f, reference.open() as g:
        for line, (left, right) in enumerate(zip(csv.reader(f), csv.reader(g), strict=True), 1):
            for a, b in zip(left, right, strict=True):
                if a == b:
                    continue
                try:
                    if math.isclose(float(a), float(b), rel_tol=1e-8, abs_tol=1e-9):
                        continue
                except ValueError:
                    pass
                raise ValueError(f"{actual.name} line {line}: {a} != {b}")


def summary(comparisons, controls):
    results = {}
    coarse = {
        (r["name"], r["scaled"], r["floor"], r["model"]): r for r in comparisons if r["factor"] == 1
    }
    for cloud in ["shared", "independent"]:
        for scaled in [False, True]:
            for floor in [0.0, 0.1]:
                a = [
                    r
                    for r in comparisons
                    if (r["model"], r["scaled"], r["floor"], r["factor"])
                    == (cloud, scaled, floor, 2)
                ]
                b = [coarse[r["name"], scaled, floor, cloud] for r in a]
                key = f"{cloud}/{'scaled' if scaled else 'raw'}/{floor:.1f}"
                results[key] = {
                    "choice": dict(Counter(r["choice"] for r in a)),
                    "inside_mass_interval": sum(int(r["inside"]) for r in a),
                    "grid_choice_changes": sum(
                        x["choice"] != y["choice"] for x, y in zip(a, b, strict=True)
                    ),
                    "max_abs_log_ratio_change": float(
                        max(abs(x["delta"] - y["delta"]) for x, y in zip(a, b, strict=True))
                    ),
                    "better_log_prediction": sum(int(r["predictive_gain"] > 0) for r in a),
                    "better_omitted_mae": sum(int(r["mae_change"] < 0) for r in a),
                    "median_abs_mass_error": float(np.median([abs(r["mass_error"]) for r in a])),
                    "median_contrast_mae": float(np.median([r["contrast_mae"] for r in a])),
                }
    transitions = {}
    for scene in ("single", "shared", "different"):
        a, b = [
            {x["node"]: x["choice"] for x in controls if x["scene"] == scene and x["model"] == m}
            for m in ["shared", "independent"]
        ]
        if a.keys() != b.keys() or len(a) != 48:
            raise ValueError("Controls lost pairing")
        transitions[scene] = dict(Counter(f"{a[i]} to {b[i]}" for i in a))
    return dict(fine=results, shared_to_independent=transitions)


def replay():
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)
        cases = external(run(dest), dest)
        controls = inject(dest)
        for file in ["fits.csv", "comparisons.csv", "injections.csv"]:
            audit(dest / file, OUTPUT / file)
        grids = {k: support(i).audit for k, i in [("coarse", 1), ("fine", 2)]}
        if grids != json.loads((OUTPUT / "support.json").read_text()):
            raise ValueError("Grid mismatch")
        return summary(cases, controls)


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
