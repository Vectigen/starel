import numpy as np
import pytest

from examples.cloud_audit.geometry import instrument_covariance, nearest


def test_touching_intervals_are_excluded_and_only_disjoint_pairs_are_ranked():
    temps = np.array([900.0, 1200.0, 1300.0, 1600.0])
    x = np.array([[0.0], [0.5], [1.0], [3.0]])
    rows = list(nearest(x, temps, 300))
    assert rows == [(0, 2, 1.0), (1, 3, 2.5), (2, 0, 1.0), (3, 1, 2.5)]
    with pytest.raises(ValueError, match="No disjoint"):
        list(nearest(x, temps, 700))


def test_covariance_groups_are_instruments():
    cov = instrument_covariance(0.03)
    assert cov[0, 5] == cov[6, 9] == cov[10, 13] == 0.03**2
    assert cov[5, 6] == cov[9, 10] == 0
    assert np.min(np.linalg.eigvalsh(cov)) == pytest.approx(0.05**2)
