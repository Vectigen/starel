"""Model comparison for a finite prior and a common Gaussian noise model."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray

Vector = NDArray[np.float64]


@dataclass(frozen=True)
class Fit:
    """Natural log marginal density, best supported residual and normalized weights."""

    log_evidence: float
    min_chi2: float
    posterior: Vector


def _inputs(
    observed: ArrayLike, covariance: ArrayLike, predictions: ArrayLike, prior: ArrayLike
) -> tuple[Vector, Vector, Vector, Vector]:
    y, c, x, p = (np.asarray(v, dtype=float) for v in (observed, covariance, predictions, prior))
    if y.ndim != 1 or not y.size or c.shape != (y.size, y.size):
        raise ValueError("Expected an observation vector and matching square covariance")
    if p.ndim != 1 or not p.size or x.shape != (p.size, y.size):
        raise ValueError("Provide one prior weight per row of predictions")
    if not all(np.isfinite(v).all() for v in (y, c, x, p)):
        raise ValueError("All inputs must be finite")
    if (p < 0).any() or not (p > 0).any():
        raise ValueError("Prior masses must be nonnegative with positive sum")
    if not np.allclose(c, c.T, rtol=1e-12, atol=0):
        raise ValueError("Covariance must be symmetric")
    return y, c, x, p


def fit(
    observed: ArrayLike, covariance: ArrayLike, predictions: ArrayLike, prior: ArrayLike
) -> Fit:
    """Sum normalized prior masses times Gaussian densities on a discrete support.

    Rows are hypotheses. Columns are measurements in the observation's units.
    The covariance must be positive definite. A zero-mass state cannot improve
    the minimum residual. Use cell masses, including any quadrature widths.
    """
    y, c, x, p = _inputs(observed, covariance, predictions, prior)
    try:
        factor = np.linalg.cholesky(c)
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            residual = np.linalg.solve(factor, (x - y).T)
            chi2 = np.einsum("ij,ij->j", residual, residual)
            valid = p > 0
            lp = np.log(p[valid])
            lp -= lp.max()
            lp -= np.log(np.exp(lp).sum())
            log_mass = lp - 0.5 * chi2[valid]
            peak = log_mass.max()
            weights = np.exp(log_mass - peak)
            total = weights.sum()
            log_z = (
                peak
                + np.log(total)
                - np.log(np.diag(factor)).sum()
                - 0.5 * y.size * np.log(2 * np.pi)
            )
            posterior = np.zeros_like(p)
            posterior[valid] = weights / total
        if not np.isfinite(log_z) or not np.isfinite(chi2).all():
            raise ValueError("Residuals exceed numerical range")
    except (np.linalg.LinAlgError, FloatingPointError) as err:
        raise ValueError("Check covariance definiteness and numerical range") from err
    return Fit(float(log_z), float(chi2[valid].min()), posterior)
