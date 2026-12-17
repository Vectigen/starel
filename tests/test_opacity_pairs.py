"""Check the retained intervention experiment from the decisions alone."""

import json

import numpy as np
import pytest

from examples.opacity_pairs.experiment import HERE, fits, radius, select_channels, summarize
from examples.opacity_pairs.fetch import files


@pytest.mark.parametrize("prefix,replaced", [("", 326), ("noise_free_", 318)])
def test_external_decisions(prefix, replaced):
    saved = json.loads((HERE / (prefix + "summary.json")).read_text())
    inputs = saved.pop("matching")
    score = summarize((HERE / (prefix + "decisions.csv")).read_bytes())
    assert score["criteria"] == saved["criteria"]
    assert not score["passes"]
    assert all(v > 0 for v in score["perturbed_differences"])
    assert score["matched_vs_pooled"]["crossings"]["mae"]["no_unique_root"] == 512
    assert score["matched_vs_pooled"]["sha256"] == saved["matched_vs_pooled"]["sha256"]
    for arm, v in score["methods"].items():
        target = saved["methods"][arm]
        assert v["mean_shift"] == pytest.approx(target["mean_shift"], abs=1.0e-12)
        for panel in ("clean", "perturbed"):
            assert v[panel]["covered"] == target[panel]["covered"]
            assert v[panel]["mae"] == pytest.approx(target[panel]["mae"], abs=1.0e-12)
    assert inputs["unique_states"] == 1792
    assert len(inputs["omitted_blocks"]) == 92
    assert sum(v["replaced"] for v in inputs["quality"].values()) == replaced
    assert len(set(files())) == 26
    assert set(json.loads((HERE / "shards.json").read_text())) == set(files())
    if not prefix:
        assert sum(v["missing"] for v in inputs["quality"].values()) == 56912


def test_blocks_are_selected_only_by_training():
    train = np.ones((4, 60))
    train[1, 21] = np.nan
    keep, med = select_channels(train)
    assert keep.sum() == 40
    assert not keep[20:40].any()
    assert np.array_equal(med, np.ones(40))
    with pytest.raises(ValueError):
        select_channels(train[:, 20:40])


def test_duplicate_view_has_no_penalty():
    x = np.arange(30.0).reshape(10, 3)
    model = fits(x, x, x[:, 0])
    for arm in ["clean_only", "matched"]:
        np.testing.assert_allclose(model(arm, x), model("pooled", x))
    assert np.all(model("constant", x) == x[:, 0].mean())
    assert radius(np.arange(1, 257)) == 232
    with pytest.raises(ValueError):
        radius(np.array([1.0, 2.0]))
