"""A retrospective test on one known binary using only its integrated 2MASS light."""

import argparse
import csv
import io
import re
import tarfile
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.special import logsumexp

from examples.cloud_audit.__main__ import ROOT, sha

from .coeval import nodes
from .rules import export, table
from .species_grid import HASHES, REVISION, atmosphere, setup

SOURCE = "11122567+3548131"
DISTANCE = 21.93
DISTANCE_ERROR = 0.21
BANDS = ("J", "H", "Ks")
FILES = {
    "photometry.csv": "e231cc897c10e188128bc64b4c6a8e6b59446d8a977ff07cd12889f6689d66ec",
    "J.xml": "b4ed648ed9dd575234e84322dac582e34f5cb069f53fcab58cf6e32a9b3cd17f",
    "H.xml": "1d91e40c2943dcdc76226a7cdbbafaf7a23a8bd2a6395c2f14660d105702cf9f",
    "Ks.xml": "ac4009af55a5dabbebfc04a40440075d41c36aceb78da3f240a314b8998ec7ac",
}


def observed(real):
    for name, digest in FILES.items():
        if sha(real / name) != digest:
            raise ValueError(f"Changed input {name}")
    with (real / "photometry.csv").open() as f:
        (row,) = csv.DictReader(f)
    if row["designation"] != SOURCE or row["ph_qual"] != "AAA" or row["cc_flg"] != "000":
        raise ValueError("Source or quality flags changed")
    return tuple(np.array([float(row[b + suffix]) for b in "jhk"]) for suffix in ("_m", "_msigcom"))


def interpolator(data):
    t, g = [np.unique(data[:, i]) for i in (0, 1)]
    if len(data) != len(t) * len(g) or len(np.unique(data[:, :2], axis=0)) != len(data):
        raise ValueError("Atmosphere grid incomplete")
    surface = data[np.lexsort((data[:, 1], data[:, 0])), 2:].reshape(len(t), len(g), 3)
    if not np.all(np.isfinite(surface) & (surface > 0)):
        raise ValueError("Invalid surface photometry")
    return RegularGridInterpolator((t, g), surface)


def published(raw):
    with tarfile.open(raw / "evolution_and_photometery.tar.gz") as f:
        lines = f.extractfile("photometry_tables/mag_table+0.0").read().decode("ascii").splitlines()
    if "2MASS" not in lines[8] or lines[9].split()[15:18] != ["J", "H", "Ks"]:
        raise ValueError("Unknown 2MASS header")
    a = np.loadtxt([line.replace("*", "") for line in lines[11:]])
    t = np.round(a[:, 0] / 25) * 25
    if np.max(abs(t - a[:, 0])) > 1 or a.shape != (429, 31):
        raise ValueError("Unexpected temperature grid")
    flux = 10 ** (-0.4 * a[:, 13:16]) / a[:, 3, None] ** 2
    return interpolator(np.column_stack([t, a[:, 1], flux]))


def vega_response(raw, real):
    """Return the common photon-counting integrator and its CALSPEC reference."""
    from astropy.io import fits
    from astropy.io.votable import parse_single_table

    with fits.open(raw / "alpha_lyr_stis_011.fits") as hdus:
        vega = hdus[1].data
        vw = vega["WAVELENGTH"].astype(float) * 1e-4
        vf = vega["FLUX"].astype(float) * 10  # FLAM to W/m²/µm
    bands = []
    for band in BANDS:
        v = parse_single_table(real / f"{band}.xml")
        if int(v.get_field_by_id("DetectorType").value) != 1:
            raise ValueError("Expected photon counting")
        bands.append(
            (np.asarray(v.array["Wavelength"]) * 1e-4, np.asarray(v.array["Transmission"]))
        )

    def integrate(wave, flux):
        values = []
        for x, r in bands:
            if wave[0] > x[0] or wave[-1] < x[-1]:
                raise ValueError("Short spectrum")
            # Include the filter endpoints, with zero response outside the filter.
            valid = (wave > x[0]) & (wave < x[-1])
            wl = np.r_[x[0], wave[valid], x[-1]]
            w = wl * np.interp(wl, x, r)
            values.append(np.trapezoid(w * np.interp(wl, wave, flux), x=wl) / np.trapezoid(w, x=wl))
        return np.array(values)

    return integrate, integrate(vw, vf)


