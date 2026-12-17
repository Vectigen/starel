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


def test_every_library_has_same_primary_marginal_and_no_prior_leak():
    from examples.cloud_validation.support import libraries, support

    state = support()
    n = len(state.primary)
    for name, grid in libraries(state):
        width = {"single": 6, "shared": 6, "independent": 36}[name]
        parent = np.arange(n) if name == "single" else state.parent
        weights = grid.prior.reshape(-1, width).sum(axis=1)
        np.testing.assert_allclose(np.bincount(parent, weights=weights), 1 / n)
        assert np.isfinite(grid.mag).all()
        assert np.isclose(grid.prior.sum(), 1)
    assert len(state.parent) < state.audit["pairs_proposed"]


def test_bilinear_grid_edges_and_interior_in_flux():
    from examples.cloud_validation.photometry import load
    from examples.cloud_validation.support import bands

    surface = load()
    result = bands(surface, np.array([[2400, 5.5, 1], [950, 3.75, 2]]))
    np.testing.assert_allclose(result[0], surface[:, -1, -1])
    np.testing.assert_allclose(result[1], surface[:, :2, :2].sum(axis=(1, 2)))
    with pytest.raises(ValueError):
        bands(surface, np.array([[899, 5, 1]]))


def test_no_relative_win_can_override_a_failed_fit():
    from examples.cloud_validation.validate import compare

    single = {"lnZ": 0, "adequate": True}
    pair = {"lnZ": 50, "adequate": False}
    assert compare(single, pair) == dict(
        delta=50, leader="binary", neither=False, choice="inconclusive"
    )
    assert compare(single, single)["choice"] == "inconclusive"


def test_integrated_recovers_full_design_and_keeps_failures():
    with (OUTPUT / "fits.csv").open() as stream:
        fits = list(csv.DictReader(stream))
    with (OUTPUT / "comparisons.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(fits) == 12 * 2 * 2 * 2 * 3
    assert len(rows) == 12 * 2 * 2 * 2 * 2
    assert len(
        {tuple(r[x] for x in ("name", "factor", "scaled", "floor", "model")) for r in rows}
    ) == len(rows)
    assert any(r["choice"] == "inconclusive" for r in rows)
    for r in fits:
        assert float(r["m05"]) <= float(r["m50"]) <= float(r["m95"])
        score = sum(float(r["logp_" + k]) for k in ["J", "H", "Ks"])
        assert np.isclose(float(r["predictive"]), score)


def test_paired_controls_use_one_hidden_primary_and_identical_noise():
    from examples.cloud_validation.controls import inject
    from examples.cloud_validation.support import support

    state = support(2)
    trials = list(inject())
    assert len(trials) == 144
    assert len({meta["node"] for meta, _, _ in trials}) == 48
    for i in range(0, len(trials), 3):
        noise = []
        for meta, y, _ in trials[i : i + 3]:
            x = state.primary[meta["node"], meta["primary_setting_index"]]
            b = meta["secondary_setting_index"]
            if b is not None:
                assert (meta["primary_setting_index"] == b) == (meta["scene"] == "shared")
                x = x + state.secondary[meta["pair"], b]
            noise.append(y + 2.5 * np.log10(x))
        np.testing.assert_allclose(noise[1:], np.tile(noise[0], (2, 1)), atol=1e-13)


def test_replay_catches_changes_to_decisions_and_numerics(tmp_path):
    from examples.cloud_validation.replay import audit

    a, b = tmp_path / "measured.csv", tmp_path / "reference.csv"
    a.write_text("decision,score\nbinary,12.5\n")
    for changed in ["single,12.5", "binary,12.5001", "binary,12.5,extra"]:
        b.write_text("decision,score\n" + changed + "\n")
        with pytest.raises(ValueError):
            audit(a, b)
    b.write_text("decision,score\nbinary,12.50000000001\n")
    audit(a, b)
