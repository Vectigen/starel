"""Measured fit preference for two brightness assumptions on the same SEDs."""

import argparse
from itertools import product
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import log_ndtr

from examples.cloud_audit.__main__ import ROOT, sha

from .rules import estimates, export, marginal, policies, score, table
from .species_grid import HASHES, REVISION, check_models, components, parsec, setup

STATES = list(product([310.0, 530.0, 870.0], [37.0, 43.0, 49.0, 55.0], [0.55, 0.75, 0.95]))
PANELS = ("single_star", "blend")
N = len(STATES)


def midpoint(lo, hi, n):
    return lo + (hi - lo) * (np.arange(n) + 0.5) / n


def nodes(factor):
    age = midpoint(200, 1000, factor * 10)
    masses = midpoint(34, 58, factor * 12)
    q = midpoint(0.5, 1, factor * 10)
    return (
        np.array(list(product(age, masses))),
        np.array([(a, m, m * r) for a, m, r in product(age, masses, q)]),
    )


def observe(flux):
    """Use the same 36 noise draws per seed and subset only after simulation."""
    scenes = np.stack([flux[:, 0], flux.sum(axis=1)])
    noise = np.stack(
        [
            np.random.Generator(
                np.random.PCG64(np.random.SeedSequence([20261217, 7, i]))
            ).standard_normal(flux[:, 0].shape)
            for i in range(32)
        ]
    )
    err = 0.05 * scenes
    obs = scenes[:, None] + err[:, None] * noise
    sigma = np.broadcast_to(err[:, None], obs.shape)
    shape = (-1, obs.shape[-1])
    return obs.reshape(shape), sigma.reshape(shape)


def physical_states():
    return np.array([(a, m, q * m) for a, m, q in STATES])


def inject(binary):
    temp, flux = components(binary, physical_states())
    return temp, flux, *observe(flux)


def grid(fits, factor, y, sigma):
    singles, binaries = nodes(factor)
    t, fs = components(fits[0], singles)
    tb, fb = components(fits[1], binaries)
    np.testing.assert_allclose(tb[:, 0], np.repeat(t[:, 0], 10 * factor), atol=1e-9, rtol=0)
    np.testing.assert_allclose(
        fb[:, 0], np.repeat(fs[:, 0], 10 * factor, axis=0), rtol=1e-10, atol=0
    )
    flux = [fs[:, 0], fb.sum(axis=1)]
    tests = []
    for fit, p, s in zip(fits, [singles, binaries], flux, strict=True):
        tests += check_models(fit, p, s, y, sigma)
    return (
        t[:, 0],
        flux,
        dict(
            count=len(tests),
            worst_log_likelihood_check=max(tests),
            single_nodes=len(singles),
            binary_nodes=len(binaries),
            invalid_nodes=0,
        ),
    )


def nuisance(center, precision):
    """Log integral for a uniform positive scale on [0.4, 2.2] at unit peak."""
    lo = (0.4 - center) * np.sqrt(precision)
    hi = (2.2 - center) * np.sqrt(precision)
    # Place a right-tail interval in the left tail before taking log differences.
    a = log_ndtr(np.where(lo > 0, -lo, hi))
    b = log_ndtr(np.where(lo > 0, -hi, lo))
    return 0.5 * np.log(2 * np.pi / precision) + a + np.log(-np.expm1(b - a)) - np.log(1.8)


def likelihood(y, err, templates, free, width=None):
    """Gaussian log likelihood up to a constant common to both hypotheses."""
    precision = 1 / err**2 @ np.square(templates).T
    cross = (y / err**2) @ templates.T
    norm = np.sum((y / err) ** 2, axis=1, keepdims=True)
    if width is not None:
        if not free or not np.isfinite(width) or width <= 0:
            raise ValueError("Expected a positive prior width on a free scale")
        # Complete the square for a positive, truncated normal prior on scale.
        total = precision + 1 / width**2
        delta = cross - precision
        peak = -0.5 * (norm - 2 * cross + precision - delta**2 / total)
        z = (cross + 1 / width**2) / np.sqrt(total)
        return peak - 0.5 * np.log1p(precision * width**2) + log_ndtr(z) - log_ndtr(1 / width)
    if not free:
        return -0.5 * (norm - 2 * cross + precision)
    mean = cross / precision
    return -0.5 * (norm - mean * cross) + nuisance(mean, precision)


