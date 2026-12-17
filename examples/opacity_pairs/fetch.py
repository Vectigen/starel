"""Fetch only the 26 public numeric shards named in the design."""

import argparse
import hashlib
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVISION = "9e8eb0d43f53c8c9fa8899a49855d03928f274d7"
BASE = "https://huggingface.co/datasets/Kaileh57/opacity-marginalization/resolve/" + REVISION + "/"
TRAIN = ("spectra/v6_cloud", "spectra/v7_opmarg")
TEST = ("heldout/clean", "heldout/perturbed")


def filekey(panel, idx):
    return f"{panel}/shard_{idx:04d}.h5"


def files():
    return (
        [filekey(TRAIN[0], i) for i in range(10)]
        + [filekey(TRAIN[1], i) for i in range(8)]
        + [filekey(panel, i) for panel in TEST for i in range(7773, 7777)]
    )


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def retrieve(cache, key, sha):
    dest = cache / key
    dest.parent.mkdir(exist_ok=True, parents=True)
    if not dest.exists():
        for trial in range(3):
            try:
                with urllib.request.urlopen(BASE + key, timeout=85) as fp:
                    data = fp.read(32_000_001)
                if not data.startswith(b"\x89HDF\r\n\x1a\n") or len(data) > 32_000_000:
                    raise ValueError("Invalid numeric shard " + key)
                if sha is not None and hashlib.sha256(data).hexdigest() != sha:
                    raise ValueError("Unexpected contents " + key)
                dest.write_bytes(data)
                break
            except OSError:
                if trial == 2:
                    raise
                time.sleep(2 ** (trial + 1))
    actual = digest(dest)
    if sha is not None and sha != actual:
        raise ValueError(f"Changed file {key}")
    print(key, actual[:10], flush=True)
    return actual


def fetch(cache):
    manifest = HERE / "shards.json"
    known = json.loads(manifest.read_text()) if manifest.exists() else {}
    with ThreadPoolExecutor(max_workers=3) as workers:
        requests = {k: workers.submit(retrieve, cache, k, known.get(k)) for k in files()}
        measured = {k: q.result() for k, q in requests.items()}
    if manifest.exists():
        if known != measured:
            raise ValueError("The manifest changed")
    else:
        manifest.write_text(json.dumps(measured, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    fetch(parser.parse_args().cache)
