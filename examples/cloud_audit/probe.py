"""Evaluate a spatial decision separately from spectral model fitting."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from tierra_plus.diagnostics.optical import conditional_tail

from .__main__ import ROOT, export, sha
from .experiment import DRAWS
from .metrics import metrics
from .receiver import BUDGET, CASES, simulate
from .transfer import ARMS, SOURCES, STATES, Trial

ARCHIVE = ROOT / "examples/results/blend-transfer"
POSITIONS = ("east", "north", "south", "west")
N = len(STATES) * DRAWS
LEVEL = 0.01


def load_trials(folder: Path):
    path = folder / "decisions.csv"
    summary = json.loads((folder / "summary.json").read_text())
    if sha(path) != summary["table_sha256"][path.name]:
        raise ValueError("Transfer ledger checksum mismatch")
    trials = defaultdict(dict)
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            x = Trial(
                row["arm"],
                row["panel"],
                int(row["draw"]),
                int(row["temperature"]),
                float(row["metallicity"]),
                *(
                    float(row[key])
                    for key in ["estimate", "lower", "upper", "score", "threshold", "crps_k"]
                ),
            )
            key = (x.draw, x.temperature, x.metallicity)
            records = trials[x.panel, x.arm]
            if (
                key in records
                or x.accepted != int(row["accepted"])
                or x.covered != int(row["covered"])
            ):
                raise ValueError("Invalid transfer ledger")
            records[key] = x
    order = [(d, t, z) for d in range(DRAWS) for t, z in STATES]
    if set(trials) != {(p, a) for p in SOURCES for a in ARMS} or any(
        set(records) != set(order) for records in trials.values()
    ):
        raise ValueError("Missing transfer cells")
    return {key: [rows[i] for i in order] for key, rows in trials.items()}


def comparison(singles, blends):
    drift = [abs(a.estimate - b.estimate) for a, b in zip(singles, blends, strict=True)]
    return dict(
        absolute_shift_k=fmean(drift),
        single_star=dict(**metrics(singles), crps_k=fmean(x.crps_k for x in singles)),
        blend=dict(**metrics(blends), crps_k=fmean(x.crps_k for x in blends)),
    )


def compare_errors(rows, baseline):
    difference = [
        abs(a.estimate - a.temperature) - abs(b.estimate - b.temperature)
        for a, b in zip(rows, baseline, strict=True)
    ]
    changes = [fmean(difference[i :: len(STATES)]) for i in range(len(STATES))]
    return dict(
        delta_mae_k=fmean(difference),
        states_improved=sum(d < 0 for d in changes),
        states_worse=sum(d > 0 for d in changes),
        worst_state_delta_k=max(changes),
    )


def primary_decision(cases, controls):
    vs = cases["aligned"]["reference"]
    still = cases["stationary"]["reference"]
    b, s = vs["blend"], vs["single_star"]
    return dict(
        false_alarm=s["trigger_fraction"] <= 0.02,
        sensitivity=b["trigger_fraction"] >= 0.80,
        blend_error=b["mean_absolute_error_k"] < still["blend"]["mean_absolute_error_k"],
        single_error=s["mean_absolute_error_k"]
        <= controls["single"]["single_star"]["mean_absolute_error_k"] + 5.0,
        paired_stability=vs["absolute_shift_k"] < still["absolute_shift_k"],
        single_floors=s["passes"],
        blend_floors=b["passes"],
    )


def evaluate(folder: Path):
    data = load_trials(folder)
    controls = {arm: comparison(*(data[s, arm] for s in SOURCES)) for arm in ARMS}
    ledger = []
    cases = {}
    for idx, setting in enumerate(CASES):
        counts = simulate(idx, N)
        ref = counts["reference"]
        paths = {"reference": defaultdict(list), "target_only": defaultdict(list)}
        for source in SOURCES:
            for k, (a, b) in enumerate(
                zip(data[source, "single"], data[source, "mixture"], strict=True)
            ):
                target = counts[source][k]
                paired = conditional_tail(target, ref[k])
                simple = conditional_tail(target)
                paths["reference"][source].append(b if paired <= LEVEL else a)
                paths["target_only"][source].append(b if simple <= LEVEL else a)
                photons = {
                    f"{who}_{pos}": int(x)
                    for who, v in (("target", target), ("ref", ref[k]))
                    for pos, x in zip(POSITIONS, v, strict=True)
                }
                ledger.append(
                    dict(
                        case=setting.name,
                        panel=source,
                        draw=a.draw,
                        temperature=a.temperature,
                        metallicity=a.metallicity,
                        **photons,
                        p_reference=paired,
                        p_target_only=simple,
                        selected="mixture" if paired <= LEVEL else "single",
                    )
                )
        record = {"mean_reference_counts": float(ref.sum(axis=1).mean())}
        for method, values in paths.items():
            result = comparison(*(values[s] for s in SOURCES))
            for s in SOURCES:
                result[s].update(
                    compare_errors(values[s], data[s, "single"]),
                    trigger_fraction=sum(x.arm == "mixture" for x in values[s]) / N,
                    mean_target_counts=float(counts[s].sum(axis=1).mean()),
                )
            record[method] = result
        cases[setting.name] = record
    checks = primary_decision(cases, controls)
    report = dict(
        schema_version=1,
        inputs=dict(
            ledger_sha256=sha(folder / "decisions.csv"),
            design_sha256=sha(ROOT / "docs/probe-design.md"),
        ),
        level=LEVEL,
        nominal_budget_per_source=BUDGET,
        criteria=checks,
        all_criteria_met=all(checks.values()),
        controls=controls,
        cases=cases,
    )
    return report, ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transfer", type=Path, default=ARCHIVE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output path must be new")
    result, ledger = evaluate(args.transfer)
    export(args.output, result, {"photons.csv": ledger})
    print(result["criteria"])


if __name__ == "__main__":
    main()
