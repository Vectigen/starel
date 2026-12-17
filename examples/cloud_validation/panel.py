"""Construct the fitting panel and the separate evaluation table from published data."""

import csv
import hashlib
from pathlib import Path

import numpy as np

from . import OUTPUT

# Dupuy & Liu 2017 Tables 7 (nominal total M_Jup) and 8 (Here, mas).
# Gl 417BC uses the retained development distance in parsecs instead.
PARAMETERS = {
    "SDSSJ0423-0414AB": (83, 71.1, 0.8),
    "2MASSJ0700+3157AB": (141, 88.6, 0.9),
    "2MASSJ0746+2000AB": (163, 80.9, 0.8),
    "2MASSJ0920+3517AB": (187, 32.3, 0.6),
    "2MASSJ1017+1308AB": (156, 32.3, 1.1),
    "SDSSJ1052+4422AB": (90, 38.1, 0.6),
    "Gl417BC": (99.2, None, None),
    "Kelu-1AB": (180, 48.0, 2.2),
    "2MASSJ1404-3159AB": (120, 42.5, 1.1),
    "HD130948BC": (115.4, None, None),
    "2MASSJ1728+3948AB": (140, 36.4, 0.6),
    "2MASSJ2132+1341AB": (128, 35.6, 0.6),
    "DENISJ2252-1730AB": (101, 63.1, 1.4),
}
PHOT = "715b8472498941aa654edea6fc57e581591f1bbb73f8913e6a46b493e6676090"
FILTERS = ("2MASS J", "2MASS H", "2MASS K_S")


def write(name, headers, rows):
    with (OUTPUT / name).open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(headers.split())
        out.writerows(rows)


def extract(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != PHOT:
        raise ValueError("Check the Table 9 download")
    mags = {}
    for row in data.decode("ascii").splitlines():
        name, band = row[:18].strip(), row[19:28].strip()
        if name in PARAMETERS and band in FILTERS:
            if (name, band) in mags:
                raise ValueError("Duplicate photometry")
            mags[name, band] = [
                float(row[a:b]) for a, b in [(29, 35), (36, 41), (42, 48), (49, 54)]
            ]
    observed = []
    refs = []
    for name, (total, plx, err) in PARAMETERS.items():
        if name == "HD130948BC":
            continue
        mag, sigma, contrast, uncertainty = np.array([mags[name, b] for b in FILTERS]).T
        if name == "Gl417BC":
            # Same external crossmatch as the earlier development analysis.
            distance, relative = 21.93, 0.21 / 21.93
            mag, sigma = [14.584, 13.499, 12.721], [0.033, 0.032, 0.028]
        else:
            distance, relative = 1000 / plx, err / plx
        observed.append([name, distance, relative, *mag, *sigma])
        refs.append([name, total, *contrast, *uncertainty])
    write("observed.csv", "name pc relative_distance_error J H Ks eJ eH eKs", observed)
    write("withheld.csv", "name total_Mjup dJ dH dKs edJ edH edKs", refs)


def measurement(row, floor):
    """Return absolute magnitudes and the distance-correlated covariance matrix."""
    mag = np.array([float(row[b]) for b in ("J", "H", "Ks")])
    err = np.array([float(row[b]) for b in ("eJ", "eH", "eKs")])
    sd = 5 * float(row["relative_distance_error"]) / np.log(10)
    return mag - 5 * np.log10(float(row["pc"]) / 10), np.diag(err**2 + floor**2) + sd**2


if __name__ == "__main__":
    import sys

    extract(Path(sys.argv[1]))
