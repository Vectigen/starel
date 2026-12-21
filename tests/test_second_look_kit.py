"""Test the download as a fresh reviewer would receive it."""

import hashlib
import io
import re
import zipfile

from examples.second_look.kit import build
from starel.cli import main


def test_kit_is_self_contained_and_replays(tmp_path, monkeypatch):
    raw = build()
    assert raw == build()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        archive.extractall(tmp_path)
    root = tmp_path / "second-look"
    digests = (root / "SHA256SUMS").read_text().splitlines()
    assert len(digests) + 1 == len(list(root.iterdir()))
    for line in digests:
        digest, name = line.split("  ")
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    index = (root / "index.html").read_text()
    for link in re.findall('href="([^"]+)"', index):
        if not link.startswith("https://"):
            assert (root / link).is_file()
    commands = re.findall("starel second-look [^<\n]+ --verify [a-z]+.json", index)
    assert len(commands) == 4
    monkeypatch.chdir(root)
    for command in commands:
        assert main(command.split()[1:]) == 0
