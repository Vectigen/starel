"""Prediction alignment, conditional coverage and independent archive checks."""

import json
import shutil
import subprocess

import pytest

from examples.comparison.build import CASES, HERE, PHOTONS, demo, reference, render, stress
from tierra_plus.cli import main
from tierra_plus.paired import compare

CSV = HERE / "template.csv"
SAMPLE = CSV.read_bytes()


def report(data=SAMPLE, p=0.25, **kwargs):
    return compare(data, baseline="A", candidate="B", second="noisy", fraction=p, **kwargs)


def test_paired_means_and_coverage():
    result = report(unit="m/s")
    assert result["unit"] == "m/s"
    assert result["states"] == 2 and result["draws"] == 1 and result["rows"] == 8
    assert result["baseline"]["mixed"]["mae"] == 0.5
    b = result["candidate"]["mixed"]
    assert b["mae"] == 0.75 and b["acceptance"] == 0.625
    assert b["conditional_coverage"] == 1.0
    assert result["crossings"]["mae"]["fraction"] == pytest.approx(1 / 3)
    assert result["crossings"]["yield"]["deletion_range"] == [0.0, 0.5]
    assert (
        report(SAMPLE.replace(b",1\n", b",0\n"))["baseline"]["mixed"]["conditional_coverage"]
        is None
    )


def test_conditional_uses_mixed_denominator():
    raw = SAMPLE.replace(b"B,noisy,low,1,1,1,1,1,1", b"B,noisy,low,1,1,1,2,3,1")
    got = report(raw, p=0.5)["candidate"]["mixed"]
    assert got["conditional_coverage"] == pytest.approx(2 / 3)
    assert got["miss"] == 0.25


def test_swapped_methods_and_panels():
    rev = compare(SAMPLE, baseline="B", candidate="A", second="clean", fraction=0.75)
    assert rev["candidate"]["mixed"] == report()["baseline"]["mixed"]
    assert rev["crossings"]["mae"]["fraction"] == pytest.approx(2 / 3)
    assert rev["crossings"]["acceptance"]["kind"] == "endpoint"
    assert report(SAMPLE.replace(b"A,", b'"A",')) == dict(
        report(), sha256=report(SAMPLE.replace(b"A,", b'"A",'))["sha256"]
    )


@pytest.mark.parametrize(
    "bad",
    [
        b"",
        SAMPLE.rsplit(b"\n", 2)[0],
        SAMPLE + SAMPLE.splitlines(True)[-1],
        SAMPLE.replace(b"low,1,1,1", b"low,2,1,1", 1),
        SAMPLE.replace(b"low,1,1,1", b"low,1,2,1", 1),
        SAMPLE.replace(b",1,0,2,1", b",1,3,2,1", 1),
        SAMPLE.replace(b",1,0,2,1", b",nan,0,2,1", 1),
        SAMPLE.replace(b",1,0,2,1", b",1e500,0,2,1", 1),
        SAMPLE.replace(b",1,0,2,1", b",,0,2,1", 1),
        SAMPLE.replace(b",1,0,2,1", b",1,0,2,yes", 1),
        SAMPLE.replace(b",1,0,2,1", b",1,0,2,1,", 1),
        SAMPLE.replace(b"clean", b"noisy"),
        SAMPLE.replace(b"low", b""),
        SAMPLE.replace(b"clean", b"c\x00ean"),
        SAMPLE.replace(b"low", b'"low'),
        SAMPLE.replace(b"low", b"\xff"),
    ],
)
def test_bad_inputs(bad):
    with pytest.raises(ValueError):
        report(bad)


@pytest.mark.parametrize("p", [-0.1, 1.01, float("nan")])
def test_fraction(p):
    with pytest.raises(ValueError):
        report(p=p)


def test_cli_success_and_failure(capsys):
    args = ["compare", str(CSV), "--baseline", "A", "--candidate", "B", "--second", "noisy"]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out) == report(p=0.5)
    for key, val in [("--second", "typo"), ("--candidate", "A"), ("--fraction", "nan")]:
        assert main(args + [key, val]) == 2
        captured = capsys.readouterr()
        assert not captured.out and captured.err


def test_archive_replay_and_orientation_stress():
    data = demo()
    assert (HERE / "compare.html").read_text() == render(data)
    assert (HERE / "reference.json").read_text() == reference(data)
    cases = json.loads((PHOTONS.parent / "summary.json").read_text())["cases"]
    for key in CASES:
        r = compare(data, baseline="single", candidate=key, second="blend")
        for panel, v in zip(r["panels"], r["candidate"]["endpoints"], strict=True):
            expected = cases[key]["guarded"][panel]
            assert v["mae"] == pytest.approx(expected["mean_absolute_error_k"])
            assert v["width"] == pytest.approx(expected["average_width_k"])
            assert v["yield"] == pytest.approx(expected["joint_yield"])
            assert v["acceptance"] == pytest.approx(expected["acceptance"])
    st = stress(data)
    assert st == json.loads((HERE / "stress.json").read_text())
    assert st["scenarios"][1]["drift_fraction"] == pytest.approx(0.13328585)
    assert st["scenarios"][-1]["no_unique_root"] == 36


@pytest.mark.skipif(shutil.which("node") is None, reason="Node needed for the browser parity test")
def test_javascript_matches_python():
    subprocess.run(["node", str(HERE / "check.cjs")], check=True)


def test_export_equal_weight_draws():
    from tierra_plus.paired import from_samples

    rows = [
        (arm, panel, str(s), "0", s, [s - 1.0, s + 0.5, s + 1.0], True)
        for arm in ["A", "B"]
        for panel in ["clean", "noisy"]
        for s in (1, 2)
    ]
    r = report(from_samples(rows))
    assert r["baseline"]["mixed"]["mae"] == 0.5
    assert r["candidate"]["mean_paired_change"] == 0.0
    assert r["baseline"]["mixed"]["width"] == pytest.approx(1.8)
    for invalid in (
        rows[:-1],
        [(*rows[0][:5], [1.0, float("nan")], True), *rows[1:]],
        [(*rows[0][:-1], "0"), *rows[1:]],
    ):
        with pytest.raises(ValueError):
            from_samples(invalid)
    with pytest.raises(ValueError):
        from_samples(rows, level=1.0)
