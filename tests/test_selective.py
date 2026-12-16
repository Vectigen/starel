import numpy as np
import pytest

from tierra_plus.diagnostics.selective import whiten_colours


def test_gls_distance_agrees_with_profiled_grey_shift():
    a = np.array([[1.1, 1.4, 3.2], [1.3, 2.4, 3.7]])
    cov = np.diag([1.0, 2.0, 0.5]) + 0.12 * np.outer([1.0, 1.0, 0.0], [1.0, 1.0, 0.0])
    d = a[0] - a[1]
    delta = d - np.linalg.solve(cov, d).sum() / np.linalg.solve(cov, np.ones(3)).sum()
    y = whiten_colours(a, cov)
    assert y.shape == (2, 2)
    assert np.sum((y[1] - y[0]) ** 2) == pytest.approx(delta @ np.linalg.solve(cov, delta))
    np.testing.assert_allclose(whiten_colours(a + [[77.0], [-4.0]], cov), y, atol=1e-12)


@pytest.mark.parametrize(
    "bad",
    [
        np.ones((2, 2)),
        [[1, 2], [0, 1]],
        np.eye(3),
        [[1, 0], [0, 1e-20]],
        [[1, 0], [0, np.nan]],
        np.diag([1, -1]),
    ],
)
def test_bad_covariance_fails_closed(bad):
    with pytest.raises(ValueError):
        whiten_colours([[1.0, -2.0]], bad)
