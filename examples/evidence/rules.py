"""Compare hard choices and posterior averages at fixed prior odds."""

import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np

from tierra_plus.paired import COLUMNS, compare


def marginal(loglike):
    """Uniform prior over temperature/mass nodes and within each node's settings."""
    x = np.asarray(loglike, dtype=float)
    if x.ndim != 3 or min(x.shape) < 1 or not np.isfinite(x).all():
        raise ValueError("Expected finite object × primary × nuisance log likelihoods")
    peak = x.max(axis=(1, 2))
    weights = np.exp(x - peak[:, None, None]).mean(axis=2)
    z = peak + np.log(weights.mean(axis=1))
    return z, weights / weights.sum(axis=1, keepdims=True)


def policies(log_bf):
    """Return posterior binary weights and whether a decision selects a pure fit."""
    d = np.asarray(log_bf, dtype=float)
    if d.ndim != 1 or not np.isfinite(d).all():
        raise ValueError("Expected finite binary minus single log evidences")
    yield "single", np.zeros_like(d), True
    yield "binary", np.ones_like(d), True
    for label, cut in [("50", 0.0), ("10", np.log(9.0))]:
        yield "select" + label, (d > cut).astype(float), True
        yield "average" + label, np.exp(-np.logaddexp(0.0, cut - d)), False


def estimates(primary, post):
    """Weighted quantiles without resampling. Return CDF in sorted temperature order."""
    order = np.argsort(primary, kind="stable")
    t = primary[order]
    cdf = np.cumsum(post[:, order], axis=1)
    if not (np.isfinite(t).all() and np.all(post >= 0) and np.allclose(cdf[:, -1], 1)):
        raise ValueError("Invalid posterior")
    cdf[:, -1] = 1.0
    return post @ primary, t[(cdf >= 0.05).argmax(axis=1)], t[(cdf >= 0.95).argmax(axis=1)], cdf


def table(header, rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue().encode()


def score(rows, ratios):
    """Use the same paired contract as the public comparison tool."""
    raw = table(COLUMNS, rows)
    methods = sorted({row[0] for row in rows} - {"single"})
    summary = {}
    for method in methods:
        report = compare(raw, baseline="single", candidate=method, second="blend", unit="K")
        single, blend = report["candidate"]["endpoints"]
        summary[method] = dict(single_star=single, blend=blend, crossings=report["crossings"])
        if "single" not in summary:
            single, blend = report["baseline"]["endpoints"]
            summary["single"] = dict(single_star=single, blend=blend)
    odds = table(("panel", "state", "draw", "log_bf_binary_over_single"), ratios)
    return summary, {"paired.csv.gz": raw, "log_bf.csv.gz": odds}


def export(path: Path, summary, tables):
    path.mkdir(parents=True, exist_ok=False)
    checks = {}
    for name, raw in tables.items():
        # Hash the decompressed CSV, independent of the local zlib version.
        checks[name] = hashlib.sha256(raw).hexdigest()
        (path / name).write_bytes(gzip.compress(raw, mtime=0))
    (path / "summary.json").write_text(
        json.dumps(dict(summary, csv_sha256=checks), indent=2, allow_nan=False, sort_keys=True)
        + "\n",
        encoding="utf8",
    )
