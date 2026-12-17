"""Re-run the count experiments without network access in the standard suite."""

import pytest

from examples.cloud_audit import probe, rotation, stress
from examples.cloud_audit.__main__ import export
from examples.cloud_audit.replay import REFERENCE, checked_summary, compare, compare_table


@pytest.mark.parametrize(
    ("folder", "run"),
    (
        ("optical-probe", probe.evaluate),
        ("receiver-stress", stress.evaluate),
        ("rotation", rotation.evaluate),
    ),
)
def test_count_experiments_replay_on_shipped_transfer(folder, run, tmp_path):
    report, counts = run(REFERENCE / "blend-transfer")
    export(tmp_path / folder, report, {"photons.csv": counts})
    expected = checked_summary(REFERENCE / folder)
    actual = checked_summary(tmp_path / folder)
    expected.pop("table_sha256")
    actual.pop("table_sha256")
    compare(expected, actual)
    compare_table(REFERENCE / folder / "photons.csv", tmp_path / folder / "photons.csv")
