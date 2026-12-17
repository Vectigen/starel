"""Fast, offline tests of the posterior decisions and the archived trial tables."""

import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pytest

from examples.evidence.colour import colours
from examples.evidence.rules import estimates, marginal, policies
from tierra_plus.paired import compare

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "examples/results/evolution-evidence"
DESIGNS = dict(
    colour="evolution-evidence-protocol",
    coeval="coeval-sed-protocol",
    transfer="evidence-atmosphere-transfer",
    sensitivity="evidence-scale-sensitivity",
    origin="evidence-flux-audit",
    gl417bc="evidence-gl417bc",
)


def summary(name):
    return json.loads((RESULT / name / "summary.json").read_text())


def rows(name, file):
    with gzip.open(RESULT / name / (file + ".csv.gz"), "rt") as fh:
        return list(csv.DictReader(fh))


def test_evidence_volume_and_ties():
    x = np.log([[[0.4, 0.8], [0.6, 0.2]]]) - 10000
    z, p = marginal(x)
    np.testing.assert_allclose(z, np.log(0.5) - 10000)
    np.testing.assert_allclose(p, [[0.60, 0.40]])
    z2, p2 = marginal(np.repeat(x, 7, axis=2))
    np.testing.assert_allclose(z, z2)
    np.testing.assert_allclose(p, p2)
    with pytest.raises(ValueError):
        marginal(np.full((1, 2, 3), np.nan))
    w = {name: v for name, v, _ in policies(np.array([-1e4, 0, np.log(9.0), 1e4]))}
    np.testing.assert_array_equal(w["select50"], [0, 0, 1, 1])
    np.testing.assert_array_equal(w["select10"], [0, 0, 0, 1])
    np.testing.assert_allclose(w["average10"], [0, 0.1, 0.5, 1])
    mean, lo, hi, _ = estimates(np.array([40, 10, 30]), np.array([[0.04, 0.30, 0.66]]))
    np.testing.assert_allclose([mean, lo, hi], [[24.4], [10], [30]])


def test_colour_projection():
    cases = np.array([[2.0, 1.0, 1.0], [0.9, 0.1, 0.4]])
    bank = np.array([[[1.0, 0.0, 0.0]], [[0.9, 0.1, 0.4]]])
    a = colours(cases, bank)
    b = colours(cases + np.array([[14.0], [-2.0]]), bank + 7)
    for x, y in zip(a, b, strict=True):
        np.testing.assert_allclose(x, y, atol=1e-10)
    np.testing.assert_allclose(a[2], 0)


def test_flux_likelihood_against_quadrature():
    pytest.importorskip("scipy")
    from examples.evidence.coeval import likelihood, quad_check
    from examples.evidence.sensitivity import reference

    y = np.array([[1.0, 1.5], [0.1, 0.1], [3.0, 4.0], [1.6, 1.2]])
    e = np.full_like(y, 0.15)
    m = np.array([[1.0, 1.4], [1.4, 1.2]])
    np.testing.assert_allclose(
        likelihood(y, e, m, False),
        -0.5 * np.sum(((y[:, None] - m) / e[:, None]) ** 2, axis=2),
        atol=1e-9,
    )
    assert quad_check(y, e, [m])["max_log_error"] < 1e-7
    for width in [0.01, 0.1, 0.5]:
        expected = [[reference(a, b, v, width) for v in m] for a, b in zip(y, e, strict=True)]
        np.testing.assert_allclose(likelihood(y, e, m, True, width), expected, atol=1e-9, rtol=0)


@pytest.mark.parametrize("name", DESIGNS)
def test_research_artifacts_match_design_and_tables(name):
    data = summary(name)
    protocol = (ROOT / "docs" / (DESIGNS[name] + ".md")).read_bytes()
    assert data.get("design", data["inputs"].get("design")) == hashlib.sha256(protocol).hexdigest()
    assert {p.name for p in (RESULT / name).glob("*.gz")} == set(data["csv_sha256"])
    for file, digest in data["csv_sha256"].items():
        raw = gzip.decompress((RESULT / name / file).read_bytes())
        assert hashlib.sha256(raw).hexdigest() == digest


@pytest.mark.parametrize(
    ("section", "prefix", "counts"),
    [
        ("colour", "", (660, 761)),
        ("coeval", "fine_", (0, 1152)),
        ("coeval", "scale_", (69, 591)),
        ("coeval", "coarse_", (0, 1152)),
    ],
)
def test_independent_evidence_decisions(section, prefix, counts):
    data = summary(section)
    ref = data["results"][prefix[:-1]] if prefix else data
    raw = gzip.decompress((RESULT / section / (prefix + "paired.csv.gz")).read_bytes())
    report = compare(raw, baseline="single", candidate="select50", second="blend", unit="K")
    stats = ref["methods"]["select50"]
    assert stats["crossings"]["mae"]["fraction"] == pytest.approx(
        report["crossings"]["mae"]["fraction"]
    )
    predictions = {}
    for r in csv.DictReader(io.StringIO(raw.decode())):
        key = r["panel"], r["state"], r["draw"]
        predictions.setdefault(key, {})[r["arm"]] = float(r["estimate"])
    odds = rows(section, prefix + "log_bf")
    assert len(predictions) == len(odds) == 2304
    totals = {"single_star": 0, "blend": 0}
    for r in odds:
        v = predictions.pop((r["panel"], r["state"], r["draw"]))
        d = float(r["log_bf_binary_over_single"])
        totals[r["panel"]] += int(d > 0)
        for suffix, cut in [("50", 0.0), ("10", np.log(9.0))]:
            assert v["select" + suffix] == pytest.approx(v["binary" if d > cut else "single"])
            w = np.exp(-np.logaddexp(0, cut - d))
            assert v["average" + suffix] == pytest.approx(
                v["single"] * (1 - w) + v["binary"] * w, abs=1e-8
            )
    assert tuple(totals.values()) == counts


