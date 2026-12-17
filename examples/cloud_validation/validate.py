"""Score integrated light with external mass and contrast information withheld."""

import csv
from functools import partial

import numpy as np

from tierra_plus.evidence import fit, holdout

from . import OUTPUT
from .panel import measurement
from .support import libraries, support

LIMIT = 11.345
BANDS = ("J", "H", "Ks")


def report(grid, y, cov, order, include_holdout=True):
    result = fit(y, cov, grid.mag, grid.prior)
    w = result.posterior
    cumulative = np.cumsum(w[order])
    indices = np.searchsorted(cumulative, 0.01 * np.array([5, 50, 95]))
    m = grid.total[order[indices]]
    record = dict(
        lnZ=result.log_evidence,
        min_chi2=result.min_chi2,
        adequate=result.min_chi2 <= LIMIT,
        m05=m[0],
        m50=m[1],
        m95=m[2],
        effective_nodes=1 / (w @ w),
    )
    if grid.contrast is not None:
        record.update(zip(["dJ", "dH", "dKs"], w @ grid.contrast, strict=True))
    if include_holdout:
        pred = holdout(y, cov, grid.mag, grid.prior)
        record["predictive"] = sum(x.log_density for x in pred)
        for key, data in zip(BANDS, pred, strict=True):
            record["error_" + key] = data.error
            record["logp_" + key] = data.log_density
    return record


def write_rows(path, rows):
    fields = list(dict.fromkeys(key for r in rows for key in r))
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {k: format(x, ".12g") if isinstance(x, float) else x for k, x in row.items()}
            )


def compare(single, pair):
    delta = pair["lnZ"] - single["lnZ"]
    favoured = "binary" if delta > 0 else "single"
    passed = pair["adequate"] if delta > 0 else single["adequate"]
    return dict(
        delta=delta,
        leader=favoured if delta != 0 else "tie",
        neither=not (single["adequate"] or pair["adequate"]),
        choice=favoured if passed and delta != 0 else "inconclusive",
    )


def run(folder=OUTPUT):
    rows = []
    with (OUTPUT / "observed.csv").open() as f:
        observations = list(csv.DictReader(f))
    for norm in [False, True]:
        for factor in [1, 2]:
            for name, grid in libraries(support(factor, norm)):
                order = np.argsort(grid.total)
                evaluate = partial(report, grid, order=order)
                for obj in observations:
                    for floor in [0.0, 0.1]:
                        result = evaluate(*measurement(obj, floor))
                        rows.append(
                            dict(
                                name=obj["name"],
                                factor=factor,
                                scaled=norm,
                                floor=floor,
                                model=name,
                                **result,
                            )
                        )
    write_rows(folder / "fits.csv", rows)
    return rows


def external(rows, folder=OUTPUT):
    """Join truth only after every fit, with all settings retained."""
    with (OUTPUT / "withheld.csv").open() as f:
        refs = {r["name"]: r for r in csv.DictReader(f)}
    singles = {}
    comparisons = []
    for r in rows:
        key = {k: r[k] for k in ("name", "factor", "scaled", "floor")}
        cell = tuple(key.values())
        if r["model"] == "single":
            singles[cell] = r
            continue
        single = singles[cell]
        truth = refs[r["name"]]
        total = float(truth["total_Mjup"])
        comparisons.append(
            dict(
                **key,
                model=r["model"],
                **compare(single, r),
                single_chi2=single["min_chi2"],
                binary_chi2=r["min_chi2"],
                predictive_gain=r["predictive"] - single["predictive"],
                mae_change=np.mean(
                    [abs(r["error_" + b]) - abs(single["error_" + b]) for b in BANDS]
                ),
                m50=r["m50"],
                mass_error=r["m50"] - total,
                inside=r["m05"] <= total <= r["m95"],
                above_grid=total > 164,
                contrast_mae=np.mean([abs(r["d" + b] - abs(float(truth["d" + b]))) for b in BANDS]),
            )
        )
    write_rows(folder / "comparisons.csv", comparisons)
    return comparisons


if __name__ == "__main__":
    external(run())
