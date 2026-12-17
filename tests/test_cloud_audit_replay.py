import pytest

from examples.cloud_audit.replay import REFERENCE, STUDIES, checked_summary, compare, compare_table


def test_all_archived_tables_are_bound_to_reports():
    for name in STUDIES:
        assert checked_summary(REFERENCE / name)["schema_version"] == 1


def test_replay_rejects_flag_or_threshold_changes_and_truncation(tmp_path):
    for x, y in ((True, 1), (False, True), (0.2, 0.3), ({"a": 1}, {"b": 1})):
        with pytest.raises(ValueError):
            compare(x, y)
    a, b = tmp_path / "left", tmp_path / "right"
    a.write_text("x,y\n1,0.1\n")
    b.write_text("x,y\n1,0.10000000001\n")
    compare_table(a, b)
    for bad in ("x,y\n", "x,y\n0,0.1\n", "x,y\n1,0.11\n"):
        b.write_text(bad)
        with pytest.raises(ValueError):
            compare_table(a, b)
