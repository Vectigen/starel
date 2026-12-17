import hashlib
import json

import pytest

from examples.cloud_audit.__main__ import export


def test_export_refuses_overwrite_and_checksums_bytes(tmp_path):
    target = tmp_path / "new"
    sample = {"table.csv": [{"label": 0, "x": 1.0}]}
    export(target, {"result": 1}, sample)
    value = json.loads((target / "summary.json").read_text())
    assert value["table_sha256"]["table.csv"] == hashlib.sha256(b"label,x\n0,1.0\n").hexdigest()
    with pytest.raises(FileExistsError):
        export(target, {"result": 2}, sample)
