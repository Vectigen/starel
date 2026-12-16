"""Read three pinned Bobcat magnitude tables without extracting an archive."""

from __future__ import annotations

import hashlib
import io
import tarfile
import urllib.request
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

URL = "https://zenodo.org/api/records/5063476/files/evolution_and_photometery.tar.gz/content"
SHA256 = "2198426d1ca0e410fda7b63c3b7f45f3890a8d9f2fcf0a3a1e36e14185283ca5"
SIZE = 950605
METALS = (-0.5, 0.0, 0.5)
TEMPERATURES = tuple(range(900, 2401, 100))
COORDS = tuple((t, z) for t in TEMPERATURES for z in METALS)
BANDS = ("Y", "J", "H", "K", "Lp", "Mp", "IRAC1", "IRAC2", "IRAC3", "IRAC4", "W1", "W2", "W3", "W4")
# Header contains spaces in log g and log Kzz. Row indices count numeric fields.
INDEX = (6, 8, 9, 10, 11, 12, 23, 24, 25, 26, 27, 28, 29, 30)
COLUMNS = (
    "Teff log g mass R/Rsun Y log Kzz Y Z J H K L' M' J H Ks Ks L' Ms g' r' i' z' "
    "[3.6] [4.5] [5.7] [7.9] W1 W2 W3 W4"
)


def _table(text: str) -> dict[int, list[float]]:
    lines = text.splitlines()
    if len(lines) < 12 or lines[9].split() != COLUMNS.split() or "MKO" not in lines[8]:
        raise ValueError("Unknown Bobcat band layout")
    result = {}
    for line in lines[11:]:
        fields = line.split()
        if len(fields) != 31:
            raise ValueError("Malformed Bobcat row")
        t, g = map(float, fields[:2])
        if t not in TEMPERATURES or g != 5.0:
            continue
        if t in result:
            raise ValueError("Duplicate temperature at log g = 5")
        mags = [float(fields[i]) for i in INDEX]
        if not np.isfinite(mags).all() or max(map(abs, mags)) >= 90:
            raise ValueError("Invalid magnitude")
        result[int(t)] = mags
    if set(result) != set(TEMPERATURES):
        raise ValueError("Missing Bobcat coordinates")
    return result


def load_bobcat(path: Path | None) -> NDArray[np.float64]:
    """Select standard composition, log g=5 cgs, temperature-major order."""
    if path is None:
        with urllib.request.urlopen(URL, timeout=30) as source:
            data = source.read(SIZE + 1)
    else:
        if path.is_symlink() or not path.is_file() or path.stat().st_size != SIZE:
            raise ValueError("Expected fixed-size Bobcat archive")
        with path.open("rb") as source:
            data = source.read(SIZE + 1)
    if len(data) != SIZE or hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Bobcat archive hash mismatch")
    tables = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for metal in METALS:
            member = archive.getmember(f"photometry_tables/mag_table{metal:+.1f}")
            if not member.isfile() or member.size > 120000:
                raise ValueError("Invalid Bobcat member")
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError("Missing regular member")
            tables[metal] = _table(stream.read().decode("ascii"))
    return np.array([tables[z][t] for t, z in COORDS])
