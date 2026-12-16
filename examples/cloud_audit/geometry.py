"""Find the most confusable temperature alternatives on the finite grid."""

import numpy as np

from tierra_plus.diagnostics.selective import best_pair_coverage, whiten_colours

from .bobcat import BANDS
from .experiment import CAP, SIGMA
from .panels import Array, Library


def instrument_covariance(shared_sigma: float) -> Array:
    family = np.repeat([0, 1, 2], [6, 4, 4])
    return np.eye(len(BANDS)) * SIGMA**2 + (family[:, None] == family[None, :]) * shared_sigma**2


def nearest(contrasts: Array, temperatures: Array, cap: float):
    """Evaluate every eligible pair without an n x n x bands allocation."""
    if len(contrasts) != len(temperatures) or cap < 0 or not np.isfinite(cap):
        raise ValueError("Invalid distance problem")
    for i, base in enumerate(contrasts):
        ids = np.flatnonzero(abs(temperatures - temperatures[i]) > cap)
        if len(ids) == 0:
            raise ValueError("No disjoint temperature alternative")
        diff = contrasts[ids] - base
        sq = np.einsum("ij,ij->i", diff, diff)
        j = int(np.argmin(sq))
        yield i, int(ids[j]), float(np.sqrt(sq[j]))


def geometry(lib: Library) -> tuple[list[dict], list[dict]]:
    temps = np.array([c[0] for c in lib.coordinates], dtype=float)
    rows = []
    summary = []
    for sigma in (0.0, 0.03):
        x = whiten_colours(lib.magnitudes, instrument_covariance(sigma))
        pairs = []
        for i, j, d in nearest(x, temps, CAP):
            a, b = lib.coordinates[i], lib.coordinates[j]
            pairs.append(
                dict(
                    shared_sigma=sigma,
                    temperature=a[0],
                    gravity=a[1],
                    metallicity=a[2],
                    fsed=a[3],
                    alternate_temperature=b[0],
                    alternate_gravity=b[1],
                    alternate_metallicity=b[2],
                    alternate_fsed=b[3],
                    distance=d,
                    best_coverage_at_70=best_pair_coverage(d, 0.70),
                )
            )
        rows.extend(pairs)
        summary.append(
            dict(
                shared_sigma=sigma,
                states=len(pairs),
                directed_states_below_floor=sum(p["best_coverage_at_70"] < 0.85 for p in pairs),
                hardest=min(pairs, key=lambda p: p["distance"]),
            )
        )
    return summary, rows