def test_reference_and_coverage_checks():
    data = summary("colour")
    assert data["original_replay"]["rows"] == 4608
    assert data["original_replay"]["max_difference"] < 1e-8
    assert sum(data["select50_checks"].values()) == 2
    model = summary("coeval")
    for key in ("1", "2"):
        assert model["checks"][key]["count"] == 24
        assert model["checks"][key]["worst_log_likelihood_check"] < 1e-5
    assert model["checks"]["grey"]["max_log_error"] < 1e-6
    assert sum(sum(p.values()) for p in model["flips"].values()) == len(rows("coeval", "flips"))


@pytest.mark.parametrize("name", ["transfer", "origin"])
def test_transfer_preserves_negative_cases(name):
    data = summary(name)
    assert len(data["inputs"]["clear_members"]) == 80
    assert len(data["integration"]) == 6
    assert all(
        v["count"] == 32 and v["max_relative_error"] < 1e-8 for v in data["integration"].values()
    )
    reference = {
        (r["panel"], r["state"], r["draw"]): float(r["log_bf_binary_over_single"])
        for r in rows("coeval", "fine_log_bf")
        if r["state"] not in {"s12", "s24", "s27"}
    }
    assert len(reference) == 2112
    for family, stats in data["results"].items():
        records = rows(name, family)
        pairs = {
            (r["panel"], r["state"], r["draw"]): float(r["log_bf_binary_over_single"])
            for r in records
        }
        assert len(records) == len(reference) and pairs.keys() == reference.keys()
        if family == "bobcat":
            assert pairs == pytest.approx(reference, abs=1e-8)
        for panel, v in stats.items():
            values = [r for r in records if r["panel"] == panel]
            d = np.array([float(r["log_bf_binary_over_single"]) for r in values])
            chi = np.array([float(r["chi2_binary"]) for r in values])
            assert v["n"] == len(values) == 1056
            assert v["selected"] == sum(d > 0)
            assert v["strong_and_near"] == sum((d > np.log(100.0)) & (chi <= 20.09))
            assert sum(x["n"] for x in v["by_primary"].values()) == 1056


def test_brightness_and_integral_audits():
    data = summary("sensitivity")
    assert len(rows("sensitivity", "predictions")) == 7 * 2304
    for width, value in data["quadrature"].items():
        assert value["count"] == 8 and value["max_log_error"] < 1e-6
        for panel in ("single_star", "blend"):
            s = data["results"][width][panel]
            assert s["selected"] == sum(s["by_ratio"].values())
    assert sum(v["outside"] for v in data["surface"].values()) == 87
    origin = summary("origin")
    assert origin["inputs"]["selection_csv"] == data["csv_sha256"]["spectra.csv.gz"]
    assert len(rows("origin", "archive")) == origin["archive"]["n"] == 19
    assert origin["inputs"]["clear_members"] == summary("transfer")["inputs"]["clear_members"]


def test_observed_case_with_independent_common_offset_elimination():
    data = summary("gl417bc")
    rows_in = rows("gl417bc", "models")
    assert len(rows_in) == 2 * (120 + 1200 + 480 + 9600)
    obs = np.array([14.584, 13.499, 12.721])
    sd = np.array([0.033, 0.032, 0.028])
    var = (5 * 0.21 / (21.93 * np.log(10))) ** 2
    assert data["source"] == "11122567+3548131"
    assert data["j_ks"] == pytest.approx(obs[0] - obs[2])
    for key, result in data["results"].items():
        fac, mode, error = key.split("_")
        inv = 1 / (sd**2 + float(error) ** 2)
        evidence = []
        for model in ("single", "binary"):
            values = np.array(
                [
                    [float(x[b]) for b in ("J", "H", "Ks")]
                    for x in rows_in
                    if (x["factor"], x["source"], x["model"]) == (fac, mode, model)
                ]
            )
            delta = values - obs
            # Eliminate a scalar distance-modulus shift instead of whitening a covariance.
            chi = (delta**2) @ inv - (delta @ inv) ** 2 / (1 / var + inv.sum())
            peak = -0.5 * chi.min()
            evidence.append(peak + np.log(np.mean(np.exp(-0.5 * chi - peak))))
            test = result[model]
            assert len(values) == test["nodes"]
            assert test["min_chi2"] == pytest.approx(chi.min(), abs=1e-8)
            assert test["reddest_j_ks"] == pytest.approx(max(values[:, 0] - values[:, 2]))
            assert test["min_chi2"] > 11.345 and not test["passes"]
        assert result["both_inadequate"]
        assert result["log_bf_binary_over_single"] == pytest.approx(
            evidence[1] - evidence[0], abs=1e-8
        )
