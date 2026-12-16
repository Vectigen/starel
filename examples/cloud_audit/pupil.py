"""Diffraction control for a truncated circular pupil with Gaussian weighting."""

from functools import lru_cache
from math import factorial

import numpy as np

from .panels import Array


@lru_cache(maxsize=1)
def coefficients() -> tuple[Array, float]:
    """Power series in squared radius from the normalized Bessel transform."""
    x, w = np.polynomial.legendre.leggauss(40)
    u = (x + 1) / 2
    mass = w * u * np.exp(-(u**2))
    mass /= mass.sum()
    moment = float(mass @ u**2)
    co = np.array(
        [
            float(mass @ u ** (2 * k)) * (-0.25 / moment) ** k / float(factorial(k) ** 2)
            for k in range(33)
        ]
    )
    co.setflags(write=False)
    return co, moment


def response(r2: Array) -> Array:
    """Squared field overlap normalized to unit peak and local curvature."""
    if not np.isfinite(r2).all() or np.any(r2 < 0) or np.any(r2 > 36):
        raise ValueError("Pupil radius is outside the tested six-width range")
    co, _ = coefficients()
    return np.asarray(np.polynomial.polynomial.polyval(r2, co) ** 2)
