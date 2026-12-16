"""Draw-wise contrast reported in the rotation results."""

import csv
from collections import defaultdict
from statistics import fmean

import pytest

from examples.cloud_audit.probe import ARCHIVE, LEVEL, load_trials
from examples.cloud_audit.replay import REFERENCE


def test_matched_draw_effect():
    rows = load_trials(ARCHIVE)
    errors = defaultdict(list)
    with (REFERENCE / "rotation/photons.csv").open() as f:
        for record in csv.DictReader(f):
            if record["case"] not in ("stationary", "pupil") or record["panel"] != "blend":
                continue
            name = record["case"]
            arm = "mixture" if float(record["guarded"]) <= LEVEL else "single"
            row = rows["blend", arm][len(errors[name])]
            assert (row.draw, row.temperature, row.metallicity) == (
                int(record["draw"]),
                int(record["temperature"]),
                float(record["metallicity"]),
            )
            errors[name].append(abs(row.temperature - row.estimate))
    differences = [
        fmean(errors["stationary"][i : i + 36]) - fmean(errors["pupil"][i : i + 36])
        for i in range(0, 1152, 36)
    ]
    assert min(differences) == pytest.approx(2.22, abs=0.005)
    assert max(differences) == pytest.approx(29.20, abs=0.005)
    assert fmean(differences) == pytest.approx(17.33582823, abs=1e-7)
