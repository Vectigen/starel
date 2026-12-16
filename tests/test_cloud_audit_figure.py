from examples.cloud_audit.figure import PANEL, figure


def test_committed_figure_uses_archived_results():
    assert (PANEL / "overview.svg").read_text() == figure()