def quad_check(obs, sigma, flux):
    errors = []
    for i in (0, len(obs) // 2 - 1, len(obs) // 2, len(obs) - 1):
        y, s = obs[i], sigma[i]
        for spectra in flux:
            grid = likelihood(y[None], s[None], spectra, True)[0]
            # Integrate the best-supported template in original flux units.
            k = int(np.argmax(grid))
            pred = spectra[k]
            optimum = np.clip(np.sum(pred * y / s**2) / np.sum((pred / s) ** 2), 0.4, 2.2)

            def ln(scale, y=y, pred=pred, s=s):
                return -0.5 * np.sum(((y - scale * pred) / s) ** 2)

            top = ln(optimum)
            integral = quad(
                lambda a, ln=ln, top=top: np.exp(ln(a) - top),
                0.4,
                2.2,
                points=[optimum],
                epsabs=1e-12,
            )[0]
            errors.append(float(abs(np.log(integral / 1.8) + top - grid[k])))
    if not np.isfinite(errors).all() or max(errors) > 1e-6:
        raise ValueError(errors)
    return dict(count=len(errors), max_log_error=max(errors))


def infer(temperatures, models, obs, sigma, free, width=None):
    probs = []
    evidences = []
    peaks = []
    for bank in models:
        results = []
        best = []
        for i in range(0, len(obs), 48):
            ll = likelihood(obs[i : i + 48], sigma[i : i + 48], bank, free, width)
            best.append(ll.max(axis=1))
            results.append(marginal(ll.reshape((len(ll), len(temperatures), -1))))
        peaks.append(np.concatenate(best))
        probs.append(np.vstack([p for z, p in results]))
        evidences.append(np.concatenate([z for z, p in results]))
    return evidences[1] - evidences[0], probs, peaks


def report(t, flux, obs, sigma, truth, free):
    d, (p0, p1), _ = infer(t, flux, obs, sigma, free)
    ids = [(panel, f"s{i:02}", draw) for panel in PANELS for draw in range(32) for i in range(N)]
    labels = np.tile(truth[:, 0], 64)
    ratios = [(*key, bf) for key, bf in zip(ids, d, strict=True)]
    rows = []
    by_q = {}
    for arm, w, _ in policies(d):
        mean, lo, hi, _ = estimates(t, p0 * (1 - w[:, None]) + p1 * w[:, None])
        rows.extend(
            (arm, *key, y, u, v, h, 1)
            for key, y, u, v, h in zip(ids, labels, mean, lo, hi, strict=True)
        )
        if arm.startswith("select"):
            rates = {}
            for j, panel in enumerate(PANELS):
                a = w.reshape(2, 32, N)[j]
                rates[panel] = {
                    "all": float(a.mean()),
                    "by_ratio": {
                        str(q): float(a[:, np.array(STATES)[:, 2] == q].mean())
                        for q in (0.55, 0.75, 0.95)
                    },
                }
            by_q[arm] = rates
    results, files = score(rows, ratios)
    return dict(methods=results, selected_binary=by_q), files, d


def run(folder):
    fits = setup(folder)
    temp, flux, obs, sigma = inject(fits[1])
    results = {}
    files = {
        "injections.csv.gz": table(
            ("state", "age_myr", "mass_jup", "q", "teff_0", "teff_1"),
            [(f"s{i:02}", *p, *temp[i]) for i, p in enumerate(STATES)],
        )
    }
    ratios = {}
    tests = {}
    for factor in (1, 2):
        t, bank, tests[str(factor)] = grid(fits, factor, obs, sigma)
        for free in ([False] if factor == 1 else [False, True]):
            key = "scale" if free else ("coarse" if factor == 1 else "fine")
            r, f, d = report(t, bank, obs, sigma, temp, free)
            results[key] = r
            ratios[key] = d
            files.update({key + "_" + name: v for name, v in f.items()})
            if free:
                tests["grey"] = quad_check(obs, sigma, bank)
            print(key, tests[str(factor)], r["selected_binary"], flush=True)
    ids = [(p, f"s{i:02}", draw) for p in PANELS for draw in range(32) for i in range(N)]
    changes = {}
    rows = []
    for key in ["coarse", "scale"]:
        for name, cut in [("select50", 0.0), ("select10", np.log(9.0))]:
            flip = (ratios[key] > cut) != (ratios["fine"] > cut)
            changes[key + "_" + name] = dict(
                zip(PANELS, flip.reshape(2, -1).sum(axis=1).tolist(), strict=True)
            )
            rows.extend(
                (key, name, *ids[i], ratios["fine"][i], ratios[key][i])
                for i in np.flatnonzero(flip)
            )
    files["flips.csv.gz"] = table(
        ("comparison", "method", "panel", "state", "draw", "fine", "alternate"), rows
    )
    return (
        dict(
            results=results,
            checks=tests,
            flips=changes,
            parsec=parsec(folder / "raw" / "parsec_evolution.dat"),
            species_revision=REVISION,
            inputs=HASHES,
            design=sha(ROOT / "docs/coeval-sed-protocol.md"),
        ),
        files,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    export(args.output, *run(args.folder))
