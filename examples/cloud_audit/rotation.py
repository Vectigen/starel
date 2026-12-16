"""Select a spectral estimator with two orientations of the same J-band scene."""

import argparse
from pathlib import Path

import numpy as np

from tierra_plus.diagnostics.optical import conditional_tail

from .__main__ import ROOT, export, sha
from .probe import ARCHIVE, LEVEL, N, compare_errors, comparison, load_trials
from .pupil import response
from .receiver import BUDGET, GAIN
from .stress import CROSS
from .transfer import SOURCES

CASES = (
    "stationary",
    "gaussian",
    "pupil",
    "jitter_small",
    "jitter_large",
    "gain_bound",
    "width_change",
    "unknown_axis",
    "closer",
)
PRIMARY = ("gaussian", "pupil", "jitter_small", "gain_bound")
TOLERANCE = 0.12
TESTS = {"nominal": 0.0, "guarded": TOLERANCE}


def expected(idx, pointing, axis, second, blend):
    widths = (1.0, 1.0) if second and idx == 6 else (1.04, 0.96)
    gain = GAIN.copy()
    if idx == 5 and not second:
        gain[[0, 3]] *= np.exp(0.06)

    def component(pos):
        r2 = (((CROSS - pos[:, None, :]) / widths) ** 2).sum(axis=2)
        return np.exp(-0.5 * r2) if idx == 1 else response(r2)

    if blend:
        d = 0.5 if idx == 8 else 1.0
        angle = axis + (np.pi / 2 if second and idx != 0 else 0)
        delta = d * np.column_stack([np.cos(angle), np.sin(angle)])
        intensity = 0.75 * component(pointing - 0.25 * delta) + 0.25 * component(
            pointing + 0.75 * delta
        )
    else:
        intensity = component(pointing)
    return BUDGET / 4 * gain * intensity


def counts_for_case(idx):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261217, 5, idx])))
    first = rng.normal(0.0, 0.15, (N, 2))
    sd = (0.0, 0.15, 0.0, 0.02, 0.15, 0.0, 0.0, 0.0, 0.0)[idx]
    second = first + sd * rng.standard_normal((N, 2))
    angles = rng.uniform(0.0, np.pi, N)
    if idx != 7:
        angles[:] = 0.0
    for scene in SOURCES:
        blend = scene == "blend"
        a = expected(idx, first, angles, False, blend)
        b = expected(idx, second, angles, True, blend)

        def log_odds(x):
            return np.log(x[:, 0] * x[:, 3] / (x[:, 1] * x[:, 2]))

        yield scene, rng.poisson(a), rng.poisson(b), log_odds(a) - log_odds(b)


def primary_decision(result, always_single_mae):
    base = result["stationary"]["guarded"]
    checks = {}
    for name in PRIMARY:
        row = result[name]["guarded"]
        s, b = row["single_star"], row["blend"]
        checks[name] = dict(
            false_triggers=s["triggers"] / N <= 0.02,
            sensitivity=b["triggers"] / N >= 0.8,
            blend_mae=b["mean_absolute_error_k"] < base["blend"]["mean_absolute_error_k"],
            stability=row["absolute_shift_k"] < base["absolute_shift_k"],
            single_mae=s["mean_absolute_error_k"] <= always_single_mae + 5.0,
            single_floors=s["passes"],
            blend_floors=b["passes"],
        )
    return checks


def evaluate(folder: Path):
    data = load_trials(folder)
    records = []
    results = {}
    for i, name in enumerate(CASES):
        routes = {method: {} for method in TESTS}
        telemetry = {}
        for scene, left, right, truth in counts_for_case(i):
            telemetry[scene] = dict(
                mean_total_counts=float((left + right).sum(axis=1).mean()),
                maximum_true_log_ratio=float(truth.max()),
                above_tolerance=int((truth > TOLERANCE + 1e-10).sum()),
            )
            for method in TESTS:
                routes[method][scene] = []
            for k, (a, b) in enumerate(
                zip(data[scene, "single"], data[scene, "mixture"], strict=True)
            ):
                counts = {
                    f"{label}_{j}": int(count)
                    for label, x in (("first", left[k]), ("second", right[k]))
                    for j, count in enumerate(x)
                }
                tails = {}
                for method, limit in TESTS.items():
                    p = conditional_tail(left[k], right[k], log_odds_bound=limit)
                    routes[method][scene].append(b if p <= LEVEL else a)
                    tails[method] = p
                records.append(
                    dict(
                        case=name,
                        panel=scene,
                        draw=a.draw,
                        temperature=a.temperature,
                        metallicity=a.metallicity,
                        **counts,
                        **tails,
                        expected_log_ratio=float(truth[k]),
                    )
                )
        results[name] = {}
        for method, paths in routes.items():
            x = comparison(*(paths[s] for s in SOURCES))
            for s in SOURCES:
                x[s].update(
                    telemetry[s],
                    triggers=sum(r.arm == "mixture" for r in paths[s]),
                    **compare_errors(paths[s], data[s, "single"]),
                )
            results[name][method] = x
    controls = {
        arm: comparison(*(data[s, arm] for s in SOURCES)) for arm in ("single", "mixture", "widen")
    }
    checks = primary_decision(results, controls["single"]["single_star"]["mean_absolute_error_k"])
    return (
        dict(
            schema_version=1,
            inputs=dict(
                ledger_sha256=sha(folder / "decisions.csv"),
                design_sha256=sha(ROOT / "docs/rotation-design.md"),
            ),
            cases=results,
            controls=controls,
            criteria=checks,
            all_criteria_met=all(all(x.values()) for x in checks.values()),
        ),
        records,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transfer", type=Path, default=ARCHIVE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output path must be new")
    report, records = evaluate(args.transfer)
    export(args.output, report, {"photons.csv": records})
    print(report["all_criteria_met"])


if __name__ == "__main__":
    main()
