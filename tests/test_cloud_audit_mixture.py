import numpy as np
import pytest

from examples.cloud_audit.mixture import PRIMARY, bank, crps, infer
from examples.cloud_audit.panels import CLOUDS, COORDS, GRAVITIES, Library
from tierra_plus.diagnostics.physical_grid import FiniteSpectralGrid


def test_prior_and_single_limit_against_original_integrator():
    coords = tuple((t, g, z, c) for t, z in COORDS for g in GRAVITIES for c in CLOUDS)
    rng = np.random.default_rng(7)
    lib = Library(rng.normal(14, 0.2, (1440, 14)), coords, {})
    x = lib.panel(1000, 0)[-4:]
    m, p = bank(lib, True)
    assert m.shape == (12, 270, 14)
    np.testing.assert_allclose(p.reshape(5, -1).sum(axis=1), [0.5, 0.125, 0.125, 0.125, 0.125])
    for use in (True, False):
        model, weights = bank(lib, use)
        repeat = np.rint(weights / weights.min()).astype(int)
        original = FiniteSpectralGrid(
            np.repeat(model, repeat, axis=1), PRIMARY, np.full(14, 0.05)
        ).infer(x)
        fitted = infer((model, weights), x + 2.8)
        for a, b in [
            ("mean", "estimate"),
            ("lower", "lower"),
            ("upper", "upper"),
            ("chi2", "score"),
        ]:
            np.testing.assert_allclose(original[a], fitted[b], atol=1e-8)


def test_crps_exact_integral_and_monotonicity():
    cdf = np.ones((2, 12))
    cdf[1, :2] = 0.5
    np.testing.assert_allclose(crps(cdf, np.array([1700, 1300])), [400, 50])
    cdf[1, 2] = 0.3
    with pytest.raises(ValueError):
        crps(cdf, np.array([1300, 1300]))
