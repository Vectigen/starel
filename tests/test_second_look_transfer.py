"""Test paired decisions independently of the headline success rate."""

from pathlib import Path

import pytest

from examples.second_look.replay import verify
from starel.paired import compare
from starel.second_look import check_transfer

SAMPLE = (Path(__file__).parents[1] / "src/starel/second_look/transfer.csv").read_bytes()


def test_reversing_panels_transposes_all_transitions():
    before = check_transfer(SAMPLE, second="exposure", kind="simulation")["cases"]["fit"]
    after = check_transfer(SAMPLE, second="stack", kind="simulation")["cases"]["fit"]
    assert before["first_successes"] == before["second_successes"] == 2
    assert before["retained"] == 0 and before["lost"] == before["gained"] == 2
    assert before["transitions"]["covered"] == {"covered": 0, "rejected": 1, "missed": 1}
    for row in before["transitions"]:
        for col in before["transitions"]:
            assert before["transitions"][row][col] == after["transitions"][col][row]
    assert before["states_with_loss"] == after["states_with_gain"] == 1
    with pytest.raises(ValueError, match="at least two methods"):
        compare(SAMPLE, baseline="fit", candidate="other", second="stack")


def test_recount_public_blend_tables():
    results = verify()["cases"]
    for arm, (retained, lost, gained) in {
        "widen": (786, 128, 127),
        "single": (387, 494, 90),
        "mixture": (722, 104, 86),
    }.items():
        result = results[arm]
        assert result["pairs"] == sum(sum(r.values()) for r in result["transitions"].values())
        assert (result["retained"], result["lost"], result["gained"]) == (retained, lost, gained)
    assert results["widen"]["transitions"]["covered"]["rejected"] == 116


@pytest.mark.parametrize(
    "data,second,kind",
    [
        (SAMPLE, "exposure", "mixed"),
        (SAMPLE, "bad", "observation"),
        (SAMPLE.replace(b"exposure", b"stack"), "stack", "simulation"),
        (SAMPLE.replace(b"warm,1,1500", b"warm,1,500"), "stack", "simulation"),
        (b"\n".join(SAMPLE.splitlines()[:-1]), "stack", "check"),
        (b"\n".join(SAMPLE.splitlines()[:5]), "stack", "check"),
        (SAMPLE + b'fit,"unclosed', "stack", "check"),
    ],
)
def test_transfer_needs_complete_pairs_and_declared_evidence(data, second, kind):
    with pytest.raises(ValueError):
        check_transfer(data, second=second, kind=kind)
