# Installation

Use Python 3.11 or later. In a virtual environment, install
[STAREL from PyPI](https://pypi.org/project/starel/).

```bash
pip install starel
starel --version
python -c "import starel"
```

If the command is missing, check that `python -m pip show starel` reports
the environment you activated. For nested sampling with dynesty, run
`pip install "starel[inference]"`.

You can run [a paired comparison](tutorials/compare.md) with just the package
and the downloadable CSV. The [offline tool](index.md#explore-the-data)
also works without Python.

## Working from source

For the complete example data, scripts and experiment records, clone the
repository. Run the examples from its root so relative paths resolve.

```bash
git clone https://github.com/Vectigen/starel.git
cd starel
python -m pip install .
```

## Development

- Install `python -m pip install ".[docs]"` to build this site with
  `python -m sphinx -W -b html docs docs/_build/html`.
- For a locked development checkout, use `uv sync --locked --dev --extra inference`
  and run commands through `uv run --extra inference`.
