from fractions import Fraction
from math import comb

import pytest

from tierra_plus.diagnostics.optical import conditional_tail


def test_conditional_probability_by_integer_enumeration():
    # Nine successes conditioned between two tables with different margins.
    target = [6, 2, 1, 5]
    reference = [3, 6, 5, 6]

    def ways(k):
        return comb(8, k) * comb(6, 7 - k) * comb(9, 9 - k) * comb(11, 8 - (9 - k))

    weights = [ways(k) for k in range(1, 8)]
    expected = Fraction(sum(weights[5:]), sum(weights))
    assert conditional_tail(target, reference) == pytest.approx(float(expected), rel=1e-12)
    assert conditional_tail([0] * 4, target) == 1.0
    assert conditional_tail([2, 0, 0, 2]) == pytest.approx(1 / 6)


def test_null_is_conservative_at_fixed_margins():
    # All tables have row and column totals of six. Under equal unknown
    # odds and a fixed upper-left sum of six, weights are C(6,k)^4.
    p = [conditional_tail([k, 6 - k, 6 - k, k], [6 - k, k, k, 6 - k]) for k in range(7)]
    w = [comb(6, k) ** 4 for k in range(7)]
    for level in (0.01, 0.1, 0.5, 0.9):
        assert sum(x for x, q in zip(w, p, strict=True) if q <= level) <= level * sum(w)


@pytest.mark.parametrize("bad", [[0, -1, 2, 3], [1.0, 2.0, 3.0, 4.0], [1, 2, 3], [250001, 0, 0, 0]])
def test_unsupported_photon_counts(bad):
    with pytest.raises(ValueError):
        conditional_tail(bad)
