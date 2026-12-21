"""Compare paired predictions across two equally sampled experimental panels."""

from __future__ import annotations

import csv
import hashlib
import io
import math
import re
from collections import defaultdict
from collections.abc import Iterable
from itertools import accumulate
from typing import Any

COLUMNS = ("arm", "panel", "state", "draw", "truth", "estimate", "lower", "upper", "accepted")
METRICS = ("mae", "yield", "miss", "acceptance", "width")
LIMIT = 16 * 1024**2
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?")
Key = tuple[str, str, str, str]
Values = tuple[float, ...]


def _number(text: str, line: int) -> float:
    if not NUMBER.fullmatch(text) or not abs(float(text)) <= 1e100:
        raise ValueError(f"Row {line} needs finite decimal numbers of magnitude ≤ 1e100")
    return float(text)


def _read(
    raw: bytes, *, single_method: bool = False
) -> tuple[dict[Key, Values], list[str], list[str], list[str], int]:
    if len(raw) > LIMIT:
        raise ValueError("Maximum file size is 16 MiB")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(next(reader, [])) != COLUMNS:
        raise ValueError("Expected header " + ",".join(COLUMNS))
    data: dict[Key, Values] = {}
    truth: dict[str, float] = {}
    panels: dict[str, None] = {}
    arms: dict[str, None] = {}
    keys: dict[str, set[str]] = defaultdict(set)
    for line, row in enumerate(reader, 2):
        if not row:
            continue
        if len(row) != 9 or row[-1] not in ("0", "1"):
            raise ValueError(f"Row {line} needs nine fields and accepted equal to 0 or 1")
        arm, panel, state, draw = row[:4]
        for name in row[:4]:
            if not name or name.strip() != name or re.search(r"[\x00-\x1f\x7f]", name):
                raise ValueError(f"Invalid identifier on row {line}")
        key = (arm, panel, state, draw)
        if key in data:
            raise ValueError(f"Repeated prediction on row {line}")
        y, p, lo, hi = (_number(x, line) for x in row[4:8])
        if lo > hi:
            raise ValueError(f"Reversed interval on row {line}")
        if truth.setdefault(state, y) != y:
            raise ValueError(f"Changed truth for state on row {line}")
        accepted = int(row[-1])
        covered = accepted * int(lo <= y <= hi)
        data[key] = (abs(p - y), covered, accepted - covered, accepted, hi - lo, p)
        arms[arm] = panels[panel] = None
        keys[state].add(draw)
    if len(panels) != 2 or (len(arms) < 2 and not single_method) or len(keys) < 2:
        if single_method:
            raise ValueError("Supply exactly two panels and at least two states")
        raise ValueError("Supply exactly two panels, at least two methods and two states")
    counts = {len(group) for group in keys.values()}
    if len(counts) != 1 or len(data) != len(arms) * 2 * len(keys) * max(counts):
        raise ValueError("Missing paired predictions or unequal draw counts across states")
    return data, list(arms), list(panels), list(keys), max(counts)


def _root(d0: float, d1: float) -> tuple[str, float | None]:
    if d0 == d1 == 0:
        return "tie", None
    if d0 == 0:
        return "endpoint", 0.0
    if d1 == 0:
        return "endpoint", 1.0
    if (d0 < 0) == (d1 < 0):
        return ("lower" if d0 < 0 else "higher"), None
    return "crossing", d0 / (d0 - d1)


def _delete_one(series: list[float]) -> list[float]:
    left = list(accumulate(series, initial=0.0))
    right = list(accumulate(reversed(series), initial=0.0))
    return [left[i] + right[len(series) - 1 - i] for i in range(len(series))]


def _sensitivity(rows: list[list[float]]) -> dict[str, Any]:
    kind, p = _root(*(math.fsum(r) for r in rows))
    roots = []
    for a, b in zip(*(_delete_one(r) for r in rows), strict=True):
        _, q = _root(a, b)
        if q is not None:
            roots.append(q)
    return {
        "kind": kind,
        "fraction": p,
        "deletion_range": [min(roots), max(roots)] if roots else None,
        "no_unique_root": len(rows[0]) - len(roots),
    }


