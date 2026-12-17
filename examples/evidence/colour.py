"""Replay the paired Bobcat colour experiment with separate marginal likelihoods."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from examples.cloud_audit.__main__ import ROOT, sha
from examples.cloud_audit.bobcat import BANDS, COORDS, SHA256, load_bobcat
from examples.cloud_audit.experiment import CAP, DRAWS, SIGMA
from examples.cloud_audit.mixture import PRIMARY, bank, crps
from examples.cloud_audit.panels import blend_magnitudes, load_library
from examples.cloud_audit.transfer import SOURCES, STATES, decision

from .rules import estimates, export, marginal, policies, score

OLD = ROOT / "examples/results/blend-transfer"


def colours(obs, models):
    delta = obs[:, None, None, :] - models
    delta -= delta.mean(axis=-1, keepdims=True)
    chi2 = np.einsum("ijkl,ijkl->ijk", delta, delta) / SIGMA**2
    z, post = marginal(-0.5 * chi2)
    return z, post, chi2.min(axis=(1, 2))


def reproduce(rows):
    expected = {}
    with (OLD / "decisions.csv").open() as f:
        for v in csv.DictReader(f):
            if v["arm"] == "widen":
                continue
            arm = "single" if v["arm"] == "single" else "average50"
            state = v["temperature"] + "_" + v["metallicity"]
            expected[arm, v["panel"], state, int(v["draw"])] = [
                float(v[m]) for m in ("temperature", "estimate", "lower", "upper", "accepted")
            ]
    chosen = [r for r in rows if r[0] in ("single", "average50")]
    if {r[:4] for r in chosen} != expected.keys() or len(chosen) != len(expected):
        raise ValueError("Reference panel mismatch")
    a = np.array([r[4:] for r in chosen])
    b = np.array([expected[r[:4]] for r in chosen])
    np.testing.assert_allclose(a, b, atol=1e-8, rtol=0)
    return dict(rows=len(chosen), max_difference=float(abs(a - b).max()))


def run(diamondback, bobcat):
    lib = load_library(diamondback)
    bob = load_bobcat(bobcat)
    n = len(STATES)
    truth = np.array([t for t, _ in STATES])
    cal = lib.panel(100, 0)[-n:]
    solo = bob[-n:]
    cool = bob[[COORDS.index((t - 300, z)) for t, z in STATES]]
    blends = blend_magnitudes(solo, cool, 0.25)
    single = bank(lib, False)[0]
    binary = bank(lib, True)[0][:, single.shape[1] :]
    rows, ratios = [], []
    stats = {}
    for draw in range(DRAWS):
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261217, 2, draw])))
        cn, tn = rng.standard_normal((2, n, len(BANDS))) * SIGMA
        obs = np.vstack([cal + cn, solo + tn, blends + tn])
        z0, p0, m0 = colours(obs, single)
        z1, p1, m1 = colours(obs, binary)
        for j, panel in enumerate(SOURCES, 1):
            for i, (t, z) in enumerate(STATES, start=n * j):
                ratios.append((panel, f"{t}_{z}", draw, z1[i] - z0[i]))
        for arm, w, hard in policies(z1 - z0):
            post = p0 * (1 - w[:, None]) + p1 * w[:, None]
            mean, lo, hi, cdf = estimates(PRIMARY, post)
            distances = crps(cdf, np.tile(truth, 3))
            residual = np.where(w > 0, m1, m0) if hard else np.minimum(m0, m1)
            limit = np.quantile(residual[:n], 0.90, method="higher")
            keep = (residual <= limit) & (hi - lo <= CAP)
            for j, panel in enumerate(SOURCES, 1):
                for i, (t, z) in enumerate(STATES, start=n * j):
                    rows.append(
                        (arm, panel, f"{t}_{z}", draw, t, mean[i], lo[i], hi[i], int(keep[i]))
                    )
                    stats.setdefault((panel, arm), []).append((distances[i], w[i]))
    checked = reproduce(rows)
    results, tables = score(rows, ratios)
    gate = json.loads((OLD / "summary.json").read_text())["panels"]
    for (panel, arm), values in stats.items():
        v = results[arm][panel]
        v["crps_k"], v["mean_binary_weight"] = np.mean(values, axis=0).tolist()
        if arm == "select50":
            gate[panel]["mixture"] = dict(
                mean_absolute_error_k=v["mae"],
                joint_yield=v["yield"],
                crps_k=v["crps_k"],
                passes=v["acceptance"] >= 0.70 and (v["conditional_coverage"] or 0) >= 0.85,
            )
    return (
        dict(
            methods=results,
            original_replay=checked,
            select50_checks=decision(gate),
            inputs=dict(
                lib.provenance,
                bobcat_sha256=SHA256,
                design=sha(ROOT / "docs/evolution-evidence-protocol.md"),
            ),
        ),
        tables,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diamondback", type=Path, required=True)
    parser.add_argument("--bobcat", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result, data = run(args.diamondback, args.bobcat)
    export(args.output, result, data)
    print(result["original_replay"], result["select50_checks"])
