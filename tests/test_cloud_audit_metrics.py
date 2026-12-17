from dataclasses import replace

import pytest

from examples.cloud_audit.experiment import Decision
from examples.cloud_audit.metrics import metrics, paired


def test_all_rejected_and_competing_denominators():
    x = Decision("a", "clear", 0, 1400, 0.0, 1400, 1400, 1400, 5, 10)
    lost = replace(x, draw=1, score=11)
    miss = replace(x, draw=2, estimate=1300, lower=1300, upper=1300)
    assert metrics([lost])["conditional_coverage"] is None
    m = metrics([x, lost, miss])
    assert (m["joint_yield"], m["accepted_miss_rate"], m["conditional_coverage"]) == (
        1 / 3,
        1 / 3,
        1 / 2,
    )
    d = paired([x, miss], [miss, replace(x, score=12)])
    assert d[0]["yield_change"] == -0.5
    with pytest.raises(ValueError, match="Mismatched"):
        paired([lost], [miss])
    with pytest.raises(ValueError, match="Duplicate"):
        paired([x, x], [x, x])
