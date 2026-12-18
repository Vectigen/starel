"""Run the Python examples in each tutorial in reading order."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TUTORIALS = sorted((ROOT / "docs/tutorials").glob("*.md"))


@pytest.mark.parametrize("page", [p for p in TUTORIALS if "```python" in p.read_text()], ids=str)
def test_tutorial_python(page, monkeypatch):
    monkeypatch.chdir(ROOT)
    namespace = {}
    for block in re.findall(r"^```python\n(.*?)^```", page.read_text(), re.M | re.S):
        exec(compile(block, str(page), "exec"), namespace)
