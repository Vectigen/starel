import numpy as np

from examples.cloud_audit.rotation import TOLERANCE, expected


def test_rotation_removes_arbitrary_static_coupling_for_single_scene():
    x = np.array([[0.0, 0.0], [0.4, -0.5], [0.17, 0.02]])
    angle = np.array([0.0, 0.05, 2.1])
    for i in (0, 1, 2, 5, 7):
        a = expected(i, x, angle, False, False)
        b = expected(i, x, angle, True, False)
        diff = (np.log(a) - np.log(b)) @ [1, -1, -1, 1]
        np.testing.assert_allclose(diff, TOLERANCE if i == 5 else 0.0, atol=1e-12)
    np.testing.assert_allclose(
        expected(0, x, angle, False, True), expected(0, x, angle, True, True)
    )
    assert not np.allclose(expected(2, x, angle, False, True), expected(2, x, angle, True, True))
