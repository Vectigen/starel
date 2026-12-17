"""Create a local, isolated species database and two matched FitModel objects."""

import hashlib
import json
import os
import shutil
from pathlib import Path

import numpy as np

REVISION = "957dcd5f6864b39cd40ed6f9b780009bce386b18"
HASHES = {
    "parsec_evolution.dat": "dee0a1ec07dc2fdca71cc453f9bd805cc7e60379ea0fe23be995a8ee35405524",
    "evolution_and_photometery.tar.gz": (
        "2198426d1ca0e410fda7b63c3b7f45f3890a8d9f2fcf0a3a1e36e14185283ca5"
    ),
    "sonora-bobcat.tgz": "e1fa30f22971eec72bc977343308a6bee2eff2cf2e7d979accfcc0e14b1184c5",
    "alpha_lyr_stis_011.fits": "60aebf5c193223f69061cd176d6309730c3210051fffad0dd6ad44475199ceaa",
}
BANDS = [
    (0.98, 1.10),
    (1.16, 1.34),
    (1.36, 1.48),
    (1.5, 1.8),
    (2.0, 2.35),
    (3.15, 3.45),
    (3.55, 4.0),
    (4.4, 4.95),
]
FILTERS = [f"Synthetic.T{i}" for i in range(len(BANDS))]


def parsec(path):
    a = np.loadtxt(path, usecols=(2, 5, 6, 7, 8))
    valid = a[(a[:, 1] > 0) & (a[:, 2] != -9.999) & np.isfinite(a).all(axis=1)]
    t = 10 ** valid[:, 3]
    temp = (t >= 1300) & (t <= 2400)
    grav = (valid[:, 4] >= 3.5) & (valid[:, 4] <= 5.5)
    return dict(
        rows=len(a),
        valid=len(valid),
        temperature_rows=int(temp.sum()),
        compatible=int((temp & grav).sum()),
        minimum_at_gravity_k=float(t[grav].min()),
        minimum_mass_msun=float(valid[:, 1].min()),
    )


def setup(folder, init=False):
    from species import SpeciesInit
    from species.data.database import Database
    from species.fit.fit_model import FitModel

    folder = Path(folder).resolve()
    raw = folder / "raw"
    for key, expected in HASHES.items():
        with (raw / key).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Incorrect input {key}")
    archive = raw / "evolution_and_photometery.tar.gz"
    nested = raw / "sonora-bobcat-evolution" / archive.name
    if init and not nested.exists():
        nested.parent.mkdir(exist_ok=True)
        shutil.copyfile(archive, nested)
    with nested.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASHES[archive.name]:
            raise ValueError("Incorrect evolution cache")
    config = folder / "species_config.ini"
    database = folder / "photometry.hdf5"
    if init:
        if config.exists() or database.exists():
            raise FileExistsError("Use a fresh study directory")
        config.write_text(
            f"[species]\ndatabase = {database}\ndata_folder = {raw}\nvega_mag = 0.03\n"
        )
    elif not (config.exists() and database.exists()):
        raise ValueError("Initialize the study directory first")
    os.environ["SPECIES_CONFIG"] = str(config)
    if init:
        SpeciesInit(config_file=config)
        db = Database()
        db.add_isochrones(model="parsec")
        db.add_isochrones(model="sonora-bobcat")
        db.add_model(model="sonora-bobcat", wavel_range=(0.90, 5.1))
        for name, (lo, hi) in zip(FILTERS, BANDS, strict=True):
            path = folder / (name + ".txt")
            t = np.linspace(0, 1, 101)
            np.savetxt(
                path,
                np.column_stack([lo + (hi - lo) * t, np.minimum(1, 10 * np.minimum(t, 1 - t))]),
            )
            db.add_filter(name, filename=str(path), detector_type="photon")
        # Placeholder fluxes are replaced by the injected observation for each check.
        db.add_object(
            "injection", parallax=(50.0, 0.01), flux_density={n: (1e-15, 5e-17) for n in FILTERS}
        )
    fits = []
    for mass in [(34.0, 58.0), ((34.0, 58.0), (17.0, 58.0))]:
        bounds = {"parallax": (50.0, 50.0), "feh": (0.0, 0.0), "mass": mass, "age": (200.0, 1000.0)}
        fit = FitModel(
            "injection",
            model="sonora-bobcat",
            bounds=bounds,
            inc_spec=False,
            inc_phot=FILTERS.copy(),
            apply_weights=False,
            binary_prior=False,
            evolution_model="sonora-bobcat+0.0",
        )
        fits.append(fit)
    for fit, coords in zip(fits, [{"age", "mass"}, {"age", "mass_0", "mass_1"}], strict=True):
        if set(fit.cube_index) != coords or fit.fix_param != {"parallax": 50.0, "feh": 0.0}:
            raise ValueError((fit.cube_index, fit.fix_param))
        if [s.filter_name for s in fit.synphot] != FILTERS or not all(
            w == 1 for w in fit.weights.values()
        ):
            raise ValueError("Different filters or likelihood weights")
    return fits


