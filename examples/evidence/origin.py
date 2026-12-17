"""Compare targeted original spectra and test a changed input normalization."""

import argparse
import csv
import gzip
import hashlib
import io
import re
import tarfile
from pathlib import Path

import numpy as np
from scipy.constants import Stefan_Boltzmann

from examples.cloud_audit.__main__ import ROOT, sha

from . import clear, transfer
from .rules import export, table
from .species_grid import HASHES, setup


def selection(path):
    with gzip.open(path, "rt") as f:
        data = list(csv.DictReader(f))
    grav = {v: k for k, v in transfer.GRAVITY.items()}
    names = {}
    for c in transfer.CLOUDS:
        nodes = [r for r in data if int(r["fsed"]) == c]
        order = sorted(nodes, key=lambda r: float(r["flux_over_sigma_t4"]))
        probes = [(int(r["temperature"]), float(r["logg"])) for r in [order[0], order[-1]]]
        for t, g in probes + [(1300, 5.5), (1800, 4.5)]:
            names[f"spectra/t{t}g{grav[g]}f{c}_m0.0_co1.0.spec"] = (c, t, g)
    return names


def ratio(t, wave, flux):
    value = np.trapezoid(flux, x=wave) / (Stefan_Boltzmann * t**4)
    if not np.isfinite(value) or value <= 0 or np.any(np.diff(wave) <= 0):
        raise ValueError("Invalid spectrum")
    return value


def bobcat(path):
    with path.open("rb") as inp:
        if hashlib.file_digest(inp, "sha256").hexdigest() != HASHES[path.name]:
            raise ValueError("Invalid Bobcat file")
    pattern = re.compile(r"sonora-bobcat_teff_(\d+)_logg_([\d.]+)_feh_0\.0_spec.npy")
    rows = []
    with tarfile.open(path, mode="r|gz") as archive:
        for m in archive:
            match = pattern.fullmatch(m.name)
            if not match:
                continue
            t, g = match.groups()
            t, g = int(t), float(g)
            if 900 <= t <= 2400 and 3.5 <= g <= 5.5:
                data = np.load(io.BytesIO(archive.extractfile(m).read()), allow_pickle=False)
                rows.append((t, g, ratio(t, *data.T)))
    r = np.array([v for _, _, v in rows])
    return dict(
        n=len(r),
        low=float(min(r)),
        high=float(max(r)),
        median=float(np.median(r)),
        outside=int(((r < 0.9) | (r > 1.1)).sum()),
    ), table(("temperature", "logg", "flux_over_sigma_t4"), rows)


def compare(bands, raw, names):
    original = {}
    digests = {}

    def diagnostics(t, wl, f):
        return np.r_[ratio(t, wl, f), transfer.photon_bands(bands, wl, f)]

    for name, data in clear.spectra(raw / "clear", names=names):
        digests[name] = hashlib.sha256(data).hexdigest()
        if b"flux (W/m2/m)" not in data.partition(b"\n")[0]:
            raise ValueError("Unexpected spectrum units")
        values = np.loadtxt(io.BytesIO(data), skiprows=3)[::-1]
        c, t, g = names[name]
        original[c, t, g] = diagnostics(t, values[:, 0], values[:, 1] * 1e-6)
    rows = []
    for c, t, g, wl, f in transfer.cloudy(raw / "sonora-diamondback.tgz"):
        if (c, t, g) not in original:
            continue
        ref = original[c, t, g]
        v = diagnostics(t, wl, f)
        delta = v / ref - 1
        if not np.isfinite(delta).all():
            raise ValueError("Invalid diagnostic")
        rows.append((c, t, g, ref[0], v[0], *delta))
    if len(rows) != len(names):
        raise ValueError("Incomplete source check")
    a = np.array(rows)
    stats = dict(
        n=len(a),
        worst_integral=float(abs(a[:, 5]).max()),
        worst_band=float(abs(a[:, 6:]).max()),
        outside=int((abs(a[:, 5:]).max(axis=1) > 0.01).sum()),
        source_outside=int((abs(a[:, 3] - 1) > 0.1).sum()),
    )
    header = (
        "fsed",
        "temperature",
        "logg",
        "original_ratio",
        "species_ratio",
        "integral_delta",
        *[f"band{i}_delta" for i in range(8)],
    )
    return stats, table(header, rows), digests


def run(folder, path):
    names = selection(path)
    raw = folder / "raw"
    bstats, btable = bobcat(raw / "sonora-bobcat.tgz")
    print("Bobcat", bstats, flush=True)
    fits = setup(folder)
    cstats, ctable, digests = compare(fits[1].synphot, raw, names)
    print("Archive", cstats, flush=True)
    result, files = transfer.run(folder, normalize=True)
    result["transfer_design"] = result["design"]
    result["design"] = sha(ROOT / "docs/evidence-flux-audit.md")
    result["normalization"] = "each Diamondback spectrum scaled to sigma T^4"
    result["inputs"].update(
        original_cloudy=digests,
        selection_csv=hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest(),
    )
    result.update(bobcat_surface=bstats, archive=cstats)
    files.update({"bobcat_surface.csv.gz": btable, "archive.csv.gz": ctable})
    return result, files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--spectra", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        for name, data in clear.spectra(args.folder / "raw/clear", True, selection(args.spectra)):
            print(name, hashlib.sha256(data).hexdigest(), flush=True)
    if args.output:
        export(args.output, *run(args.folder, args.spectra))
    elif not args.download:
        parser.error("Choose --download, --output or both")
