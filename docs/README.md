# Building the documentation

From the repository root, run

```bash
uv sync --locked --dev
uv run sphinx-build -E -W -b html docs docs/_build/html
uv run pytest -q tests/test_documentation_examples.py
```

Open `docs/_build/html/index.html` locally. Python blocks in each tutorial
share a namespace and run in order during testing. Keep examples deterministic
and independent of network access.

Read the Docs uses [the repository configuration](../.readthedocs.yaml) to
install the `docs` extra and build the same Sphinx project. The API pages use
autodoc so signatures follow the installed package. For MyST pages, place
automodule directives inside an `eval-rst` fence.
