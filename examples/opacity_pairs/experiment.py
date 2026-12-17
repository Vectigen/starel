"""Small matched intervention study using only externally generated simulations."""

import argparse
import csv
import io
import json
import math
from pathlib import Path

import numpy as np

from examples.opacity_pairs.fetch import HERE, TEST, TRAIN, digest, filekey, files
from tierra_plus.paired import COLUMNS, compare

ARMS = ("constant", "clean_only", "pooled", "matched", "shifted")
SHARDS = (7773, 7774, 7775, 7776)
PANELS = ("clean", "perturbed")


def select_channels(training):
    complete = np.isfinite(training).all(axis=0).reshape(-1, 20).all(axis=1)
    good = np.repeat(complete, 20)
    if not good.any():
        raise ValueError("No complete training blocks")
    return good, np.median(training[:, good], axis=0)


def data(cache, strict=False, noise_free=False):
    import h5py

    expected = json.loads((HERE / "shards.json").read_text())
    if set(expected) != set(files()):
        raise ValueError("Wrong cohort")
    grid = None
    names = None
    out = {}
    quality = {}
    training = []
    for panel in TRAIN:
        for i in range(8):
            k = filekey(panel, i)
            if digest(cache / k) != expected[k]:
                raise ValueError("Unexpected training input")
            with h5py.File(cache / k, "r") as f:
                training.append(f["spectra"][:].astype(float))
    good, medians = select_channels(np.concatenate(training))
    del training
    if noise_free:
        if strict:
            raise ValueError("Choose only one mode")
        clean = []
        for panel in TRAIN:
            for i in range(8):
                with h5py.File(cache / filekey(panel, i), "r") as f:
                    clean.append(f["spectra_clean"][:].astype(float)[:, good])
        v = np.concatenate(clean)
        medians = np.nanmedian(np.where(np.isfinite(v), v, np.nan), axis=0)
        if not np.all(np.isfinite(medians)):
            raise ValueError("No finite noise-free training value")
        del v, clean
    for k in files():
        path = cache / k
        if digest(path) != expected[k]:
            raise ValueError(f"Shard mismatch {k}")
        with h5py.File(path, "r") as f:
            x = f["spectra"][:].astype(float)
            noiseless = f["spectra_clean"][:].astype(float)
            sigma = f["error_bars"][:].astype(float)
            p = f["params"][:, :16]
            a = f["nu_grid"][:]
            columns = f["param_names"][:16].astype(str).tolist()
        if grid is None:
            grid = a
        if names is None:
            names = columns
        if names != columns or not np.array_equal(grid, a):
            raise ValueError(f"Axes differ {k}")
        if (
            x.shape != (128, 10000)
            or noiseless.shape != x.shape
            or sigma.shape != x.shape
            or p.shape != (128, 16)
            or not all(np.isfinite(v).all() for v in (p, a))
            or (
                strict
                and (
                    np.any(sigma <= 0)
                    or not all(np.isfinite(v).all() for v in (x, sigma, noiseless))
                )
            )
        ):
            raise ValueError(f"Shape, finiteness or uncertainty failure {k}")
        use = np.ones(10000, dtype=bool) if strict else good
        bad = ~np.isfinite(noiseless if noise_free else x)
        quality[k] = dict(
            missing=int(bad.sum()),
            affected=int(bad.any(axis=1).sum()),
            replaced=int(bad[:, use].sum()),
        )
        valid = np.isfinite(x) & np.isfinite(noiseless) & np.isfinite(sigma) & (sigma > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            residual = np.where(valid, (x - noiseless) / sigma, np.nan)[:, use]
        if noise_free:
            x = noiseless
        x = x[:, use] if strict else np.where(bad[:, use], medians, x[:, use])
        rms = np.sqrt(np.mean(x**2, axis=1, keepdims=True))
        if np.any(rms <= 0):
            raise ValueError(f"Invalid normalization {k}")
        out[k] = (p, (x / rms).reshape(len(x), -1, 20).mean(axis=2), residual)
    return (
        out,
        names.index("carbon_to_oxygen"),
        dict(quality=quality, omitted_blocks=np.flatnonzero(~good[::20]).tolist()),
    )


def assemble(rows):
    def read(panel, indices):
        pieces = [rows[filekey(panel, i)] for i in indices]
        return tuple(np.concatenate(x) for x in zip(*pieces, strict=True))

    train = [read(a, range(8)) for a in TRAIN]
    cal = read(TRAIN[0], (8, 9))
    test = [read(a, SHARDS) for a in TEST]
    detail = {}
    for name, (a, b) in (("train", train), ("test", test)):
        if not np.array_equal(a[0], b[0]):
            same = np.all(a[0] == b[0], axis=1).sum()
            raise ValueError(f"{name} matched states {same}/{len(a[0])}")
        delta = a[2] - b[2]
        valid = np.isfinite(delta)
        if not valid.any():
            raise ValueError("Cannot compare paired noise")
        detail[name] = dict(
            n_noise=int(valid.sum()),
            rows=len(delta),
            identical_noise=bool(np.array_equal(a[2], b[2])),
            rms_noise_difference=float(np.sqrt(np.mean(delta[valid] ** 2))),
            max_noise_difference=float(abs(delta[valid]).max()),
        )
    # Ignore SNR and calibration scatter, as well as the two velocity nuisances,
    # when detecting a shared physical state between splits.
    states = np.concatenate([g[0][:, :12] for g in [train[0], cal, test[0]]])
    if len(np.unique(states, axis=0)) != len(states):
        raise ValueError("Repeated primary state")
    detail["unique_states"] = len(states)
    return train, cal, test, detail


def fits(xa, xb, truth):
    x = np.concatenate([xa, xb])
    loc = x.mean(axis=0)
    sd = x.std(axis=0)
    ok = sd > 0

    def features(v):
        return (v[:, ok] - loc[ok]) / sd[ok]

    a, b = features(xa), features(xb)
    models = {}
    for arm in ARMS:
        values = a if arm == "clean_only" else np.concatenate([a, b])
        y = truth if arm == "clean_only" else np.tile(truth, 2)
        center = values.mean(axis=0)
        z = values - center
        lhs = (z.T @ z) / len(z) + 0.1 * np.eye(z.shape[1])
        if arm in ("matched", "shifted"):
            diff = a - (b if arm == "matched" else np.roll(b, 1, axis=0))
            lhs += diff.T @ diff / len(diff)
        w = (
            np.zeros(z.shape[1])
            if arm == "constant"
            else np.linalg.solve(lhs, z.T @ (y - y.mean()) / len(z))
        )
        models[arm] = (float(y.mean()), center, w)

    def infer(arm, v):
        intercept, center, w = models[arm]
        return intercept + (features(v) - center) @ w

    return infer


def radius(abs_residuals):
    n = len(abs_residuals)
    pos = math.ceil(0.90 * (n + 1))
    if pos > n:
        raise ValueError("Not enough calibration cases")
    return float(np.sort(abs_residuals)[pos - 1])


def run(cache, strict=False, noise_free=False):
    rows, index, masks = data(cache, strict, noise_free)
    train, cal, test, noise = assemble(rows)
    if noise_free:
        for desc, (a, b) in (("train", train), ("test", test)):
            d = np.abs(a[2] - b[2])
            d = d[np.isfinite(d)]
            noise[desc].update(
                abs_delta_quantiles=np.quantile(d, [0.5, 0.99, 1.0]).tolist(),
                fraction_above_10=float(np.mean(d > 10)),
            )
    model = fits(train[0][1], train[1][1], train[0][0][:, index].astype(float))
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(COLUMNS)
    for arm in ARMS:
        q = radius(abs(model(arm, cal[1]) - cal[0][:, index]))
        for panel, (p, x, _) in zip(PANELS, test, strict=True):
            for i, (v, t) in enumerate(zip(model(arm, x), p[:, index], strict=True)):
                key = f"{SHARDS[i//128]}-{i%128:03d}"
                writer.writerow(
                    [arm, panel, key, 0, float(t), float(v), float(v - q), float(v + q), 1]
                )
    return text.getvalue().encode(), dict(noise, **masks)


def summarize(raw):
    audit = compare(raw, baseline="pooled", candidate="matched", second="perturbed", unit="C/O")
    records = list(csv.DictReader(io.StringIO(raw.decode())))
    armstats = {}
    for arm in ARMS:
        panels = {}
        predictions = []
        for panel in PANELS:
            group = sorted(
                [r for r in records if r["arm"] == arm and r["panel"] == panel],
                key=lambda r: r["state"],
            )
            ids = [r["state"] for r in group]
            if ids != [f"{k}-{j:03d}" for k in SHARDS for j in range(128)]:
                raise ValueError("Unexpected state keys")

            def col(k, group=group):
                return np.array([float(r[k]) for r in group])

            y, v, a, b = map(col, ("truth", "estimate", "lower", "upper"))
            residual = abs(y - v)
            predictions.append(v)
            panels[panel] = dict(
                mae=float(residual.mean()),
                width=float((b - a).mean()),
                covered=int(np.sum((a <= y) & (y <= b))),
                n=len(y),
                shard_mae=residual.reshape(len(SHARDS), 128).mean(axis=1).tolist(),
            )
        panels["mean_shift"] = float(abs(predictions[0] - predictions[1]).mean())
        armstats[arm] = panels
    m, u = armstats["matched"], armstats["pooled"]
    checks = dict(
        shifted_error=m["perturbed"]["mae"] < u["perturbed"]["mae"],
        smaller_change=m["mean_shift"] < u["mean_shift"],
        clean_budget=m["clean"]["mae"] <= 1.01 * u["clean"]["mae"],
        beats_wrong_pairs=m["perturbed"]["mae"] < armstats["shifted"]["perturbed"]["mae"],
    )
    delta = np.subtract(m["perturbed"]["shard_mae"], u["perturbed"]["shard_mae"])
    return dict(
        matched_vs_pooled=audit,
        methods=armstats,
        criteria=checks,
        passes=all(checks.values()),
        perturbed_differences=delta.tolist(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--noise-free", action="store_true")
    args = parser.parse_args()
    raw, match = run(args.cache, args.strict, args.noise_free)
    result = dict(matching=match, **summarize(raw))
    for filename, content in [
        ("decisions.csv", raw),
        ("summary.json", (json.dumps(result, indent=2, allow_nan=False) + "\n").encode()),
    ]:
        dest = HERE / (("noise_free_" if args.noise_free else "") + filename)
        if dest.exists():
            if dest.read_bytes() != content:
                raise ValueError("Numerical or input change in " + filename)
        else:
            dest.write_bytes(content)
    print(match["test"], result["criteria"], result["perturbed_differences"])
