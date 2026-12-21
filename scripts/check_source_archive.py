"""Fail packaging if the source distribution includes untracked local artifacts."""

import subprocess
import sys
import tarfile
from pathlib import Path, PurePosixPath

REQUIRED = {
    "examples/comparison/compare.html",
    "examples/opacity_pairs/decisions.csv",
    "examples/comparison/template.csv",
    "src/starel/paired.py",
    "src/starel/second_look/positions.csv",
    "src/starel/second_look/timing.csv",
    "src/starel/second_look/transfer.csv",
    "src/starel/second_look/report.css",
    "examples/second_look/worksheet.md",
    "examples/second_look/replay.py",
    "examples/second_look/index.html",
    "examples/second_look/kit.py",
    "examples/second_look/protocol.md",
    "examples/results/blend-transfer/decisions.csv",
}


def verify(archive: Path, tracked: set[str]) -> int:
    paths = set()
    folder = archive.name.removesuffix(".tar.gz")
    with tarfile.open(archive, "r:gz") as src:
        for item in src:
            name = PurePosixPath(item.name)
            if name.is_absolute() or ".." in name.parts or name.parts[:1] != (folder,):
                raise ValueError(f"Unexpected root in {name}")
            if item.isdir():
                continue
            path = PurePosixPath(*name.parts[1:]).as_posix()
            if path in paths or not item.isfile():
                raise ValueError(f"Unexpected member {path}")
            if path not in tracked and path != "PKG-INFO":
                raise ValueError(f"Untracked source archive member {path}")
            paths.add(path)
    missing = REQUIRED - paths
    if missing:
        raise ValueError(f"Missing distribution files {sorted(missing)}")
    return len(paths)


if __name__ == "__main__":
    filenames = set(subprocess.check_output(["git", "ls-files", "-z"], text=True).split("\0"))
    if len(sys.argv) != 2:
        raise SystemExit("Pass one .tar.gz source archive")
    print("Checked source files", verify(Path(sys.argv[1]), filenames))
