import pytest

from examples.cloud_audit.recount import recount, recurrence
from tierra_plus.diagnostics.optical import conditional_tail


def test_distinct_table_enumeration_handles_zeros():
    for a, b in (
        ([0] * 4, [19, 1, 0, 2]),
        ([8, 1, 4, 7], [5, 7, 0, 2]),
        ([5, 2, 8, 3], [12, 2, 11, 2]),
    ):
        p, q = recurrence(a, b)
        assert p == pytest.approx(conditional_tail(a, b))
        assert q == pytest.approx(conditional_tail(a, b, log_odds_bound=0.12))


def test_archived_route_and_temperature_reduction():
    n, gap = recount()
    assert n == 41472 and gap < 1e-9
