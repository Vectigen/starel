from dataclasses import replace

import numpy as np

from examples.cloud_audit.receiver import CASES, expected_counts, simulate


def odds(x):
    return x[:, 0] * x[:, 3] / (x[:, 1] * x[:, 2])


def test_static_pointing_and_common_ellipticity_cancel():
    p = np.random.default_rng(44).normal(0, 0.2, (13, 2))
    for setting in CASES[:-1]:
        ref = odds(expected_counts(p, setting, "reference"))
        star = odds(expected_counts(-p + 0.4, setting, "single_star"))
        np.testing.assert_allclose(ref, star, rtol=1e-12)
    assert not np.allclose(
        odds(expected_counts(p, CASES[-1], "single_star")),
        odds(expected_counts(p, CASES[-1], "reference")),
    )


def test_blend_identity_blind_spot_and_stationary_control():
    p = np.zeros((1, 2))
    for setting in CASES:
        r = odds(expected_counts(p, setting, "blend")) / odds(
            expected_counts(p, setting, "single_star")
        )
        x, y = (
            setting.radius
            * setting.separation
            * np.array([np.cos(np.deg2rad(setting.degrees)), np.sin(np.deg2rad(setting.degrees))])
            / np.square(setting.widths)
        )
        np.testing.assert_allclose(
            r, (1 + 0.75 * np.sinh(x / 2) ** 2) / (1 + 0.75 * np.sinh(y / 2) ** 2)
        )
    for setting in (CASES[1], CASES[4], replace(CASES[0], separation=0.0)):
        p = np.array([[0.13, 0.27]])
        np.testing.assert_allclose(
            odds(expected_counts(p, setting, "single_star")),
            odds(expected_counts(p, setting, "blend")),
        )


def test_reproducible_count_draws():
    for name, counts in simulate(0, 5).items():
        assert counts.shape == (5, 4)
        np.testing.assert_array_equal(counts, simulate(0, 5)[name])
