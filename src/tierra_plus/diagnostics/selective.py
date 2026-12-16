"""Identifiability diagnostics for finite Gaussian experiments."""

from __future__ import annotations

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
