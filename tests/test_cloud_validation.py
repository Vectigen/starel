import csv

import numpy as np

from examples.cloud_validation import OUTPUT
from examples.cloud_validation.panel import measurement


def test_mass_and_contrast_never_enter_fit_table():
    with (OUTPUT / "observed.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (OUTPUT / "withheld.csv").open() as f:
        truth = list(csv.DictReader(f))
    assert len(rows) == 12
    assert [r["name"] for r in rows] == [r["name"] for r in truth]
    assert rows[0].keys() & truth[0].keys() == {"name"}
    assert sum(float(r["dJ"]) < 0 for r in truth) == 2
    mag, c = measurement(rows[0], 0)
    assert np.isclose(mag[0], 14.432 + 5 * np.log10(0.711))
    assert c[0, 1] > 0
    assert np.isclose(c[0, 0] - c[0, 1], 0.032**2)
    np.testing.assert_allclose(measurement(rows[0], 0.1)[1] - c, np.eye(3) * 0.01)
