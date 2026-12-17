import numpy as np
import pytest

from examples.cloud_audit.checks import direct_fit, validate_ledger
from examples.cloud_audit.experiment import Decision
from tierra_plus.diagnostics.physical_grid import FiniteSpectralGrid


def test_scalar_likelihood_and_duplicate_control():
    rng = np.random.default_rng(7)
    support = rng.normal(12, 0.04, (16, 9, 14))
    obs = rng.normal(12, 0.04, (1, 14))
    expected = direct_fit(support, obs[0])
    for repeats in (1, 6):
        grid = FiniteSpectralGrid(
            np.tile(support, (1, repeats, 1)), np.arange(900, 2401, 100), np.full(14, 0.05)
        )
        fit = grid.infer(obs)
        np.testing.assert_allclose(
            [fit[k][0] for k in ("mean", "lower", "upper", "chi2")], expected, atol=1e-9
        )


def test_incomplete_or_duplicate_ledgers_fail():
    x = Decision("clear_only", "clear", 0, 1400, 0.0, 1400, 1400, 1400, 5, 10)
    with pytest.raises(ValueError, match="Incomplete"):
        validate_ledger([x])
    with pytest.raises(ValueError, match="repeated"):
        validate_ledger([x, x])
