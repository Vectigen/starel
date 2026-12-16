import numpy as np

from examples.cloud_audit.experiment import Decision, noise_for_draw


def test_draws_are_paired_but_calibration_and_draws_independent():
    cal, x = noise_for_draw(0)
    assert x.shape == cal.shape == (48, 14)
    np.testing.assert_array_equal(x, noise_for_draw(0)[1])
    assert not np.array_equal(x, cal)
    assert not np.array_equal(x, noise_for_draw(1)[1])


def test_gate_is_inclusive_and_uses_both_terms():
    from dataclasses import replace

    d = Decision("clear_only", "clear", 0, 1200, 0.0, 1300.0, 1200.0, 1500.0, 21.0, 21.0)
    assert d.accepted and d.covered
    assert not replace(d, score=21.001).accepted
    assert not replace(d, upper=1501.0).accepted
    assert not replace(d, lower=1201.0).covered
