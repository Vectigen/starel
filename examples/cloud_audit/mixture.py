"""Marginalize over an explicit companion prior and score the full posterior."""

import numpy as np

from .bobcat import BANDS, TEMPERATURES
from .experiment import SIGMA
from .panels import Array, Library, blend_magnitudes

PRIMARY = np.array(TEMPERATURES[4:], dtype=float)
GAPS = (200, 400)
FRACTIONS = (0.10, 0.35)


def bank(lib: Library, mixtures: bool) -> tuple[Array, Array]:
    support = lib.support(True)
    primary = support[4:]
    n = primary.shape[1]
    if not mixtures:
        return primary, np.full(n, 1 / n)
    templates = [primary]
    for gap in GAPS:
        shift = gap // 100
        secondary = support[4 - shift : len(TEMPERATURES) - shift]
        for fraction in FRACTIONS:
            mixed = blend_magnitudes(
                primary.reshape(-1, len(BANDS)), secondary.reshape(-1, len(BANDS)), fraction
            )
            templates.append(mixed.reshape(primary.shape))
    prior = np.repeat(np.array([0.5, 0.125, 0.125, 0.125, 0.125]) / n, n)
    return np.concatenate(templates, axis=1), prior


def infer(bank_data: tuple[Array, Array], x: Array) -> dict[str, Array]:
    """Direct residuals with a uniform label prior and fixed template weights."""
    models, prior = bank_data
    if (
        models.shape != (len(PRIMARY), len(prior), len(BANDS))
        or x.ndim != 2
        or x.shape[1] != len(BANDS)
        or np.any(prior <= 0)
        or not np.isclose(sum(prior), 1)
    ):
        raise ValueError("Invalid mixture support or observations")
    residual = x[:, None, None, :] - models
    residual -= residual.mean(axis=-1, keepdims=True)
    chi2 = np.einsum("ijkl,ijkl->ijk", residual, residual) / SIGMA**2
    if not np.isfinite(chi2).all():
        raise ValueError("Invalid mixture residual")
    scores = chi2.min(axis=(1, 2))
    mass = np.exp(-0.5 * (chi2 - scores[:, None, None])) @ prior
    post = mass / mass.sum(axis=1, keepdims=True)
    cdf = post.cumsum(axis=1)
    cdf[:, -1] = 1
    return dict(
        estimate=post @ PRIMARY,
        lower=PRIMARY[np.argmax(cdf >= 0.05, axis=1)],
        upper=PRIMARY[np.argmax(cdf >= 0.95, axis=1)],
        score=scores,
        cdf=cdf,
    )


def crps(cdf: Array, truth: Array) -> Array:
    """Exact integrated squared CDF difference on the primary temperature grid."""
    if cdf.shape != (len(truth), len(PRIMARY)) or not np.isin(truth, PRIMARY).all():
        raise ValueError("Expected primary grid labels")
    if (
        not np.isfinite(cdf).all()
        or not np.all(cdf[:, -1] == 1)
        or np.any(cdf < 0)
        or np.any(np.diff(cdf, axis=1) < -1e-12)
    ):
        raise ValueError("Invalid CDF")
    ideal = truth[:, None] <= PRIMARY
    return ((cdf - ideal) ** 2)[:, :-1] @ np.diff(PRIMARY)
