"""Compare finite spectral libraries with a user-specified residual limit."""

import json
import math
from dataclasses import asdict
from pathlib import Path
from typing import Any

from tierra_plus.evidence import _holdout, fit


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return data


def assess(path: Path, max_chi2: float) -> dict[str, Any]:
    """Return normalized model scores at equal model odds with a separate fit gate."""
    if not math.isfinite(max_chi2) or max_chi2 < 0:
        raise ValueError("Expected a finite nonnegative residual limit")
    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    if not isinstance(doc, dict) or set(doc) != {"bands", "observed", "covariance", "models"}:
        raise ValueError("Expected bands, observed, covariance and models")
    labels = doc["bands"]
    if (
        not isinstance(labels, list)
        or len(labels) < 2
        or not all(isinstance(s, str) and s.strip() for s in labels)
        or len(set(labels)) != len(labels)
        or not isinstance(doc["observed"], list)
        or len(labels) != len(doc["observed"])
    ):
        raise ValueError("Provide a distinct name for each of at least two bands")
    models = doc["models"]
    if not isinstance(models, dict) or len(models) < 2:
        raise ValueError("Provide at least two named models")
    scores: dict[str, Any] = {}
    for name, m in models.items():
        if not name.strip() or not isinstance(m, dict) or set(m) != {"predictions", "prior"}:
            raise ValueError("Each named model requires predictions and prior")
        args = (doc["observed"], doc["covariance"], m["predictions"], m["prior"])
        try:
            result = fit(*args)
            omitted = _holdout(*args, joint=result)
        except (TypeError, OverflowError, ValueError) as exc:
            raise ValueError(f"Invalid data for {name}: {exc}") from exc
        scores[name] = {
            "log_evidence": result.log_evidence,
            "min_chi2": result.min_chi2,
            "adequate": result.min_chi2 <= max_chi2,
            "withheld": dict(zip(labels, map(asdict, omitted), strict=True)),
            "sum_log_predictive": sum(row.log_density for row in omitted),
        }
    order = sorted(scores, key=lambda k: scores[k]["log_evidence"], reverse=True)
    first, second = (scores[k] for k in order[:2])
    margin = first["log_evidence"] - second["log_evidence"]
    return {
        "models": scores,
        "max_chi2": max_chi2,
        "log_margin": margin,
        "choice": (
            order[0] if first["adequate"] and not math.isclose(margin, 0, abs_tol=1e-12) else None
        ),
    }
