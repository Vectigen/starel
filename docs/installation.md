# Installation

Use Python 3.11 or later. Clone the repository so that paths to the example
spectra, scripts and CSV files resolve from the same working directory.

```bash
git clone https://github.com/Vectigen/tierra-plus.git
cd tierra-plus
python -m venv .venv
source .venv/bin/activate
python -m pip install .
tierra-plus --version
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.
If the command is missing, check that `python -m pip show tierra-plus`
reports the environment you just activated.

## Optional dependencies

- Install `python -m pip install ".[inference]"` for the nested sampler.
- Install `python -m pip install ".[docs]"` to build this site with
  `python -m sphinx -W -b html docs docs/_build/html`.
- For a locked development checkout, use `uv sync --locked --dev --extra inference`
  and run commands through `uv run --extra inference`.

Run [a paired comparison](tutorials/compare.md) before substituting your own
data. If you only want to inspect existing predictions, use the
[offline tool](index.md#explore-the-data) without installing Python.
