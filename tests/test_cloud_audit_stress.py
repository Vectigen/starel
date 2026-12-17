import numpy as np

from examples.cloud_audit.receiver import CASES, GAIN, expected_counts
from examples.cloud_audit.stress import CROSS, LINE, means


def test_geometry_and_budget():
    p = np.array([[0.15, 0.4], [-0.5, 0.2]])
    for scene in ("reference", "single_star", "blend"):
        np.testing.assert_allclose(means(0, CROSS, p, scene), expected_counts(p, CASES[0], scene))
    a = means(1, LINE, p, "single_star")
    np.testing.assert_allclose(np.log(a / GAIN) @ [-1, 3, -3, 1], [0, 0], atol=1e-12)
    np.testing.assert_allclose(means(5, LINE, p, "single_star"), 10 * a)
    assert np.max(abs(np.log(means(2, LINE, p, "single_star") / GAIN) @ [-1, 3, -3, 1])) > 1e-3
