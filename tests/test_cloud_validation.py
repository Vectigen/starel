import csv

import numpy as np
import pytest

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


def test_two_stage_interpolation_disallows_extrapolation():
    from examples.cloud_validation.tracks import interpolate

    toy = np.array([[1, 1, 0], [1, 3, 2], [4, 1, 4], [4, 5, 8]])
    assert interpolate(toy, 2.0, 2.0)[0] == pytest.approx(3.0)
    assert np.isnan(interpolate(toy, 2.0, 4.0)[0])
    assert interpolate(toy, 4.0, 4.0)[0] == pytest.approx(7.0)
    with pytest.raises(ValueError):
        interpolate(toy, 0.99, 1.0)


def test_wrong_radius_unit_stops_run():
    from examples.cloud_validation.tracks import audit

    row = np.array([[0.002, 0.001, -5.127, 749.58, 3.017, 1.581]])
    assert audit(row)["max_fractional_error_gravity"] < 0.002
    row[0, -1] *= 9.73
    with pytest.raises(ValueError, match="radius"):
        audit(row)


def test_surface_normalization_preserves_colours_of_nodes():
    from examples.cloud_validation.photometry import load

    a, b = load(), load(True)
    assert a.shape == (6, 16, 5, 3)
    np.testing.assert_allclose(a / a[..., :1], b / b[..., :1])
    assert np.any(abs(a[1:] / b[1:] - 1) > 0.1)
    assert np.max(abs(a[0] / b[0] - 1)) < 0.1
