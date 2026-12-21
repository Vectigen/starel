"""Check package resources, offline reports and exact local replay."""

import hashlib
import json

import pytest

from starel import __version__
from starel.cli import main
from starel.second_look import check_timing
from starel.second_look._common import LIMIT


@pytest.mark.parametrize(
    "track,options,expected",
    [
        ("positions", ["--tolerance-mas", "2"], "The preference depends on one block."),
        ("timing", [], "[11, 29] ms"),
        ("transfer", ["--second", "exposure", "--kind", "simulation"], "2 lost"),
    ],
)
def test_standalone_workflow(track, options, expected, tmp_path, capsys):
    assert main(["second-look", "example", track]) == 0
    raw = capsys.readouterr().out.encode()
    csv = tmp_path / "private.csv"
    csv.write_bytes(raw)
    args = ["second-look", track, str(csv), *options]
    assert main(args) == 0
    output = capsys.readouterr().out
    result = json.loads(output)
    assert result["track"] == track
    assert result["kind"] == "simulation"
    assert result["starel_version"] == __version__
    assert result["input_sha256"] == hashlib.sha256(raw).hexdigest()
    assert csv.name not in output

    assert main([*args, "--html"]) == 0
    html = capsys.readouterr().out
    assert result["input_sha256"] in html and "simulation" in html
    assert expected in html and csv.name not in html
    assert "<script" not in html and "https://" not in html and "default-src 'none'" in html

    original = tmp_path / "report.json"
    original.write_bytes(output.replace("\n", "\r\n").encode())
    verify = [*args, "--verify", str(original)]
    assert main(verify) == 0
    assert "matched" in capsys.readouterr().out
    csv.write_bytes(raw + b"\n")
    assert main(verify) == 1
    assert "differs" in capsys.readouterr().err
    csv.write_bytes(raw)
    original.write_text(output.replace("simulation", "observation"))
    assert main(verify) == 1
    assert not capsys.readouterr().out


def test_labels_are_plain_text(tmp_path, capsys):
    main(["second-look", "example", "transfer"])
    raw = capsys.readouterr().out.replace("fit,", "<b>label</b>,").replace("stack", "a&b")
    csv = tmp_path / "labels.csv"
    csv.write_text(raw)
    args = ["second-look", "transfer", str(csv), "--second", "exposure", "--kind", "check"]
    assert main([*args, "--html"]) == 0
    html = capsys.readouterr().out
    assert "&lt;b&gt;label&lt;/b&gt;" in html and "a&amp;b" in html


@pytest.mark.parametrize("raw", [b"", b"\xff", b"x" * (LIMIT + 1)])
def test_bad_input_fails_without_a_report(tmp_path, capsys, raw):
    source = tmp_path / "invalid"
    source.write_bytes(raw)
    assert main(["second-look", "timing", str(source)]) == 2
    output = capsys.readouterr()
    assert "Cannot run" in output.err and not output.out


def test_header_only():
    with pytest.raises(ValueError, match="No records"):
        check_timing(
            b"kind,case,event,last_clear_ms,first_changed_ms,stamp,duration_ms,correction_ms,error_ms"
        )
