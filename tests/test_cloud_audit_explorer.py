import json
import re

from examples.cloud_audit.replay import REFERENCE, checked_summary


def test_explorer_only_uses_archived_trials():
    panel = REFERENCE / "rotation"
    html = (panel / "explorer.html").read_text()
    cases = checked_summary(panel)["cases"]
    embed = json.loads(html.split('type="application/json">')[1].split("</script>")[0])
    assert set(embed) == set(cases) == set(re.findall(r'<option value="([^"]+)"', html))
    for name, methods in embed.items():
        assert set(methods) == {"nominal", "guarded"}
        for key, stats in methods.items():
            actual = cases[name][key]
            assert stats["absolute_shift_k"] == actual["absolute_shift_k"]
            for s in ("single_star", "blend"):
                for metric, x in stats[s].items():
                    assert x == actual[s][metric]
