"""Stress-test a fixed Bobcat fit against alternate generating atmospheres."""

import argparse
import hashlib
import io
import re
import tarfile
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

from examples.cloud_audit.__main__ import ROOT, sha

from . import clear
from .coeval import PANELS, STATES, grid, infer, inject, observe, physical_states
from .rules import export, table
from .species_grid import HASHES, REVISION, atmosphere, dilution_factor, setup

DIAMOND = "1d2d65d7c72fd2f402507367fd40a5b030172fac6869770d7be52e5fc96d8f88"
CLOUD = re.compile(r"sonora-diamondback_teff_(\d+)_logg_([\d.]+)_feh_0\.0_fsed_(\d+)_spec.npy")
T = np.arange(900, 2401, 100)
G = np.arange(3.5, 5.51, 0.5)
GRAVITY = {31: 3.5, 100: 4.0, 316: 4.5, 1000: 5.0, 3160: 5.5}
CLOUDS = (1, 2, 3, 4, 8)


def cloudy(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIAMOND:
            raise ValueError("Incorrect cloudy spectra")
    with tarfile.open(path, mode="r|gz") as archive:
        for m in archive:
            match = CLOUD.fullmatch(m.name)
            if not match:
                continue
            t, g, fsed = match.groups()
            data = np.load(io.BytesIO(archive.extractfile(m).read()), allow_pickle=False)
            yield int(fsed), int(t), float(g), data[:, 0], data[:, 1]


def cloud_free(path, digests):
    for name, data in clear.spectra(path):
        t, g = clear.PATTERN.fullmatch(name).groups()
        digests[name] = hashlib.sha256(data).hexdigest()
        if b"flux (W/m2/m)" not in data.partition(b"\n")[0]:
            raise ValueError("Unexpected clear spectrum units")
        spec = np.loadtxt(io.BytesIO(data), skiprows=3)[::-1]
        yield 0, int(t), GRAVITY[int(g)], spec[:, 0], spec[:, 1] * 1e-6


def photon_bands(bands, wave, flux):
    if np.any(np.diff(wave) <= 0):
        raise ValueError("Wavelengths must increase")
    values = []
    for band in bands:
        if band.filter_interp is None:
            band.spectrum_to_flux(wave, flux)
        lo, hi = band.wavel_range
        j = (wave >= lo) & (wave <= hi)
        w = wave[j]
        kernel = w * band.filter_interp(w)
        values.append(np.trapezoid(kernel * flux[j], x=w) / np.trapezoid(kernel, x=w))
    return np.array(values)


def alternative(fit, states, spectra, clouds):
    """Interpolate band fluxes, checking the reverse operation on two states."""
    grids = {c: {} for c in clouds}
    corners = {}
    probes = states[[0, -1], :, :2].reshape(-1, 2)
    required = set()
    for t, g in probes:
        i = np.clip(T.searchsorted(t), 1, len(T) - 1)
        j = np.clip(G.searchsorted(g), 1, len(G) - 1)
        required.update((x, y) for x in T[i - 1 : i + 1] for y in G[j - 1 : j + 1])
    for c, t, g, wl, flux in spectra:
        if (t, g) in grids[c]:
            raise ValueError("Repeated atmosphere node")
        grids[c][t, g] = photon_bands(fit.synphot, wl, flux)
        if (t, g) in required:
            use = (wl > 0.9) & (wl < 5.1)
            corners[c, t, g] = wl[use], flux[use]
    if not np.all(states[:, :, 2] == 0.0):
        raise ValueError("Non-solar atmosphere")
    for c, nodes in grids.items():
        if len(nodes) != len(T) * len(G):
            raise ValueError("Incomplete atmosphere")
        bank = np.array([[nodes[t, g] for g in G] for t in T])
        surface = RegularGridInterpolator((T, G), bank)(states[:, :, :2])
        if not np.isfinite(surface).all() or np.any(surface <= 0):
            raise ValueError("Invalid band flux")
        errors = []
        for k, (t, g) in enumerate(probes):
            i = np.clip(T.searchsorted(t), 1, len(T) - 1)
            j = np.clip(G.searchsorted(g), 1, len(G) - 1)
            pair = (T[i - 1 : i + 1], G[j - 1 : j + 1])
            wave = corners[c, pair[0][0], pair[1][0]][0]
            for x in pair[0]:
                for y in pair[1]:
                    np.testing.assert_array_equal(corners[c, x, y][0], wave)
            values = np.array([[corners[c, x, y][1] for y in pair[1]] for x in pair[0]])
            flux = RegularGridInterpolator(pair, values)([[t, g]])[0]
            reference = np.array([s.spectrum_to_flux(wave, flux)[0] for s in fit.synphot])
            measured = surface[[0, -1]].reshape(4, -1)[k]
            np.testing.assert_allclose(measured, reference, rtol=1e-8, atol=0)
            errors.extend(np.abs(measured / reference - 1).tolist())
        yield ("clear" if c == 0 else f"fsed_{c}"), surface * dilution_factor(
            fit, states[:, :, 3, None]
        ), dict(count=len(errors), max_relative_error=max(errors))


def evaluate(t, bank, flux, temp, keep):
    # Preserve original noise indices by simulating the full 36-state block.
    y, e = observe(flux)
    mask = np.tile(keep, 64)
    d, (p0, p1), (s0, s1) = infer(t, bank, y[mask], e[mask], False)
    truth = np.tile(temp[keep, 0], 64)
    m0 = p0 @ t
    m1 = p1 @ t
    selected = np.where(d > 0, m1, m0)
    average = m0 + (m1 - m0) * np.exp(-np.logaddexp(0.0, -d))
    rows = []
    stats = {}
    primary = np.repeat(np.arange(12), 3)[keep]
    ids = np.flatnonzero(keep)
    n = len(ids) * 32
    for j, panel in enumerate(PANELS):
        ix = slice(n * j, n * (j + 1))
        pick = d[ix] > 0
        strong = d[ix] > np.log(100.0)
        near = -2 * s1[ix] <= 20.09
        mae = {
            name: float(np.mean(np.abs(v[ix] - truth[ix])))
            for name, v in (("single", m0), ("select50", selected), ("average50", average))
        }
        counts = {}
        for a in range(12):
            group = np.tile(primary == a, 32)
            age, mass, _ = STATES[3 * a]
            counts[f"{age:g}_{mass:g}"] = dict(
                n=int(group.sum()),
                selected=int(pick[group].sum()),
                strong=int(strong[group].sum()),
                strong_and_near=int((strong & near)[group].sum()),
            )
        stats[panel] = dict(
            n=n,
            selected=int(pick.sum()),
            fraction=float(pick.mean()),
            strong=int(strong.sum()),
            strong_and_near=int((strong & near).sum()),
            selected_and_near=int((pick & near).sum()),
            mae_k=mae,
            by_primary=counts,
        )
        for i in range(n):
            draw, state = divmod(i, len(ids))
            k = j * n + i
            rows.append(
                (
                    panel,
                    f"s{ids[state]:02}",
                    draw,
                    truth[k],
                    d[k],
                    -2 * s0[k],
                    -2 * s1[k],
                    m0[k],
                    m1[k],
                    selected[k],
                    average[k],
                )
            )
    return stats, rows


def rescale(spectra):
    from scipy.constants import Stefan_Boltzmann

    for c, t, g, wave, f in spectra:
        scale = (Stefan_Boltzmann * t**4) / np.trapezoid(f, x=wave)
        yield c, t, g, wave, f * scale


def run(folder, normalize=False):
    fits = setup(folder)
    temp, base, obs, sigma = inject(fits[1])
    keep = np.all(temp >= 900, axis=1)
    np.testing.assert_array_equal(np.flatnonzero(~keep), [12, 24, 27])
    states = atmosphere(fits[1], physical_states())[keep]
    t, bank, checks = grid(fits, 2, obs, sigma)
    results = {}
    files = {}
    tests = {}
    digests = {}
    raw = folder / "raw"
    header = (
        "panel",
        "state",
        "draw",
        "truth",
        "log_bf_binary_over_single",
        "chi2_single",
        "chi2_binary",
        "single",
        "binary",
        "select50",
        "average50",
    )

    def record(label, model):
        flux = base.copy()
        flux[keep] = model
        results[label], rows = evaluate(t, bank, flux, temp, keep)
        files[label + ".csv.gz"] = table(header, rows)
        print(label, [v["selected"] for v in results[label].values()], flush=True)

    record("bobcat", base[keep])
    for source, clouds in [
        (cloud_free(raw / "clear", digests), (0,)),
        (cloudy(raw / "sonora-diamondback.tgz"), CLOUDS),
    ]:
        if normalize:
            source = rescale(source)
        for name, model, check in alternative(fits[1], states, source, clouds):
            tests[name] = check
            record(name, model)
    return (
        dict(
            results=results,
            checks=checks,
            integration=tests,
            inputs=dict(
                HASHES, cloudy=DIAMOND, clear_directory=clear.DIGEST, clear_members=digests
            ),
            species_revision=REVISION,
            design=sha(ROOT / "docs/evidence-atmosphere-transfer.md"),
        ),
        files,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    export(args.output, *run(args.folder))
