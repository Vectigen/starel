"""Sphinx configuration for STAREL."""

import subprocess
import sys
from pathlib import Path

project = "STAREL"
author = "Vectigen"
extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
]
templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "README.md"]
html_theme = "furo"
html_title = "STAREL"
copyright = "Vectigen"
html_theme_options = {
    "light_css_variables": {
        "color-brand-primary": "#252525",
        "color-brand-content": "#343434",
    },
    "dark_css_variables": {
        "color-brand-primary": "#eeeeee",
        "color-brand-content": "#dedede",
    },
}
html_css_files = ["starel.css"]
autodoc_member_order = "bysource"
autodoc_typehints_format = "short"
html_static_path = ["_static"]
autodoc_typehints = "description"
napoleon_google_docstring = False
napoleon_numpy_docstring = True
myst_heading_anchors = 3
myst_enable_extensions = ["colon_fence"]


def _link_archived_result(app, docname, source):
    """Resolve a record outside the Sphinx tree without editing frozen designs."""
    if docname in {"cross-grid-protocol", "sonora-photometry-protocol"}:
        path = "examples/results/sonora-photometry-evaluation/README.md"
        commit = "c18347f1ef22a9bece6b1e1d14d04f0de0115aef"
        url = f"https://github.com/Vectigen/starel/blob/{commit}/{path}"
        source[0] = source[0].replace(f"](../{path})", f"]({url})")


def _build_second_look_kit(app, exception):
    if exception is None and app.builder.name == "html":
        target = Path(app.outdir).resolve() / "_static" / "second-look.zip"
        subprocess.run(
            [sys.executable, "-m", "examples.second_look.kit", str(target)],
            cwd=Path(app.srcdir).parent,
            check=True,
        )


def setup(app):
    app.connect("source-read", _link_archived_result)
    app.connect("build-finished", _build_second_look_kit)
