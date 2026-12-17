"""Validate the solar hybrid age table and evaluate within adjacent isochrones."""

import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from . import OUTPUT

ARCHIVE = "1efb4e5297060fa7b0329dec363e0bfff4f6132d2d11b655281cabea091d78ee"
MEMBER = "evolution/hybrid_f2_m0.0_age"
RJUP = 71492000.0
SIGMA = 5.6703744191844314e-8
MASS_RATIO = 1047.5655146604772


def audit(table):
    """Recover radius independently with nominal SI conversion constants."""
    age, mass, lum, temp, logg, r = table.T
    if not np.isfinite(table).all() or np.min([age, mass, temp, r]) <= 0:
        raise ValueError("Nonphysical track")
    g_radius = np.sqrt(1.3271244e20 * mass / 10 ** (logg - 2)) / RJUP
    l_radius = np.sqrt(10**lum * 3.828e26 / (4 * np.pi * SIGMA * temp**4)) / RJUP
    a, b = (float(np.max(abs(estimate / r - 1))) for estimate in (g_radius, l_radius))
    if max(a, b) > 0.01:
        raise ValueError("Unresolved radius convention")
    return {
        "rows": len(r),
        "radius_unit": "R_jup",
        "member": MEMBER,
        "sha256": ARCHIVE,
        "max_fractional_error_gravity": a,
        "max_fractional_error_luminosity": b,
    }


def prepare(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError("Incorrect evolution archive")
    with ZipFile(path) as z:
        lines = z.read(MEMBER).decode().splitlines()
    if "R/Rsun" not in lines[0]:
        raise ValueError("Header changed. Review units.")
    data = np.loadtxt([x for x in lines[1:] if x.strip() and "Gyr" not in x])
    report = audit(data)
    (OUTPUT / "radius.json").write_text(json.dumps(report, indent=2) + "\n")
    # Retain both neighbouring ages and a mass margin around the quadrature nodes.
    a, m = data[:, 0], data[:, 1] * MASS_RATIO
    keep = (a >= 0.15) & (a <= 9) & (m >= 7) & (m <= 95)
    reduced = data[keep][:, [0, 1, 3, 4, 5]]
    reduced[:, 1] *= MASS_RATIO
    np.savetxt(
        OUTPUT / "track.csv",
        reduced,
        delimiter=",",
        fmt="%.14g",
        comments="",
        header="age_Gyr,mass_Mjup,Teff_K,logg_cgs,radius_Rjup",
    )


def interpolate(table, age, mass):
    """Linearly interpolate mass at each bounding age then mix in log age."""
    ages = np.unique(table[:, 0])
    if not ages[0] <= age <= ages[-1]:
        raise ValueError("Age outside track")
    j = np.searchsorted(ages, age)

    def at(a):
        rows = table[table[:, 0] == a]
        if not np.all(np.diff(rows[:, 1]) > 0):
            raise ValueError("Masses must increase")
        return np.stack(
            [np.interp(mass, rows[:, 1], col, left=np.nan, right=np.nan) for col in rows[:, 2:].T],
            axis=-1,
        )

    if age == ages[j]:
        return at(age)
    w = np.log(age / ages[j - 1]) / np.log(ages[j] / ages[j - 1])
    return (1 - w) * at(ages[j - 1]) + w * at(ages[j])


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
