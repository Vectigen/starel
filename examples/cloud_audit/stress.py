"""Challenge the conditional count tests under loss of reference and diffraction."""

import argparse
from pathlib import Path

import numpy as np

from tierra_plus.diagnostics.optical import conditional_tail, shape_tail

from .__main__ import ROOT, export, sha
from .probe import ARCHIVE, LEVEL, N, compare_errors, comparison, load_trials
from .pupil import response
from .receiver import BUDGET, GAIN
from .transfer import SOURCES

CONDITIONS = ("matched", "mismatch", "pupil", "pupil_mismatch", "diagonal", "bright")
CROSS = np.array([[2.0, 0.0], [0.0, 2.0], [0.0, -2.0], [-2.0, 0.0]])
LINE = np.column_stack([[-2.25, -0.75, 0.75, 2.25], np.zeros(4)])


def means(idx, offsets, pointing, scene):
    reference = scene == "reference"
    widths = (1.0, 1.0) if reference and idx in (1, 3) else (1.04, 0.96)
    budget = BUDGET * (10 if idx == 5 else 1)
    if np.array_equal(offsets, LINE):
        budget *= 2

    def component(centre):
        v = (offsets - centre[:, None, :]) / widths
        r2 = np.sum(v**2, axis=-1)
        return response(r2) if idx in (2, 3) else np.exp(-0.5 * r2)

    if scene == "blend":
        shift = np.array([0.5, 0.5]) / np.sqrt(2.0) if idx == 4 else np.array([0.5, 0.0])
        intensity = 0.75 * component(pointing - shift) + 0.25 * component(pointing + shift)
    else:
        intensity = component(pointing)
    return budget / 4 * GAIN * intensity


def evaluate(folder: Path):
    data = load_trials(folder)
    records = []
    results = {}
    for idx, condition in enumerate(CONDITIONS):
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261217, 4, idx])))
        target, calibrator = rng.normal(0, 0.15, (2, N, 2))
        refs = rng.poisson(means(idx, CROSS, calibrator, "reference"))
        results[condition] = {}
        for kind, offsets in (("cross", CROSS), ("line", LINE)):
            paths = []
            stats = {}
            for scene in SOURCES:
                targets = rng.poisson(means(idx, offsets, target, scene))
                chosen = []
                for k, (a, b) in enumerate(
                    zip(data[scene, "single"], data[scene, "mixture"], strict=True)
                ):
                    counts = targets[k]
                    ref = refs[k] if kind == "cross" else None
                    p = (
                        conditional_tail(counts, ref)
                        if kind == "cross"
                        else shape_tail(counts, GAIN)
                    )
                    selected = b if p <= LEVEL else a
                    chosen.append(selected)
                    photons = {f"target_{i}": int(c) for i, c in enumerate(counts)}
                    reference = {
                        f"ref_{i}": int(ref[i]) if ref is not None else "" for i in range(4)
                    }
                    records.append(
                        dict(
                            condition=condition,
                            method=kind,
                            panel=scene,
                            draw=a.draw,
                            temperature=a.temperature,
                            metallicity=a.metallicity,
                            **photons,
                            **reference,
                            p=p,
                            selected=selected.arm,
                        )
                    )
                paths.append(chosen)
                stats[scene] = dict(
                    triggers=sum(r.arm == "mixture" for r in chosen),
                    target_counts=float(targets.sum(axis=1).mean()),
                    reference_counts=float(refs.sum(axis=1).mean()) if kind == "cross" else 0.0,
                    **compare_errors(chosen, data[scene, "single"]),
                )
            report = comparison(*paths)
            for scene in SOURCES:
                report[scene].update(stats[scene])
            report["passes_trigger_criteria"] = (
                stats["single_star"]["triggers"] / N <= 0.02
                and stats["blend"]["triggers"] / N >= 0.8
            )
            results[condition][kind] = report
    qualifies = {
        kind: all(results[cond][kind]["passes_trigger_criteria"] for cond in CONDITIONS[:4])
        for kind in ("line", "cross")
    }
    return (
        dict(
            schema_version=1,
            inputs=dict(
                ledger_sha256=sha(folder / "decisions.csv"),
                design_sha256=sha(ROOT / "docs/receiver-stress-design.md"),
            ),
            conditions=results,
            passes_all_primary_conditions=qualifies,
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
    print(report["passes_all_primary_conditions"])


if __name__ == "__main__":
    main()
