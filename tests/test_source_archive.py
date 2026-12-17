import tarfile

import pytest

from scripts.check_source_archive import REQUIRED, verify


@pytest.mark.parametrize("extra", ["local.log", "../other", "/absolute", None])
def test_only_versioned_inputs(tmp_path, extra):
    path = tmp_path / "project.tar.gz"
    with tarfile.open(path, "w:gz") as output:
        for key in REQUIRED | {"PKG-INFO"}:
            output.addfile(tarfile.TarInfo("project/" + key))
        if extra:
            output.addfile(tarfile.TarInfo(extra if extra.startswith("/") else "project/" + extra))
    if extra:
        with pytest.raises(ValueError):
            verify(path, REQUIRED)
    else:
        assert verify(path, REQUIRED) == len(REQUIRED) + 1