def integration(raw, real):
    """Calculate 10 pc flux in units of Vega for a one solar radius emitter."""
    from species.core import constants

    integrate, zero = vega_response(raw, real)
    scale = (constants.R_SUN / (10 * constants.PARSEC)) ** 2
    pattern = re.compile(r"sonora-bobcat_teff_(\d+)_logg_([\d.]+)_feh_0\.0_spec.npy")
    rows = []
    with tarfile.open(raw / "sonora-bobcat.tgz", mode="r|gz") as archive:
        for member in archive:
            m = pattern.fullmatch(member.name)
            if m:
                data = np.load(io.BytesIO(archive.extractfile(member).read()), allow_pickle=False)
                rows.append([*map(float, m.groups()), *(scale * integrate(*data.T) / zero)])
    return interpolator(np.array(rows))


def magnitudes(grid, params):
    from species.core import constants

    flux = grid(params[:, :, :2]) * (params[:, :, 3, None] * constants.R_JUP / constants.R_SUN) ** 2
    return -2.5 * np.log10(flux.sum(axis=1)) + 5 * np.log10(DISTANCE / 10)


def evaluate(mag, err, models, floor):
    sd = 5 * DISTANCE_ERROR / (DISTANCE * np.log(10.0))
    cov = np.diag(err**2 + floor**2) + sd**2 * np.ones((3, 3))
    delta = models - mag
    chi2 = np.sum(np.linalg.solve(np.linalg.cholesky(cov), delta.T) ** 2, axis=0)
    k = int(chi2.argmin())
    normal = 1.5 * np.log(2 * np.pi) + 0.5 * np.linalg.slogdet(cov)[1]
    return dict(
        nodes=len(models),
        log_evidence=float(logsumexp(-0.5 * chi2) - np.log(len(chi2)) - normal),
        min_chi2=float(chi2[k]),
        best_node=k,
        best_model_mag=models[k].tolist(),
        reddest_j_ks=float((models[:, 0] - models[:, 2]).max()),
        passes=bool(chi2[k] <= 11.345),
    )


def run(folder, real):
    mag, err = observed(real)
    fits = setup(folder)
    raw = folder / "raw"
    grids = {"table": published(raw), "svo": integration(raw, real)}
    results = {}
    records = []
    for factor in [1, 2]:
        coords = nodes(factor)
        pars = [atmosphere(f, p) for f, p in zip(fits, coords, strict=True)]
        for name, interpolator in grids.items():
            models = [magnitudes(interpolator, p) for p in pars]
            for tag, points, model in zip(("single", "binary"), coords, models, strict=True):
                for i, (point, mags) in enumerate(zip(points, model, strict=True)):
                    records.append(
                        (
                            factor,
                            name,
                            tag,
                            i,
                            *point[:2],
                            point[2] if len(point) == 3 else "",
                            *mags,
                        )
                    )
            for floor in [0.0, 0.1]:
                single, binary = [evaluate(mag, err, m, floor) for m in models]
                d = binary["log_evidence"] - single["log_evidence"]
                key = f"{factor}_{name}_{floor:.1f}"
                results[key] = dict(
                    single=single,
                    binary=binary,
                    log_bf_binary_over_single=d,
                    both_inadequate=not (single["passes"] or binary["passes"]),
                )
                print(key, single["min_chi2"], binary["min_chi2"], d, flush=True)
    header = ("factor", "source", "model", "node", "age_myr", "mass_0", "mass_1", *BANDS)
    return dict(
        design=sha(ROOT / "docs/evidence-gl417bc.md"),
        species_revision=REVISION,
        inputs=dict(HASHES, **FILES),
        source=SOURCE,
        distance_pc=DISTANCE,
        distance_sd_pc=DISTANCE_ERROR,
        observed=mag.tolist(),
        errors=err.tolist(),
        j_ks=float(mag[0] - mag[2]),
        results=results,
    ), {"models.csv.gz": table(header, records)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--real", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    export(args.output, *run(args.folder, args.real))
