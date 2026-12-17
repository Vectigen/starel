"""Compute absolute 2MASS flux ratios for one nominal Jupiter radius at ten parsecs."""

import json
import sys
from itertools import chain
from pathlib import Path

import numpy as np

from . import OUTPUT
from .tracks import RJUP, SIGMA

SETTINGS = (0, 1, 2, 3, 4, 8)


def load(normalized=False):
    columns = np.loadtxt(OUTPUT / "surface.csv", delimiter=",", skiprows=1)
    expected = np.stack(
        np.meshgrid(SETTINGS, np.arange(900, 2401, 100), np.arange(3.5, 5.51, 0.5), indexing="ij"),
        axis=-1,
    ).reshape(-1, 3)
    if not np.array_equal(columns[:, :3], expected):
        raise ValueError("Surface grid incomplete or out of order")
    if not np.all(np.isfinite(columns)) or np.any(columns[:, 3:] <= 0):
        raise ValueError("Invalid band integral")
    if normalized:
        columns[:, 4:] *= columns[:, 3:4]
    return columns[:, 4:].reshape(6, 16, 5, 3)


def prepare(folder):
    from examples.evidence.gl417bc import FILES, HASHES, sha, vega_response
    from examples.evidence.transfer import cloud_free, cloudy

    real, raw = folder / "real", folder / "raw"
    for path, checks in [
        (real, FILES),
        (raw, {"alpha_lyr_stis_011.fits": HASHES["alpha_lyr_stis_011.fits"]}),
    ]:
        for name, digest in checks.items():
            if sha(path / name) != digest:
                raise ValueError(f"Changed input {name}")
    response, zero = vega_response(raw, real)
    digest = {}
    rows = []
    spectra = chain(cloud_free(raw / "clear", digest), cloudy(raw / "sonora-diamondback.tgz"))
    for c, t, g, w, f in spectra:
        if not np.all(np.diff(w) > 0):
            raise ValueError("Wavelengths must increase")
        scale = SIGMA * t**4 / np.trapezoid(f, x=w)
        relative = response(w, f) / zero * (RJUP / 3.085677581491367e17) ** 2
        rows.append([c, t, g, scale, *relative])
    source = OUTPUT.parent / "evolution-evidence/transfer/summary.json"
    manifest = json.loads(source.read_text())
    if digest != manifest["inputs"]["clear_members"]:
        raise ValueError("Changed clear spectra")
    np.savetxt(
        OUTPUT / "surface.csv",
        sorted(rows),
        delimiter=",",
        fmt="%.14g",
        comments="",
        header="fsed,Teff_K,logg_cgs,bolometric_factor,J,H,Ks",
    )
    load()


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
