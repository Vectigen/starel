"""Check surface fluxes and vary the allowed common brightness error."""

import argparse
from itertools import chain
from pathlib import Path

import numpy as np
from scipy.constants import Stefan_Boltzmann
from scipy.integrate import quad
from scipy.special import ndtr

from examples.cloud_audit.__main__ import ROOT, sha

from .coeval import PANELS, STATES, grid, infer, inject, likelihood
from .rules import export, table
from .species_grid import HASHES, REVISION, setup
from .transfer import CLOUDS, DIAMOND, clear, cloud_free, cloudy

WIDTHS = (1, 3, 5, 10, 20, 30, 50)


def surface(raw):
    groups = {c: [] for c in (0, *CLOUDS)}
    rows = []
    members = {}
    for c, t, g, wl, f in chain(
        cloud_free(raw / "clear", members), cloudy(raw / "sonora-diamondback.tgz")
    ):
        r = np.trapezoid(f, x=wl) / (Stefan_Boltzmann * t**4)
        groups[c].append(r)
        rows.append((c, t, g, r))
    if len({row[:3] for row in rows}) != 480:
        raise ValueError("Missing or repeated surface spectrum")
    tests = {}
    for c, v in groups.items():
        x = np.array(v)
        if not np.isfinite(x).all() or len(x) != 80:
            raise ValueError("Invalid surface flux")
        tests[str(c)] = dict(
            low=float(min(x)),
            high=float(max(x)),
            median=float(np.median(x)),
            outside=int(((x < 0.9) | (x > 1.1)).sum()),
        )
    return tests, table(("fsed", "temperature", "logg", "flux_over_sigma_t4"), rows), members


def reference(y, err, model, width):
    """Integrate the original flux likelihood and normalized prior directly."""
    center = (np.sum(model * y / err**2) + width**-2) / (np.sum((model / err) ** 2) + width**-2)
    spread = 1 / np.sqrt(np.sum((model / err) ** 2) + width**-2)

    def ln(a):
        return -0.5 * (np.sum(((y - a * model) / err) ** 2) + ((a - 1) / width) ** 2)

    top = ln(center)
    # Split the sharply concentrated integrand near its peak.
    lo = max(0.0, center - 10 * spread)
    hi = center + 10 * spread
    bounds = [0.0, lo, center, hi, np.inf]
    area = sum(
        quad(lambda a: np.exp(ln(a) - top), a, b, epsabs=1e-13)[0]
        for a, b in zip(bounds[:-1], bounds[1:], strict=True)
        if b > a
    )
    return top + np.log(area / (np.sqrt(2 * np.pi) * width * ndtr(1 / width)))


def check(y, err, bank, width):
    gaps = []
    for i in [0, len(y) // 2 - 1, len(y) // 2, len(y) - 1]:
        for models in bank:
            ll = likelihood(y[i : i + 1], err[i : i + 1], models, True, width)[0]
            j = ll.argmax()
            gaps.append(abs(ll[j] - reference(y[i], err[i], models[j], width)))
    if not np.isfinite(gaps).all() or max(gaps) > 1e-6:
        raise ValueError(gaps)
    return dict(count=len(gaps), max_log_error=float(max(gaps)))


def study(t, bank, y, err, truth, width):
    d, (p0, p1), _ = infer(t, bank, y, err, True, width)
    labels = np.tile(truth[:, 0], 64)
    m0 = p0 @ t
    m1 = p1 @ t
    est = dict(
        single=m0,
        select50=np.where(d > 0, m1, m0),
        average50=m0 + (m1 - m0) * np.exp(-np.logaddexp(0.0, -d)),
    )
    q = np.tile(np.array(STATES)[:, 2], 32)
    n = len(q)
    out = {}
    gaps = []
    records = []
    for j, panel in enumerate(PANELS):
        k = slice(j * n, (j + 1) * n)
        pick = d[k] > 0
        mae = {a: float(np.abs(v[k] - labels[k]).mean()) for a, v in est.items()}
        out[panel] = dict(
            n=n,
            selected=int(pick.sum()),
            fraction=float(pick.mean()),
            by_ratio={str(r): int(pick[q == r].sum()) for r in np.unique(q)},
            mae_k=mae,
        )
        gaps.append(mae["select50"] - mae["single"])
        for i in range(n):
            draw, state = divmod(i, len(STATES))
            u = j * n + i
            records.append(
                (
                    round(width * 100),
                    panel,
                    f"s{state:02}",
                    draw,
                    labels[u],
                    d[u],
                    m0[u],
                    m1[u],
                    est["select50"][u],
                    est["average50"][u],
                )
            )
    a, b = gaps
    out["crossing"] = a / (a - b) if a != b and a * b <= 0 else None
    return out, records


def run(folder):
    tests, fluxes, members = surface(folder / "raw")
    print(tests, flush=True)
    fits = setup(folder)
    temp, _, y, err = inject(fits[1])
    t, bank, checks = grid(fits, 2, y, err)
    results = {}
    quadrature = {}
    records = []
    for percent in WIDTHS:
        width = percent / 100.0
        quadrature[str(percent)] = check(y, err, bank, width)
        out, rows = study(t, bank, y, err, temp, width)
        results[str(percent)] = out
        print(percent, out["single_star"]["selected"], out["blend"]["by_ratio"], flush=True)
        records.extend(rows)
    header = (
        "percent",
        "panel",
        "state",
        "draw",
        "truth",
        "log_bf_binary_over_single",
        "single",
        "binary",
        "select50",
        "average50",
    )
    summary = dict(
        results=results,
        quadrature=quadrature,
        surface=tests,
        checks=checks,
        inputs=dict(HASHES, cloudy=DIAMOND, clear_directory=clear.DIGEST, clear_members=members),
        species_revision=REVISION,
        design=sha(ROOT / "docs/evidence-scale-sensitivity.md"),
    )
    return summary, {"spectra.csv.gz": fluxes, "predictions.csv.gz": table(header, records)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    export(args.output, *run(args.folder))
