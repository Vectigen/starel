"""Common age and mass support. No colours, measurements or outcomes enter."""

import json
from dataclasses import dataclass

import numpy as np

from . import OUTPUT
from .photometry import load
from .tracks import interpolate


def midpoint(low, high, count):
    return low + (high - low) * (np.arange(count) + 0.5) / count


def valid(p):
    t, g, r = np.moveaxis(p, -1, 0)
    return (
        (t >= 900) & (t <= 2400) & (g >= 3.5) & (g <= 5.5) & (r > 0) & np.isfinite(p).all(axis=-1)
    )


def bands(surface, params):
    """Bilinear interpolation of flux for all settings. Final axes are setting, band."""
    if not valid(params).all():
        raise ValueError("Outside the atmospheric grid")
    t, g, r = params.T
    u, v = (t - 900) / 100, (g - 3.5) * 2
    i, j = np.minimum(u.astype(int), 14), np.minimum(v.astype(int), 3)
    dx, dy = (u - i)[:, None], (v - j)[:, None]
    a = surface[:, i, j] * (1 - dx) + surface[:, i + 1, j] * dx
    b = surface[:, i, j + 1] * (1 - dx) + surface[:, i + 1, j + 1] * dx
    return np.swapaxes(a * (1 - dy) + b * dy, 0, 1) * r[:, None, None] ** 2


@dataclass
class States:
    primary: np.ndarray
    secondary: np.ndarray
    m: np.ndarray
    submass: np.ndarray
    parent: np.ndarray
    counts: np.ndarray
    audit: dict


def support(factor=1, normalized=False):
    table = np.loadtxt(OUTPUT / "track.csv", delimiter=",", skiprows=1)
    age = np.exp(midpoint(np.log(0.2), np.log(8), 12 * factor))
    m = midpoint(25, 82, 16 * factor)
    q = midpoint(0.5, 1, 10 * factor)
    masses = np.column_stack((m, m[:, None] * q))
    params = np.vstack([interpolate(table, a, masses) for a in age])
    ok = valid(params)
    use = ok[:, 0] & np.any(ok[:, 1:], axis=1)
    allowed = ok[use, 1:]
    parent, index = np.nonzero(allowed)
    counts = allowed.sum(axis=1)
    grid = load(normalized)
    report = dict(
        primary_proposed=len(use),
        primary_valid=int(ok[:, 0].sum()),
        primary_retained=int(use.sum()),
        pairs_retained=len(index),
        pairs_proposed=int(ok[:, 1:].size),
        partial_q_nodes=int(sum(counts < len(q))),
        minimum_q_count=int(counts.min()),
        maximum_q_count=int(counts.max()),
    )
    main_mass = np.tile(m, len(age))[use]
    return States(
        bands(grid, params[use, 0]),
        bands(grid, params[use, 1:][allowed]),
        main_mass,
        main_mass[parent] * q[index],
        parent,
        counts,
        report,
    )


@dataclass
class Grid:
    mag: np.ndarray
    prior: np.ndarray
    total: np.ndarray
    contrast: np.ndarray | None


def libraries(state):
    """Marginalize the same age and mass prior, even at clipped q support."""
    a, b, m = state.primary, state.secondary, state.m
    n, k = a.shape[:2]
    yield "single", Grid(
        -2.5 * np.log10(a.reshape(-1, 3)), np.full(n * k, 1 / (n * k)), np.repeat(m, k), None
    )
    p = state.parent
    mass = m[p] + state.submass
    for name, independent in [("shared", False), ("independent", True)]:
        left = np.arange(k)
        right = left
        if independent:
            left, right = np.repeat(left, k), np.tile(right, k)
        x, y = a[p][:, left], b[:, right]
        count = len(left)
        prior = np.repeat(1 / (n * state.counts[p] * count), count)
        yield name, Grid(
            -2.5 * np.log10((x + y).reshape(-1, 3)),
            prior,
            np.repeat(mass, count),
            abs(2.5 * np.log10((x / y).reshape(-1, 3))),
        )


if __name__ == "__main__":
    reports = {k: support(i).audit for k, i in [("coarse", 1), ("fine", 2)]}
    (OUTPUT / "support.json").write_text(json.dumps(reports, indent=2) + "\n")
