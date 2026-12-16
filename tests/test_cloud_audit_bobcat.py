from pathlib import Path

import pytest

from examples.cloud_audit import bobcat as bc


def _fixture():
    lines = [""] * 8 + ["MKO", bc.COLUMNS, ""]
    for t in reversed(bc.TEMPERATURES):
        lines.append(f"{t} 5.000 2 0.1* 0.28 -99 " + " ".join(map(str, range(6, 31))))
    return "\n".join(lines)


def test_band_system_and_log_g():
    text = _fixture()
    assert bc._table(text)[900] == [6, 8, 9, 10, 11, 12, 23, 24, 25, 26, 27, 28, 29, 30]
    for bad in (
        text.replace("MKO", "SDSS"),
        text.replace("5.000", "4.500", 1),
        text.replace("900 5.", "1000 5."),
        text.replace(" 30", " nan"),
    ):
        with pytest.raises(ValueError):
            bc._table(bad)


def test_archive_is_pinned_before_parsing(tmp_path: Path):
    path = tmp_path / "bad.tgz"
    path.write_bytes(bytes(bc.SIZE))
    with pytest.raises(ValueError, match="hash"):
        bc.load_bobcat(path)
    path.write_bytes(b"bad")
    with pytest.raises(ValueError, match="size"):
        bc.load_bobcat(path)
