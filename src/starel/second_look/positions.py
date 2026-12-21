"""Compare a stationary sky offset and a feature fixed to the detector."""

from __future__ import annotations

import cmath
import math
import re
from dataclasses import dataclass
from typing import Any

from ._common import identifier, report, rows

_COLUMNS = "block,visit,roll_deg,east_mas,north_mas,use"


@dataclass(frozen=True)
class _Visit:
    block: str
    roll: float
    sky: complex
    use: bool


def _number(value: str, limit: float) -> float:
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value):
        raise ValueError("Use decimal values for roll and both offsets")
    x = float(value)
    if not abs(x) <= limit:
        raise ValueError(f"Absolute value exceeds {limit:g}")
    return x


def _read_visits(records: list[list[str]]) -> dict[str, _Visit]:
    visits: dict[str, _Visit] = {}
    for block, key, roll, east, north, use in records:
        identifier(block)
        identifier(key)
        if use not in {"0", "1"}:
            raise ValueError("Set use to 0 or 1 for each visit")
        if use == "0" and not any((roll, east, north)):
            roll = east = north = "0"
        position = complex(_number(east, 1e6), _number(north, 1e6))
        visit = _Visit(block, _number(roll, 360) % 360, position, use == "1")
        if visits.setdefault(key, visit) != visit:
            raise ValueError(f"Conflicting records for visit {key}. Supply one joint fit.")
    return visits


def _sum(values: list[complex]) -> complex:
    return complex(math.fsum(v.real for v in values), math.fsum(v.imag for v in values))


class _Frame:
    """Each block gets one vote in the fit, regardless of its visit count."""

    def __init__(self, blocks: dict[str, list[complex]]) -> None:
        self.blocks = blocks
        self.means = {b: _sum(v) / len(v) for b, v in blocks.items()}
        self.total = _sum(list(self.means.values()))

    def residuals(self, drop: str | None = None) -> dict[str, float]:
        total = self.total
        count = len(self.blocks)
        if drop is not None:
            total -= self.means[drop]
            count -= 1
        result = {}
        for block, offsets in self.blocks.items():
            if block == drop:
                continue
            prediction = (total - self.means[block]) / (count - 1)
            # Keep quarter-turn roundoff from deciding equality at the tolerance.
            result[block] = round(max(abs(x - prediction) for x in offsets), 9)
        return result


def _outcome(sky: float, detector: float, limit: float) -> str:
    if sky <= limit:
        return "both" if detector <= limit else "sky"
    return "detector" if detector <= limit else "neither"


def _compare(records: list[list[str]], limit: float) -> dict[str, Any]:
    visits = _read_visits(records)
    sky: dict[str, list[complex]] = {}
    detector: dict[str, list[complex]] = {}
    excluded = []
    for key, visit in sorted(visits.items()):
        if not visit.use:
            excluded.append(key)
            continue
        sky.setdefault(visit.block, []).append(visit.sky)
        rotated = visit.sky * cmath.rect(1.0, -math.radians(visit.roll))
        detector.setdefault(visit.block, []).append(rotated)

    result: dict[str, Any] = {
        "rows": len(records),
        "repeated_rows": len(records) - len(visits),
        "excluded_visits": excluded,
        "used_visits": len(visits) - len(excluded),
        "blocks": len(sky),
        "decision": "insufficient",
    }
    if len(sky) < 3:
        return result
    if len(sky) > 256:
        raise ValueError("At most 256 usable blocks per case for the deletion check")

    frames = {"sky": _Frame(sky), "detector": _Frame(detector)}
    errors = {name: frame.residuals() for name, frame in frames.items()}
    worst = {name: max(values.values()) for name, values in errors.items()}
    decision = _outcome(worst["sky"], worst["detector"], limit)
    deletions = {}
    for block in sorted(sky):
        s = max(frames["sky"].residuals(block).values())
        d = max(frames["detector"].residuals(block).values())
        deletions[block] = {"sky_mas": s, "detector_mas": d, "outcome": _outcome(s, d, limit)}
    result.update(
        held_out_mas=errors,
        worst_mas=worst,
        full_outcome=decision,
        without_block=deletions,
        decision=decision,
    )
    if decision in {"sky", "detector"} and any(
        row["outcome"] != decision for row in deletions.values()
    ):
        result["decision"] = "unstable"
    return result


def check_positions(raw: bytes, *, tolerance_mas: float) -> dict[str, Any]:
    """Predict held-out relative positions in two frames and omit each block in turn.

    Parameters
    ----------
    raw
        UTF-8 CSV bytes. Supply a signed two-dimensional offset for each joint
        visit fit. Roll rotates parity-corrected detector axes into east and north.
    tolerance_mas
        Maximum permitted radial prediction error in milliarcseconds. Choose
        on external controls. This is a tolerance, not a standard deviation.

    Returns
    -------
    dict
        Report with counts, frame comparisons and deletion diagnostics by case.
        A frame preference cannot establish companionship or binding.
    """
    if isinstance(tolerance_mas, bool) or not 1e-6 <= tolerance_mas <= 1e6:
        raise ValueError("Set tolerance_mas between 0.000001 and 1000000 mas")
    kind, records = rows(raw, _COLUMNS)
    cases = {key: _compare(value, tolerance_mas) for key, value in sorted(records.items())}
    return report(raw, "positions", kind, cases, tolerance_mas=float(tolerance_mas))
