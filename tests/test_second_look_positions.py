"""Numerical controls for joint fits, block weighting and rotation."""

import cmath
import math
import random
from pathlib import Path

import pytest

from starel.second_look.positions import check_positions

SAMPLE = Path(__file__).parents[1] / "src/starel/second_look/positions.csv"
HEADER = SAMPLE.read_bytes().splitlines()[0] + b"\n"


def evaluate(lines):
    raw = HEADER + "\n".join(lines).encode()
    return check_positions(raw, tolerance_mas=2)["cases"]["test"]


def test_frozen_controls():
    rows = check_positions(SAMPLE.read_bytes(), tolerance_mas=2)["cases"]
    assert {k: r["decision"] for k, r in rows.items()} == {
        "sky-test": "sky",
        "optic-test": "detector",
        "same-angle": "both",
        "one-turn": "unstable",
        "changing": "neither",
        "short": "insufficient",
    }
    sky = rows["sky-test"]
    assert sky["worst_mas"]["sky"] == pytest.approx(4 / 3)
    assert sky["worst_mas"]["detector"] == pytest.approx(math.hypot(31 + 10, 1 / 3))
    assert rows["optic-test"]["worst_mas"] == {"sky": 40, "detector": 0}
    assert sky["excluded_visits"] == ["v5"]
    assert (sky["rows"], sky["used_visits"], sky["repeated_rows"]) == (6, 4, 1)
    assert rows["one-turn"]["full_outcome"] == "sky"
    assert rows["one-turn"]["without_block"]["n3"]["outcome"] == "both"
    assert rows["short"]["blocks"] == 2
    assert "worst_mas" not in rows["short"]


def test_direct_refits_for_unequal_blocks_and_common_rotation():
    rng = random.Random(1928)
    points = [
        (b, i, rng.uniform(-170, 170), complex(rng.uniform(-10, 10), rng.uniform(-10, 10)))
        for b in range(6)
        for i in range(1 + b)
    ]

    def records(angle):
        lines = []
        for b, i, roll, z in points:
            p = z * cmath.exp(1j * math.radians(angle))
            lines.append(f"check,test,n{b},v{b}-{i},{roll+angle},{p.real},{p.imag},1")
        return lines

    result = evaluate(records(0))
    assert result == evaluate(list(reversed(records(0))))
    repeated = evaluate(records(0) + records(0)[:1] * 8)
    assert repeated["held_out_mas"] == result["held_out_mas"]
    for detector, name in enumerate(("sky", "detector")):
        groups = [
            [
                p / cmath.exp(1j * math.radians(roll * detector))
                for b, _, roll, p in points
                if b == j
            ]
            for j in range(6)
        ]
        for omitted in (None, *range(6)):
            errors = []
            for j, group in enumerate(groups):
                if j == omitted:
                    continue
                train = [sum(g) / len(g) for k, g in enumerate(groups) if k not in (j, omitted)]
                center = sum(train) / len(train)
                errors.append(max(abs(p - center) for p in group))
            where = result["without_block"]
            actual = (
                result["worst_mas"][name]
                if omitted is None
                else where[f"n{omitted}"][f"{name}_mas"]
            )
            assert actual == pytest.approx(max(errors), abs=1e-8)
    assert result["worst_mas"] == evaluate(records(83))["worst_mas"]


def test_repeats_cannot_supply_independent_blocks():
    rows = [f"observation,test,b,v{n},90,10,0,1" for n in range(10)]
    assert evaluate(rows * 8)["decision"] == "insufficient"
    with pytest.raises(ValueError, match="Conflicting"):
        evaluate(rows + ["observation,test,b,v1,90,11,0,1"])


def test_frame_at_exact_boundary_and_signed_roll():
    records = [
        f"observation,test,b{i},v{i},{angle},{x},0,1"
        for i, (angle, x) in enumerate(((0, 10), (90, 10), (180, 10), (-90, 12)))
    ]
    result = evaluate(records)
    assert result["worst_mas"]["sky"] == 2
    assert result["decision"] == "sky"
    raw = HEADER + "\n".join(records).encode()
    below = check_positions(raw, tolerance_mas=1.999)["cases"]["test"]
    assert below["decision"] == "neither"


def test_long_invalid_number():
    with pytest.raises(ValueError, match="decimal"):
        evaluate(["check,test,b,v,0," + "9" * 8000 + "bad,0,1"])


@pytest.mark.parametrize("tolerance", [0, -1, math.inf, math.nan, True])
def test_tolerance(tolerance):
    with pytest.raises(ValueError):
        check_positions(SAMPLE.read_bytes(), tolerance_mas=tolerance)


@pytest.mark.parametrize(
    "bad",
    [
        "simulation,test,d,v,0,0,0,1",
        "check,test,d,v,0,NaN,0,1",
        "check,test,d,v,450,0,0,1",
        "check,test,d,v,1,2,3,yes",
        "check,test,d,v,,,1,0",
        "check,test,d,,0,0,0,1",
        "check,<script>,d,v,0,0,0,1",
        'check,"test,d,v,0,0,0,1',
        "check,test,d,v,0,0,0,1,2",
    ],
)
def test_mixed_or_invalid_rows(bad):
    with pytest.raises(ValueError):
        evaluate(["check,test,b,first,0,1,1,1", bad])


def test_refuse_unbounded_deletion_work():
    with pytest.raises(ValueError, match="256"):
        evaluate([f"check,test,b{n},v{n},0,1,1,1" for n in range(257)])
