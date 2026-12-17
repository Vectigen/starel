"""Run two temperature estimators under shared, reproducible noise."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np

from tierra_plus.diagnostics.physical_grid import FiniteSpectralGrid

from .bobcat import BANDS, COORDS, TEMPERATURES
from .panels import LABELS, Array, Library, challenge_panels

DRAWS = 32
SIGMA = 0.05
CAP = 300
ARMS = ("clear_only", "cloud_inclusive")


@dataclass(frozen=True)
class Decision:
    arm: str
    panel: str
    draw: int
    temperature: int
    metallicity: float
    estimate: float
    lower: float
    upper: float
    score: float
    threshold: float

    @property
    def accepted(self) -> bool:
        return self.score <= self.threshold and self.upper - self.lower <= CAP

    @property
    def covered(self) -> bool:
        return self.lower <= self.temperature <= self.upper


def noise_for_draw(draw: int) -> tuple[Array, Array]:
    seed = np.random.SeedSequence([20261217, 1, draw])
    rng = np.random.Generator(np.random.PCG64(seed))
    cal, test = rng.standard_normal((2, len(COORDS), len(BANDS))) * SIGMA
    return cal, test


def fit_arms(lib: Library, bobcat: Array) -> Iterator[Decision]:
    """Keep all draws and both arms, including failures of clear validation."""
    panels = challenge_panels(lib, bobcat)
    clean = lib.panel(100, 0)
    grids = {
        name: FiniteSpectralGrid(
            lib.support(i == 1), np.array(TEMPERATURES), np.full(len(BANDS), SIGMA)
        )
        for i, name in enumerate(ARMS)
    }
    for draw in range(DRAWS):
        cal, test = noise_for_draw(draw)
        observed = np.vstack([clean + cal] + [x + test[ids] for x, ids in panels.values()])
        for arm, grid in grids.items():
            fit = grid.infer(observed)
            if not all(np.isfinite(values).all() for values in fit.values()):
                raise ArithmeticError("Nonfinite posterior")
            start = len(LABELS)
            threshold = float(np.quantile(fit["chi2"][:start], 0.90, method="higher"))
            for name, (_, ids) in panels.items():
                for k, idx in enumerate(ids, start=start):
                    yield Decision(
                        arm,
                        name,
                        draw,
                        *COORDS[idx],
                        float(fit["mean"][k]),
                        float(fit["lower"][k]),
                        float(fit["upper"][k]),
                        float(fit["chi2"][k]),
                        threshold,
                    )
                start += len(ids)
