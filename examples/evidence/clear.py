"""Read the 80 cloud-free, solar spectra without extracting an 8.56 GB ZIP."""

import argparse
import hashlib
import re
import tempfile
import time
import zipfile
from pathlib import Path

URL = "https://zenodo.org/api/records/12735103/files/spectra.zip/content"
SIZE = 8560369066
TAIL = 400000
DIGEST = "15ddcf5bec8b068565d408dc3980ebf5206a1f75bf5cebd099e3b5e3f4e44258"
PATTERN = re.compile(r"spectra/t(\d+)g(\d+)nc_m0\.0_co1\.0\.spec")


def fetch(session, path, lo, hi):
    if path.exists():
        data = path.read_bytes()
    else:
        for i in range(4):
            with session.get(
                URL, headers={"Range": f"bytes={lo}-{hi}"}, timeout=90, stream=True
            ) as r:
                if r.status_code in (429, 500, 502, 503, 504) and i < 3:
                    time.sleep(max(5.0, float(r.headers.get("Retry-After", 10))))
                    continue
                r.raise_for_status()
                if r.headers.get("Content-Range") != f"bytes {lo}-{hi}/{SIZE}":
                    raise ValueError("Server did not return the pinned ZIP range")
                data = r.content
                break
        if len(data) != hi - lo + 1:
            raise ValueError("Unexpected range size")
        path.write_bytes(data)
    return data


def spectra(folder, download=False, names=None):
    """Check the directory digest and each member's CRC before returning its bytes."""
    import requests

    if download:
        folder.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session, tempfile.TemporaryFile() as stream:
        tail = folder / "central.zip"
        data = fetch(session, tail, SIZE - TAIL, SIZE - 1) if download else tail.read_bytes()
        if hashlib.sha256(data).hexdigest() != DIGEST:
            raise ValueError("ZIP central directory changed")
        # Preserve original offsets in a sparse temporary file.
        stream.seek(SIZE - TAIL)
        stream.write(data)
        with zipfile.ZipFile(stream) as archive:
            if names is None:
                names = {n for n in archive.namelist() if PATTERN.fullmatch(n)}
                if len(names) != 80:
                    raise ValueError("Invalid clear subset")
            entries = {m.filename: m for m in archive.infolist() if m.filename in names}
            if set(entries) != set(names):
                raise ValueError("Missing spectrum in source directory")
            for name, entry in entries.items():
                lo = entry.header_offset
                hi = min(SIZE - 1, lo + entry.compress_size + 1023)
                path = folder / (Path(name).name + ".part")
                block = fetch(session, path, lo, hi) if download else path.read_bytes()
                if len(block) != hi - lo + 1:
                    raise ValueError("Truncated range")
                stream.seek(lo)
                stream.write(block)
                yield name, archive.read(entry)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    for i, (name, data) in enumerate(spectra(parser.parse_args().folder / "raw/clear", True), 1):
        print(i, name, hashlib.sha256(data).hexdigest(), flush=True)
