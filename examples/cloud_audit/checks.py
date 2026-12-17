"""Independent scalar likelihood and blinded coordinate checks."""

from __future__ import annotations

import math
from itertools import accumulate

import numpy as np

from .bobcat import COORDS, TEMPERATURES
from .experiment import ARMS, DRAWS, SIGMA, Decision, noise_for_draw
from .panels import CLOUDS, Array, Library, challenge_panels


def direct_fit(support: Array, observation: Array):
    """Enumerate residuals in magnitude space with scalar summation."""
    scores = []
    for templates in support:
        level = []
        for model in templates:
            residual = [float(a - b) for a, b in zip(observation, model, strict=True)]
            offset = math.fsum(residual) / len(residual)
            level.append(math.fsum(((x - offset) / SIGMA) ** 2 for x in residual))
        scores.append(level)
    low = min(map(min, scores))
    weights = [math.fsum(math.exp((low - q) / 2) for q in group) for group in scores]
    total = math.fsum(weights)
    mean = math.fsum(t * w for t, w in zip(TEMPERATURES, weights, strict=True)) / total

    def percentile(p: float):
        return next(
            t for t, w in zip(TEMPERATURES, accumulate(weights), strict=True) if w >= p * total
        )

    return mean, percentile(0.05), percentile(0.95), low


def validate_ledger(rows: list[Decision]):
    """Refuse omissions, extra draws and divergent thresholds within an arm."""
    panels = ["clear", "bobcat", *(f"cloud_{c}" for c in CLOUDS[1:]), "blend"]
    expected = {
        (arm, panel, i, t, z)
        for arm in ARMS
        for panel in panels
        for i in range(DRAWS)
        for t, z in COORDS
        if panel != "blend" or t >= 1200
    }
    thresholds = {}
    for r in rows:
        key = (r.arm, r.panel, r.draw, r.temperature, r.metallicity)
        if key not in expected:
            raise ValueError("Unexpected or repeated decision")
        expected.remove(key)
        if thresholds.setdefault((r.draw, r.arm), r.threshold) != r.threshold:
            raise ValueError("Threshold mismatch")
        if not all(map(math.isfinite, (r.estimate, r.lower, r.upper, r.score, r.threshold))):
            raise ValueError("Nonfinite decision")
        if r.lower not in TEMPERATURES or r.upper not in TEMPERATURES or r.upper < r.lower:
            raise ValueError("Invalid temperature interval")
    if expected:
        raise ValueError("Incomplete decision ledger")


def verify_examples(lib: Library, bobcat: Array, rows: list[Decision]) -> int:
    """Cross-check one preselected state per arm and panel in draw zero."""
    validate_ledger(rows)
    panels = challenge_panels(lib, bobcat)
    _, noise = noise_for_draw(0)
    count = 0
    for r in rows:
        if (r.draw, r.temperature, r.metallicity) != (0, 1600, 0.0):
            continue
        coord = COORDS.index((1600, 0.0))
        x, ids = panels[r.panel]
        example = x[list(ids).index(coord)] + noise[coord]
        expected = direct_fit(lib.support(r.arm == ARMS[1]), example)
        np.testing.assert_allclose(
            [r.estimate, r.lower, r.upper, r.score], expected, rtol=1e-10, atol=1e-8
        )
        count += 1
    return count
