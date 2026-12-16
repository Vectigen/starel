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


def test_selective_limit_and_unconditional_bayes_error():
    from statistics import NormalDist

    from tierra_plus.diagnostics.selective import best_pair_coverage as bound

    assert bound(0, 0.1) == 0.5
    assert bound(2, 1) == pytest.approx(NormalDist().cdf(1))
    assert bound(1, 1) < bound(1, 0.7) < bound(1, 0.3) < bound(2, 0.3)
    assert bound(100, 0.2) == 1.0
    for d, a in ((-1, 1), (0, 0), (1, 2), (float("nan"), 0.5), (1, float("nan"))):
        with pytest.raises(ValueError):
            bound(d, a)


def test_selective_limit_against_a_blind_gaussian_simulation():
    from tierra_plus.diagnostics.selective import best_pair_coverage

    rng = np.random.default_rng(78)
    labels = rng.choice([-1, 1], size=100000)
    projected = 0.77 * labels + rng.normal(size=len(labels))
    selected = np.abs(projected) >= np.quantile(abs(projected), 0.30)
    observed = np.mean(np.sign(projected[selected]) == labels[selected])
    assert observed == pytest.approx(best_pair_coverage(1.54, 0.70), abs=0.005)