def atmosphere(fit, points):
    """Run the FitModel evolution prior at every node."""

    if fit.binary_prior or fit.binary != (points.shape[1] == 3):
        raise ValueError("Unexpected prior or mass parameterization")
    labels = ["_0", "_1"] if fit.binary else [""]
    atmospheres = []
    for row in points:
        pars = {key: row[i] for key, i in fit.cube_index.items()}
        pars, lp = fit._check_evolution_prior({**pars, **fit.fix_param})
        if lp != 0.0:
            raise ValueError(f"Outside the chosen support: {row}")
        atmospheres.extend(
            [[pars["teff" + s], pars["logg" + s], pars["feh"], pars["radius" + s]] for s in labels]
        )
    return np.array(atmospheres).reshape(len(points), len(labels), 4)


def dilution_factor(fit, radii):
    from species.core import constants

    return (radii * constants.R_JUP / (1e3 * constants.PARSEC / fit.fix_param["parallax"])) ** 2


def components(fit, points):
    """Batch the spectra at all unique atmospheric coordinates."""
    from scipy.interpolate import RegularGridInterpolator

    states = atmosphere(fit, points)
    atm = states.reshape(-1, 4)
    coordinates, rev = np.unique(atm, axis=0, return_inverse=True)
    dilution = dilution_factor(fit, coordinates[:, 3])
    flux = np.empty((len(coordinates), len(BANDS)))
    for j, (model, band) in enumerate(zip(fit.modelphot, fit.synphot, strict=True)):
        wave = model.wl_points
        if band.filter_interp is None:
            band.spectrum_to_flux(wave, np.ones_like(wave))
        keep = (wave >= band.wavel_range[0]) & (wave <= band.wavel_range[1])
        wl = wave[keep]
        throughput = wl * band.filter_interp(wl)
        if band.det_type != "photon" or not np.isfinite(throughput).all():
            raise ValueError("Incompatible filter")
        # Linear wavelength integration commutes with linear grid interpolation.
        spec = model.spectrum_interp
        grid = np.trapezoid(spec.values[..., keep] * throughput, x=wl, axis=-1) / np.trapezoid(
            throughput, x=wl
        )
        if spec.method != "linear":
            raise ValueError("Linear atmosphere interpolation required")
        flux[:, j] = RegularGridInterpolator(spec.grid, grid)(coordinates[:, :3]) * dilution
    if not np.isfinite(flux).all() or (flux <= 0).any():
        raise ValueError("Invalid SED")
    shape = states.shape[:2]
    return atm[:, 0].reshape(shape), flux[rev].reshape((*shape, len(BANDS)))


def check_models(fit, points, templates, y, sigma):
    """Compare native species and accelerated log likelihoods at the frozen probes."""
    checks = []
    original = fit.objphot
    try:
        for a in (0, len(y) // 2 - 1, len(y) // 2, len(y) - 1):
            fit.objphot = list(np.column_stack([y[a], sigma[a]]))
            for b in (0, len(points) // 2, len(points) - 1):
                measured = fit._lnlike_func(points[b])
                expected = -0.5 * np.sum(
                    ((y[a] - templates[b]) / sigma[a]) ** 2 + np.log(2 * np.pi * sigma[a] ** 2)
                )
                if not np.isfinite(measured) or abs(measured - expected) > 1e-5:
                    raise ValueError((a, b, measured, expected))
                checks.append(float(abs(measured - expected)))
    finally:
        fit.objphot = original
    return checks


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--init", action="store_true")
    args = ap.parse_args()
    models = setup(args.folder, args.init)
    print(json.dumps(parsec(args.folder / "raw" / "parsec_evolution.dat")))
    print([m.cube_index for m in models])
