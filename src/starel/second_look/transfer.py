"""Track successes that disappear even when aggregate yield barely changes."""

from __future__ import annotations

import csv
from typing import Any

from starel.paired import Values, _read

from ._common import KINDS, report

_OUTCOMES = ("covered", "missed", "rejected")


def _status(values: Values) -> str:
    _, covered, _, accepted, _, _ = values
    if not accepted:
        return "rejected"
    return "covered" if covered else "missed"


def check_transfer(raw: bytes, *, second: str, kind: str) -> dict[str, Any]:
    """Count interval and acceptance transitions on exactly matched predictions.

    Parameters
    ----------
    raw
        CSV bytes in the STAREL paired format. A single method is sufficient.
        Match the underlying physical state and draw across both panels.
    second
        Destination panel. The other panel is the reference.
    kind
        Evidence label for the entire file, one of observation, simulation or check.

    Returns
    -------
    dict
        Per-method matrices with reference outcomes on rows and destination
        outcomes on columns. A success requires both acceptance and coverage.
    """
    if kind not in KINDS:
        raise ValueError("Declare the evidence kind for this comparison")
    try:
        data, methods, panels, states, draws = _read(raw, single_method=True)
    except csv.Error as exc:
        raise ValueError("Malformed CSV") from exc
    if second not in panels:
        raise ValueError("Unknown second panel")
    first = next(panel for panel in panels if panel != second)
    matrices = {
        name: {row: dict.fromkeys(_OUTCOMES, 0) for row in _OUTCOMES} for name in sorted(methods)
    }
    losses: dict[str, set[str]] = {name: set() for name in matrices}
    gains: dict[str, set[str]] = {name: set() for name in matrices}
    for (name, panel, state, draw), prediction in data.items():
        if panel != first:
            continue
        before = _status(prediction)
        after = _status(data[name, second, state, draw])
        matrices[name][before][after] += 1
        if before == "covered" and after != "covered":
            losses[name].add(state)
        if before != "covered" and after == "covered":
            gains[name].add(state)

    cases = {}
    for name, counts in matrices.items():
        initial = sum(counts["covered"].values())
        final = sum(row["covered"] for row in counts.values())
        kept = counts["covered"]["covered"]
        cases[name] = {
            "pairs": len(states) * draws,
            "states": len(states),
            "draws_per_state": draws,
            "transitions": counts,
            "first_successes": initial,
            "second_successes": final,
            "retained": kept,
            "lost": initial - kept,
            "gained": final - kept,
            "states_with_loss": len(losses[name]),
            "states_with_gain": len(gains[name]),
        }
    return report(raw, "transfer", kind, cases, first=first, second=second)