def _metrics(values: Iterable[float]) -> dict[str, float | None]:
    metrics: dict[str, float | None] = dict(zip(METRICS, values, strict=True))
    keep = metrics["acceptance"]
    metrics["conditional_coverage"] = (metrics["yield"] or 0.0) / keep if keep else None
    return metrics


def compare(
    raw: bytes, *, baseline: str, candidate: str, second: str, fraction: float = 0.5, unit: str = ""
) -> dict[str, Any]:
    """Return endpoint means, the specified mixture and state-deletion checks.

    Fractions refer to all attempted trials in the second panel. Each interval
    must concern the same target and have the same nominal level. The caller
    is responsible for the physical interpretation of the state and draw IDs.
    """
    try:
        data, arms, panels, states, n = _read(raw)
    except csv.Error as exc:
        raise ValueError("Malformed CSV") from exc
    if not 0 <= fraction <= 1:
        raise ValueError("Fraction must lie in [0, 1]")
    if baseline == candidate or not {baseline, candidate} <= set(arms):
        raise ValueError("Select two distinct methods in the CSV")
    if second not in panels:
        raise ValueError("Unknown second panel")
    panels = [next(k for k in panels if k != second), second]
    paired: dict[tuple[str, str], list[Values]] = defaultdict(list)
    groups: dict[tuple[str, str], list[Values]] = defaultdict(list)
    for (arm, panel, state, draw), v in data.items():
        if arm == baseline:
            other = data[candidate, panel, state, draw]
            paired[panel, state].append(tuple(b - a for a, b in zip(v, other, strict=True)))
        if arm in (baseline, candidate):
            groups[arm, panel].append(v[:-1])

    def method(arm: str) -> dict[str, Any]:
        means = [
            [math.fsum(x) / (n * len(states)) for x in zip(*groups[arm, k], strict=True)]
            for k in panels
        ]
        mixed = [(1 - fraction) * a + fraction * b for a, b in zip(*means, strict=True)]
        change = math.fsum(
            abs(v[-1] - data[arm, second, s, d][-1])
            for (a, k, s, d), v in data.items()
            if a == arm and k == panels[0]
        ) / (n * len(states))
        return {
            "name": arm,
            "mean_paired_change": change,
            "endpoints": [_metrics(v) for v in means],
            "mixed": _metrics(mixed),
        }

    return {
        "schema": "tierra.paired.v1",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "unit": unit,
        "panels": panels,
        "fraction": fraction,
        "states": len(states),
        "draws": n,
        "rows": len(data),
        "baseline": method(baseline),
        "candidate": method(candidate),
        "crossings": {
            name: _sensitivity(
                [[math.fsum(v[i] for v in paired[k, s]) for s in states] for k in panels]
            )
            for i, name in enumerate(METRICS)
        },
    }


def from_samples(
    rows: Iterable[tuple[str, str, str, str, float, Iterable[float], bool]],
    *,
    level: float = 0.90,
) -> bytes:
    """Convert labelled, equally weighted scalar posterior draws to a validated CSV.

    Each tuple contains method, panel, state, noise draw ID, truth, posterior
    samples and an explicit acceptance flag. The estimate is the median and
    the interval is central with the requested nominal level. Resample weighted
    posteriors externally before using this interface.
    """
    import numpy as np

    if not 0 < level < 1:
        raise ValueError("Choose a level strictly between 0 and 1")
    tail = (1 - level) / 2
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(COLUMNS)
    for idx, (arm, panel, state, draw, y, posterior, accepted) in enumerate(rows, 1):
        if not all(isinstance(k, str) for k in (arm, panel, state, draw)):
            raise ValueError(f"Row {idx} needs string identifiers")
        if not isinstance(accepted, (bool, np.bool_)):
            raise ValueError(f"Row {idx} needs a boolean acceptance flag")
        samples = np.asarray(list(posterior), dtype=float)
        if samples.ndim != 1 or len(samples) < 2 or not np.isfinite(samples).all():
            raise ValueError(f"Row {idx} needs at least two finite scalar samples")
        lo, point, hi = np.quantile(samples, [tail, 0.5, 1 - tail], method="linear")
        writer.writerow(
            [arm, panel, state, draw, float(y), float(point), float(lo), float(hi), int(accepted)]
        )
        if buffer.tell() > LIMIT:
            raise ValueError("Maximum file size is 16 MiB")
    raw = buffer.getvalue().encode()
    _read(raw)
    return raw
