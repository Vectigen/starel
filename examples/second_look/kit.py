"""Build the offline teaching kit from a fixed list of public inputs."""

from __future__ import annotations

import hashlib
import io
import json
import sys
from importlib.resources import files
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from starel import __version__
from starel.second_look import check_positions, check_timing, check_transfer
from starel.second_look._html import render

from .replay import SOURCE, paired_rows, verify

HERE = Path(__file__).resolve().parent


def build() -> bytes:
    """Return the same archive for the same package, inputs and build environment."""
    samples = files("starel.second_look")
    bundle = {
        "index.html": (HERE / "index.html").read_bytes(),
        "worksheet.md": (HERE / "worksheet.md").read_bytes(),
        "protocol.md": (HERE / "protocol.md").read_bytes(),
        "LICENSE": (HERE.parents[1] / "LICENSE").read_bytes(),
        "style.css": samples.joinpath("report.css").read_bytes(),
    }
    for name in ("positions.csv", "timing.csv", "transfer.csv"):
        bundle[name] = samples.joinpath(name).read_bytes()
    bundle["blends.csv"] = paired_rows(SOURCE.read_bytes())
    results = {
        "positions": check_positions(bundle["positions.csv"], tolerance_mas=2),
        "timing": check_timing(bundle["timing.csv"]),
        "transfer": check_transfer(bundle["transfer.csv"], second="exposure", kind="simulation"),
        "blends": verify(),
    }
    for key, report in results.items():
        text = json.dumps(report, sort_keys=True, indent=2, allow_nan=False)
        bundle[key + ".json"] = (text + "\n").encode()
        bundle[key + ".html"] = (render(report) + "\n").encode()
    bundle["VERSION"] = (__version__ + "\n").encode()
    bundle["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(value).hexdigest()}  {key}\n" for key, value in sorted(bundle.items())
    ).encode()
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, payload in sorted(bundle.items()):
            info = ZipInfo("second-look/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload, compress_type=ZIP_DEFLATED)
    return buffer.getvalue()


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(build())
