"""Build the offline export, preserving all paired decisions and original precision."""

import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path

from tierra_plus.paired import COLUMNS, compare

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "results" / "blend-transfer" / "decisions.csv"


PHOTONS = SOURCE.parent.parent / "rotation" / "photons.csv"
CASES = (
    "stationary",
    "gaussian",
    "pupil",
    "jitter_small",
    "jitter_large",
    "gain_bound",
    "width_change",
    "unknown_axis",
    "closer",
)


def demo() -> bytes:
    txt = io.StringIO(newline="")
    writer = csv.writer(txt, lineterminator="\n")
    writer.writerow(COLUMNS)
    lookup = {}
    with SOURCE.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = (r["panel"], r["temperature"] + "@" + r["metallicity"], r["draw"])
            data = [*key, r["temperature"], r["estimate"], r["lower"], r["upper"], r["accepted"]]
            lookup[r["arm"], *key] = data
            writer.writerow([r["arm"], *data])
    seen = set()
    with PHOTONS.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            case = r["case"]
            if case not in CASES or not 0 <= float(r["guarded"]) <= 1:
                raise ValueError("Invalid routing case or tail")
            key = (r["panel"], r["temperature"] + "@" + r["metallicity"], r["draw"])
            arm = "mixture" if float(r["guarded"]) <= 0.01 else "single"
            writer.writerow([case, *lookup[arm, *key]])
            seen.add((case, *key))
    if len(seen) != len(CASES) * len(lookup) // 3:
        raise ValueError("Missing optical decisions")
    return txt.getvalue().encode()


def stress(raw: bytes) -> dict:
    """Independent absolute-error means with explicit physical-state deletion."""
    errors = defaultdict(list)
    states = set()
    for r in csv.DictReader(io.StringIO(raw.decode())):
        states.add(r["state"])
        errors[r["arm"], r["panel"], r["state"]].append(
            abs(float(r["estimate"]) - float(r["truth"]))
        )

    def trial(p, omit=None):
        def mean(arm, panel):
            x = [v for s in sorted(states) if s != omit for v in errors[arm, panel, s]]
            return math.fsum(x) / len(x)

        cost = {
            arm: (1 - p) * mean(arm, "single_star") + p * mean(arm, "blend")
            for arm in ("pupil", "stationary", "width_change")
        }
        gain = cost["stationary"] - cost["pupil"]
        loss = cost["width_change"] - cost["pupil"]
        root = gain / loss if loss else None
        return dict(mae=cost, drift_fraction=root if root is not None and 0 <= root <= 1 else None)

    records = []
    for p in [0.05, 0.1, 0.25, 0.5]:
        removed = {k: trial(p, k)["drift_fraction"] for k in sorted(states)}
        roots = [x for x in removed.values() if x is not None]
        records.append(
            dict(
                blend_fraction=p,
                **trial(p),
                omit=removed,
                deletion_range=[min(roots), max(roots)] if roots else None,
                no_unique_root=len(states) - len(roots),
            )
        )
    return {"scenarios": records}


def reference(raw: bytes) -> str:
    obj = {
        "decisions_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "photons_sha256": hashlib.sha256(PHOTONS.read_bytes()).hexdigest(),
        "comparisons": [
            compare(raw, baseline=k, candidate="mixture", second="blend", unit="K")
            for k in ["single", "widen"]
        ]
        + [
            compare(raw, baseline=k, candidate="pupil", second="blend", fraction=0.1, unit="K")
            for k in ["stationary"]
        ]
        + [
            compare(raw, baseline="single", candidate=k, second="blend", fraction=0.1, unit="K")
            for k in CASES
        ],
    }
    return json.dumps(obj, indent=2, allow_nan=False) + "\n"


def render(raw: bytes) -> str:
    text = (HERE / "layout.html").read_text()
    for key, src in [("ENGINE", "compare.cjs"), ("CONTROLS", "controls.js")]:
        text = text.replace("{{" + key + "}}", (HERE / src).read_text().rstrip())
    text = text.replace("{{TEMPLATE}}", json.dumps((HERE / "template.csv").read_text()))
    second = (HERE.parent / "opacity_pairs" / "decisions.csv").read_text()
    text = text.replace("{{OPACITY}}", json.dumps(second).replace("<", "\\u003c"))
    return text.replace("{{DEMO}}", json.dumps(raw.decode()).replace("<", "\\u003c"))


if __name__ == "__main__":
    data = demo()
    (HERE / "reference.json").write_text(reference(data))
    (HERE / "stress.json").write_text(json.dumps(stress(data), indent=2, allow_nan=False) + "\n")
    (HERE / "compare.html").write_text(render(data))
