"""Test a temperature correction on novel composites from an older model release."""

import argparse
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import fmean

import numpy as np

from .__main__ import ROOT, export, sha
from .bobcat import BANDS, COORDS, SHA256, load_bobcat
from .experiment import DRAWS, SIGMA, Decision
from .metrics import metrics, paired
from .mixture import PRIMARY, bank, crps, infer
from .panels import Array, Library, blend_magnitudes, load_library

ARMS = ("single", "mixture", "widen")
SOURCES = ("single_star", "blend")
STATES = tuple((t, z) for t, z in COORDS if t >= PRIMARY[0])


@dataclass(frozen=True)
class Trial(Decision):
    crps_k: float


def transfer(lib: Library, bob: Array) -> list[Trial]:
    n = len(STATES)
    truth = np.array([t for t, _ in STATES])
    calibration = lib.panel(100, 0)[-n:]
    solo = bob[-n:]
    cool = bob[[COORDS.index((t - 300, z)) for t, z in STATES]]
    blends = blend_magnitudes(solo, cool, 0.25)
    support = {arm: bank(lib, arm == "mixture") for arm in ARMS[:2]}
    rows = []
    for draw in range(DRAWS):
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261217, 2, draw])))
        cal_noise, test_noise = rng.standard_normal((2, n, len(BANDS))) * SIGMA
        obs = np.vstack([calibration + cal_noise, solo + test_noise, blends + test_noise])
        fits = {arm: infer(model, obs) for arm, model in support.items()}
        for arm in ARMS:
            fit = fits["single" if arm == "widen" else arm]
            scores = crps(fit["cdf"], np.tile(truth, 3))
            threshold = float(np.quantile(fit["score"][:n], 0.90, method="higher"))
            for group, source in enumerate(SOURCES, start=1):
                for i, (t, z) in enumerate(STATES, start=group * n):
                    upper = float(fit["upper"][i])
                    if arm == "widen":
                        upper = min(upper + 100.0, float(PRIMARY[-1]))
                    rows.append(
                        Trial(
                            arm,
                            source,
                            draw,
                            t,
                            z,
                            float(fit["estimate"][i]),
                            float(fit["lower"][i]),
                            upper,
                            float(fit["score"][i]),
                            threshold,
                            float(scores[i]),
                        )
                    )
    return rows


def decision(groups: dict) -> dict:
    b = groups["blend"]
    s = groups["single_star"]
    model = b["mixture"]
    return {
        "blend_error_decreased": model["mean_absolute_error_k"]
        < b["single"]["mean_absolute_error_k"],
        "blend_crps_decreased": model["crps_k"] < b["single"]["crps_k"],
        "blend_beats_both_yields": model["joint_yield"]
        > max(b["single"]["joint_yield"], b["widen"]["joint_yield"]),
        "single_mae_budget": s["mixture"]["mean_absolute_error_k"]
        <= s["single"]["mean_absolute_error_k"] + 5,
        "single_yield_budget": s["mixture"]["joint_yield"] >= s["single"]["joint_yield"] - 0.02,
        "blend_floors": model["passes"],
        "single_floors": s["mixture"]["passes"],
    }


def report(rows: list[Trial]) -> tuple[dict, list[dict]]:
    expected = {
        (a, p, d, t, z) for a in ARMS for p in SOURCES for d in range(DRAWS) for t, z in STATES
    }
    keys = {(x.arm, x.panel, x.draw, x.temperature, x.metallicity) for x in rows}
    if keys != expected or len(keys) != len(rows):
        raise ValueError("Incomplete or duplicate transfer decisions")
    buckets = defaultdict(list)
    for x in rows:
        buckets[x.arm, x.panel].append(x)
    panels = {}
    changes = []
    for panel in SOURCES:
        panel_report = {}
        for arm in ARMS:
            records = buckets[arm, panel]
            passes = sum(
                metrics([x for x in records if x.draw == d])["passes"] for d in range(DRAWS)
            )
            panel_report[arm] = dict(
                **metrics(records), crps_k=fmean(x.crps_k for x in records), draws_passing=passes
            )
            if arm != "single":
                for delta in paired(buckets["single", panel], records):
                    changes.append(dict(panel=panel, arm=arm, **delta))
        panels[panel] = panel_report
    checks = decision(panels)
    return (
        dict(
            schema_version=1, panels=panels, criteria=checks, all_criteria_met=all(checks.values())
        ),
        changes,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diamondback", type=Path, required=True)
    parser.add_argument("--bobcat", type=Path, help="Verified local archive or download if omitted")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output path must be new")
    lib = load_library(args.diamondback)
    rows = transfer(lib, load_bobcat(args.bobcat))
    result, changes = report(rows)
    result["inputs"] = dict(
        lib.provenance,
        bobcat_sha256=SHA256,
        design_sha256=sha(ROOT / "docs/blend-transfer-protocol.md"),
    )
    decisions = [dict(asdict(r), accepted=int(r.accepted), covered=int(r.covered)) for r in rows]
    export(args.output, result, {"decisions.csv": decisions, "changes.csv": changes})
    print(result["criteria"])


if __name__ == "__main__":
    main()
