import numpy as np
import pytest

from tierra_plus.evidence import fit, holdout


def test_analytic_mixture_and_excluded_perfect_fit():
    result = fit([2], [[4]], [[0], [2], [6]], [1, 0, 3])
    prob = np.exp([-0.5, -2]) * [0.25, 0.75]
    assert result.log_evidence == pytest.approx(np.log(prob.sum() / np.sqrt(8 * np.pi)))
    assert result.min_chi2 == 1
    np.testing.assert_allclose(result.posterior[[0, 2]], prob / prob.sum())
    assert result.posterior[1] == 0


def test_grid_refinement_conserves_evidence_even_in_tails():
    a = fit([0], [[1]], [[1000]], [1])
    b = fit([0], [[1]], [[1000], [1000]], [1e308, 1e308])
    assert a.log_evidence == pytest.approx(b.log_evidence)
    np.testing.assert_allclose(b.posterior, [0.5, 0.5])


@pytest.mark.parametrize(
    "args",
    [
        ([], [], [], []),
        ([0], [[1]], [[1]], [-1]),
        ([0], [[1]], [[1]], [0]),
        ([0], [[1]], [[np.nan]], [1]),
        ([0], [[0]], [[1]], [1]),
        ([0, 0], [[1, 0.1], [0, 1]], [[1, 0]], [1]),
        ([0], [[1]], [[1, 2]], [1]),
        ([0], [[1]], [[1e300]], [1]),
    ],
)
def test_rejects_invalid_priors_and_noise(args):
    with pytest.raises(ValueError):
        fit(*args)


def test_conditional_density_matches_analytic_correlated_normal():
    pred = holdout([2, 4], [[4, 3], [3, 9]], [[0, 0]], [1])[1]
    assert pred.mean == pytest.approx(1.5)
    assert pred.error == pytest.approx(2.5)
    assert pred.log_density == pytest.approx(-0.5 * (np.log(2 * np.pi * 6.75) + 2.5**2 / 6.75))


def test_hidden_measurement_cannot_select_its_own_template():
    def predict(x):
        return holdout([1, x], np.eye(2), [[0, 10], [2, 20]], [3, 1])[1]

    assert predict(10).mean == predict(20).mean == pytest.approx(12.5)
    assert predict(10).log_density > predict(20).log_density
    with pytest.raises(ValueError):
        holdout([1], [[1]], [[1]], [1])
