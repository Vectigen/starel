"""Identifiability diagnostics for finite Gaussian experiments."""

from __future__ import annotations

from math import erfc, isfinite, sqrt

import numpy as np
from numpy.typing import ArrayLike, NDArray


def whiten_colours(magnitudes: ArrayLike, covariance: ArrayLike) -> NDArray[np.float64]:
    """Remove a free grey offset after whitening, returning n_band - 1 contrasts.

    Euclidean distance here equals the generalized least-squares distance
    after fitting a common additive magnitude difference. A single positive
    definite covariance must describe all candidates.
    """
    x = np.asarray(magnitudes, dtype=np.float64)
    cov = np.asarray(covariance, dtype=np.float64)
    if x.ndim != 2 or len(x) < 1 or x.shape[1] < 2 or not np.isfinite(x).all():
        raise ValueError("Expected a finite matrix with at least two bands")
    bands = x.shape[1]
    if cov.shape != (bands, bands) or not np.isfinite(cov).all():
        raise ValueError("Expected a finite square covariance over the bands")
    scale = float(np.max(np.abs(cov)))
    if scale == 0 or np.max(np.abs(cov - cov.T)) > 1e-12 * scale:
        raise ValueError("Expected a symmetric, nonzero covariance")
    if np.linalg.eigvalsh(cov)[0] <= np.finfo(float).eps * bands * scale:
        raise ValueError("Singular or poorly conditioned covariance")
    factor = np.linalg.cholesky(cov)
    grey = np.linalg.solve(factor, np.ones((bands, 1)))
    basis, _ = np.linalg.qr(grey, mode="complete")
    # First subtract a representative magnitude to reduce cancellation.
    with np.errstate(over="raise", invalid="raise"):
        result = np.linalg.solve(factor, (x - x[:, :1]).T).T @ basis[:, 1:]
    if not np.isfinite(result).all():
        raise ValueError("Nonfinite whitened contrasts")
    return np.asarray(result, dtype=np.float64)


def best_pair_coverage(distance: float, acceptance: float) -> float:
    """Maximum conditional accuracy at a specified nonzero acceptance rate.

    Assumes two equally likely means and common Gaussian covariance. The
    distance is in whitened coordinates. This also bounds conditional
    interval coverage when no admissible interval contains both labels.
    """
    if not isfinite(distance) or distance < 0:
        raise ValueError("Distance must be finite and nonnegative")
    if not 0 < acceptance <= 1:
        raise ValueError("Acceptance must be in (0, 1]")
    if distance == 0:
        return 0.5
    half = distance / 2
    if acceptance == 1:
        return 0.5 * erfc(-half / sqrt(2))
    if half >= 10:  # Upper bound on the error is below float64 resolution.
        return 1.0

    def tail(x: float) -> float:
        return 0.5 * erfc(x / sqrt(2))

    # Projection centred at the midpoint has distribution N(±half, 1).
    # Accept exactly the two outer tails. Their total falls monotonically.
    lo, hi = 0.0, half + 40.0
    for _ in range(80):
        cut = (lo + hi) / 2
        if tail(cut - half) + tail(cut + half) > acceptance:
            lo = cut
        else:
            hi = cut
    correct = tail(lo - half)
    wrong = tail(lo + half)
    return correct / (correct + wrong)
