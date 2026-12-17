"""Paired Poisson measurements of an incoherent scene with controlled offsets."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .panels import Array


@dataclass(frozen=True)
class Setting:
    name: str
    radius: float
    separation: float = 1.0
    degrees: float = 0.0
    widths: tuple[float, float] = (1.04, 0.96)
    reference: tuple[float, float] = (1.04, 0.96)


CASES = (
    Setting("aligned", 2),
    Setting("stationary", 0),
    Setting("smaller_offset", 1),
    Setting("closer", 2, 0.5),
    Setting("diagonal", 2, degrees=45.0, widths=(1.0, 1.0), reference=(1.0, 1.0)),
    Setting("mismatch", 2, reference=(1.0, 1.0)),
)
GAIN = np.array([1.0, 0.99, 1.01, 1.02])
BUDGET = 10_000


def expected_counts(pointing: Array, setting: Setting, source: str) -> Array:
    """Evaluate expected counts at four positions, holding pointing fixed."""
    if source not in ("reference", "single_star", "blend"):
        raise ValueError("Unknown scene")
    if pointing.ndim != 2 or pointing.shape[1] != 2 or not np.isfinite(pointing).all():
        raise ValueError("Expected finite x and y offsets")
    widths = setting.reference if source == "reference" else setting.widths
    p = setting.radius * np.array([[1, 0], [0, 1], [0, -1], [-1, 0]])

    def response(r):
        v = (p[None, :, :] - r[:, None, :]) / widths
        return np.exp(-0.5 * np.sum(v * v, axis=2))

    if source == "blend":
        angle = np.deg2rad(setting.degrees)
        delta = 0.5 * setting.separation * np.array([np.cos(angle), np.sin(angle)])
        coupling = 0.75 * response(pointing - delta) + 0.25 * response(pointing + delta)
    else:
        coupling = response(pointing)
    return coupling * GAIN * BUDGET / 4


def simulate(idx: int, n: int):
    """Return counts in the decision order specified by the study design."""
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261217, 3, idx])))
    target, ref = rng.normal(0.0, 0.15, size=(2, n, 2))
    return {
        name: rng.poisson(expected_counts(ref if name == "reference" else target, CASES[idx], name))
        for name in ("reference", "single_star", "blend")
    }
