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


def test_line_conditional_by_exhausting_small_count_tables():
    from itertools import product
    from math import factorial, prod

    from tierra_plus.diagnostics.optical import shape_tail

    y = (3, 0, 6, 0)
    gains = (1, 2, 3, 4)

    def moments(v):
        return tuple(sum(x * i**k for i, x in enumerate(v)) for k in (0, 1, 2))

    candidates = [
        v for v in product(range(10), repeat=4) if sum(v) == 9 and moments(v) == moments(y)
    ]
    assert len(candidates) == 3
    w = [
        prod(Fraction(g**c, factorial(c)) for c, g in zip(v, gains, strict=True))
        for v in candidates
    ]
    expected = min(1.0, 2 * float(w[candidates.index(y)] / sum(w)))
    assert shape_tail(y, gains) == pytest.approx(expected)
    assert shape_tail(y[::-1], gains[::-1]) == pytest.approx(expected)
    assert shape_tail([0] * 4, gains) == 1
    with pytest.raises(ValueError):
        shape_tail(y, [1, 0, 1, 1])


def test_worst_case_tilt_by_independent_exact_enumeration():
    from math import log

    # Null odds ratio differential is at most two. For fixed margins
    # the upper-left count weights are proportional to C(6,k)^4 2^k.
    w = [comb(6, k) ** 4 * 2**k for k in range(7)]
    for k in range(7):
        x = [k, 6 - k, 6 - k, k]
        y = [6 - k, k, k, 6 - k]
        p = conditional_tail(x, y, log_odds_bound=log(2))
        assert p == pytest.approx(sum(w[k:]) / sum(w))
        assert p >= conditional_tail(x, y) - 1e-14
    with pytest.raises(ValueError):
        conditional_tail(x, y, log_odds_bound=-1)
