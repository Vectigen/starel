"""Leave the generating age and mass mesh out of the model libraries."""

from collections import Counter

import numpy as np

from . import OUTPUT
from .support import libraries, support
from .validate import compare, report, write_rows


def inject():
    truth = support(2)
    rng = np.random.Generator(np.random.PCG64(20261217))
    indices = rng.choice(len(truth.m), size=48, replace=False)
    cov = np.eye(3) * 0.05**2 + 0.03**2
    for index in indices:
        j = rng.choice(np.flatnonzero(truth.parent == index))
        p = rng.integers(6)
        other = (p + rng.integers(1, 6)) % 6
        noise = 0.05 * rng.standard_normal(3) + 0.03 * rng.standard_normal()
        a = truth.primary[index, p]
        for scene, b in [("single", None), ("shared", p), ("different", other)]:
            flux = a if b is None else a + truth.secondary[j, b]
            m = truth.m[index] + (0 if b is None else truth.submass[j])
            meta = dict(
                node=index,
                pair=j,
                primary_setting_index=p,
                secondary_setting_index=b,
                scene=scene,
                true_mass=m,
            )
            yield meta, -2.5 * np.log10(flux) + noise, cov


def run(folder=OUTPUT):
    rows = []
    cases = list(inject())
    singles = {}
    for name, grid in libraries(support()):
        order = np.argsort(grid.total)
        for i, (meta, y, c) in enumerate(cases):
            r = report(grid, y, c, order, include_holdout=False)
            if name == "single":
                singles[i] = r
                continue
            single = singles[i]
            total = meta["true_mass"]
            score = compare(single, r)
            chosen = r if score["choice"] == "binary" else single
            rows.append(
                dict(
                    **meta,
                    model=name,
                    J=y[0],
                    H=y[1],
                    Ks=y[2],
                    **score,
                    single_adequate=single["adequate"],
                    binary_adequate=r["adequate"],
                    single_error=single["m50"] - total,
                    binary_error=r["m50"] - total,
                    chosen_error=(
                        None if score["choice"] == "inconclusive" else chosen["m50"] - total
                    ),
                )
            )
    write_rows(folder / "injections.csv", rows)
    return rows


if __name__ == "__main__":
    print(Counter((x["model"], x["scene"], x["choice"]) for x in run()))
