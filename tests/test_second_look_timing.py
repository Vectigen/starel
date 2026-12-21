"""Clock, integration and missing-data controls for station event brackets."""

import itertools
from pathlib import Path

import pytest

from starel.second_look.timing import check_timing

SAMPLE = Path(__file__).parents[1] / "src/starel/second_look/timing.csv"
HEADER = SAMPLE.read_bytes().splitlines()[0] + b"\n"


def case(*rows):
    data = "\n".join(f"check,p1,{row}" for row in rows)
    return check_timing(HEADER + data.encode())["cases"]["p1"]


def test_simulated_stations():
    results = check_timing(SAMPLE.read_bytes())["cases"]
    assert results["clean"]["window_ms"] == {"fade": [89, 98], "drift": [109, 118]}
    assert results["clean"]["drift_minus_fade_ms"] == [11, 29]
    assert results["clock"]["drift_minus_fade_ms"] == [-39, -21]
    assert results["touch"]["drift_minus_fade_ms"] == [0, 11]
    assert results["uncertain"]["window_ms"]["fade"] == [77.5, 107.5]
    assert {k: v["decision"] for k, v in results.items()} == {
        "clean": "fade_first",
        "clock": "drift_first",
        "touch": "overlap",
        "uncertain": "overlap",
        "gap": "unknown",
    }


def test_all_endpoints_and_clock_extremes():
    def possibilities(stamp, t1, t2, width, correction, error):
        relative = {"start": (0, width), "mid": (-width / 2, width / 2), "end": (-width, 0)}
        return [
            t + dt + correction + e
            for t, dt, e in itertools.product((t1, t2), relative[stamp], (-error, error))
        ]

    for a, b in itertools.product(("start", "mid", "end"), repeat=2):
        result = case(f"drift,11,23,{a},7,-5,1", f"fade,-9,0,{b},5,3,2")
        values = [
            drift - fade
            for drift in possibilities(a, 11, 23, 7, -5, 1)
            for fade in possibilities(b, -9, 0, 5, 3, 2)
        ]
        assert result["drift_minus_fade_ms"] == [min(values), max(values)]


@pytest.mark.parametrize("field", range(1, 7))
def test_missing_is_unknown(field):
    drift = "drift,10,20,start,1,0,2".split(",")
    drift[field] = ""
    result = case(",".join(drift), "fade,0,5,start,1,0,0")
    assert result["decision"] == "unknown"
    assert result["missing_or_incomplete"] == ["drift"]
    assert result["window_ms"] == {"fade": [0, 6], "drift": None}
    assert result["drift_minus_fade_ms"] is None


def test_only_one_event_or_gap_straddling_other_event():
    result = case("fade,0,5,mid,0,0,0")
    assert result["decision"] == "unknown"
    assert result["missing_or_incomplete"] == ["drift"]
    result = case("fade,0,50000,start,1,0,0", "drift,300,310,start,1,0,1")
    assert result["decision"] == "overlap"


@pytest.mark.parametrize(
    "bad",
    [
        "drift,10,20,start,1,0,2",
        "fades,10,20,start,1,0,2",
        "fade,10,20,UTC,1,0,2",
        "fade,20,10,end,1,0,2",
        "fade,10,10,start,1,0,2",
        "fade,10,20,start,1,0,-1",
        "fade,10,20,start,-1,0,1",
        "fade,10,20,mid,1,1.3,0",
        "fade,10,20,mid,1,0,NaN",
    ],
)
def test_conflicting_or_invalid_rows(bad):
    with pytest.raises(ValueError):
        case("drift,10,20,start,1,0,2", bad)
