# STAREL

**STAREL** (**St**ellar and **A**tmospheric **R**etrieval **E**valuation **L**ibrary)
is a Python package for testing how reliably astronomers can infer the
properties of stars and exoplanet atmospheres from spectra.

The library provides tools for Bayesian inference, spectral model comparison
and the evaluation of retrieval uncertainties. In simulations, you can hold
the source fixed and measure how much the inferred temperature or composition
changes with light from an unresolved companion, molecular opacity assumptions,
clouds, instrumental noise or incomplete wavelength coverage.

STAREL includes experiments with synthetic spectra and published atmosphere
grids. The [WASP-39b example](https://github.com/Vectigen/starel/blob/main/examples/results/wasp39-prism/README.md)
compares a published atmospheric template with a flat spectrum using transit
observations from the James Webb Space Telescope.

[Quick start](#quick-start) · [Tutorials](https://starel.readthedocs.io/en/latest/tutorials/index.html) · [Examples](https://starel.readthedocs.io/en/latest/examples.html) · [API reference](https://starel.readthedocs.io/en/latest/api/index.html) · [Research report](https://github.com/Vectigen/starel/blob/main/RESEARCH.md)

[![CI](https://github.com/Vectigen/starel/actions/workflows/ci.yml/badge.svg)](https://github.com/Vectigen/starel/actions/workflows/ci.yml)
[![Documentation](https://readthedocs.org/projects/starel/badge/?version=latest)](https://starel.readthedocs.io/en/latest/)

## Installation

Use Python 3.11 or later. In a virtual environment, install [STAREL from PyPI](https://pypi.org/project/starel/) and check the command line.

```bash
pip install starel
starel --version
```

Use `import starel` in Python. The core package requires NumPy.
For nested sampling with dynesty, run `pip install "starel[inference]"`.

### Development installation

Clone the repository for the full set of spectra, scripts and research examples.

```bash
git clone https://github.com/Vectigen/starel.git
cd starel
```

From the repository root, use `uv` to install the locked dependencies.

```bash
uv sync --locked --dev
uv run pytest -q
```

With this installation, prefix commands with `uv run`, for example
`uv run starel --help`.

## Quick start

Compare two methods on the [eight-row example](https://github.com/Vectigen/starel/blob/main/examples/comparison/template.csv).
Each method predicts the same two states under clean and noisy conditions.
Suppose one in four observations will be noisy. Download the CSV into your
working directory and run the comparison.

```bash
curl -fsSLO https://raw.githubusercontent.com/Vectigen/starel/v0.2.1/examples/comparison/template.csv
starel compare template.csv \
  --baseline A --candidate B --second noisy --fraction 0.25
```

The command prints JSON. Compare `mixed.mae` with `mean_paired_change`
for each method.

| Method | Mean absolute error | Mean change between conditions |
| --- | ---: | ---: |
| A | 0.50 | 2.00 |
| B | 0.75 | 1.00 |

B moves half as much when noise is added, yet A is more accurate at this
mix. Try `--fraction 0.5` to reverse the ranking. The two methods tie when
one third of observations are noisy.

To explore the same comparison without Python, download
[compare.html](https://github.com/Vectigen/starel/raw/main/examples/comparison/compare.html),
open it locally and select **Open predictions** to load the CSV. The
comparison runs offline.

## Second Look

Test an interpretation before you publish it. In the
[blend simulations](https://github.com/Vectigen/starel/tree/main/examples/second_look),
one method went from 914 successful intervals to 913. Matching the
trials revealed 128 losses and 127 gains. A success requires both
acceptance and coverage of the known temperature.

Use the [Second Look guide](https://github.com/Vectigen/starel/blob/main/docs/tutorials/second-look.md)
to compare positions at different camera angles, check whether a fade
preceded pointing drift or trace individual retrieval failures. From a
checkout with the new command, try this simulated example offline.

```sh
python -m pip install .
starel second-look example positions > visits.csv
starel second-look positions visits.csv --tolerance-mas 2 --html > visits.html
```

Open `visits.html` locally. The
[review worksheet](https://github.com/Vectigen/starel/blob/main/examples/second_look/worksheet.md)
is optional for [Second Look Grants](https://www.noether.one/grants).
Introduce yourself, describe your data, and explain the question and
planned publication. Keep the underlying files local.

## Usage

### Data format

Start with the [CSV template](https://github.com/Vectigen/starel/blob/main/examples/comparison/template.csv). Keep its
header and include rejected predictions.

| Column | Meaning |
| --- | --- |
| `arm` | Method name, such as `A` or `B` |
| `panel` | One of two observing or modelling conditions |
| `state` | Physical configuration, shared across methods and conditions |
| `draw` | Matched observation within a state |
| `truth` | Known scalar value, constant within a state |
| `estimate` | Point prediction in the same units as the truth |
| `lower`, `upper` | Ordered interval endpoints at a common nominal level |
| `accepted` | `1` if the method reports a result, `0` if it abstains |

Use at least two states and two methods. Give every state the same number
of draws and match each `(state, draw)` across methods and panels.
The identifiers establish which rows to compare. The experimental design
determines whether the difference isolates a cause.

### Posterior samples

Use `starel.paired.from_samples` to convert equally weighted posterior
draws into medians and central intervals. Here each simulated observation
has three posterior samples.

```python
from pathlib import Path
from starel.paired import from_samples

rows = []
for arm, bias in [("A", 0.5), ("B", 0.25)]:
    for panel in ("clean", "noisy"):
        for state, truth in [("low", 1.0), ("high", 3.0)]:
            x = truth + bias if panel == "noisy" else truth
            samples = [x - 1, x, x + 1]
            rows.append((arm, panel, state, "r0", truth, samples, True))
Path("paired.csv").write_bytes(from_samples(rows, level=0.90))
```

Run the quick start with `paired.csv` in place of the template. For weighted
samples, resample according to the weights or compute weighted quantiles
before writing the CSV. See the [import guide](https://github.com/Vectigen/starel/blob/main/examples/comparison/README.md).

### Auditing a spectral grid

`starel audit` evaluates one observation against a supplied grid and
reports whether to accept the estimate or abstain. The [input guide](https://github.com/Vectigen/starel/blob/main/docs/reliability-audit.md#input-bundles)
describes the separate support, calibration, validation and observation files.
To run the bundled [audit demonstration](https://github.com/Vectigen/starel/blob/main/examples/results/reliability-audit/README.md)
from a development checkout, use

```bash
AUDIT_DEMO=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
uv run python -m examples.reliability_audit_demo --output "$AUDIT_DEMO/run"
```

The full validation panel accepts 22 of 32 states, below the required 70%.
All 22 accepted intervals cover their labels, yet the audit abstains. The
smaller interior panel was selected after inspecting outcomes and only
demonstrates the software's acceptance path.

## Methods

### Paired comparisons

`starel compare` scores each condition separately and at the requested
mixture. Mean absolute error measures distance from truth. Paired change
measures how far the estimate moves between conditions. A constant prediction
can score perfectly on stability while missing the truth.

Read conditional coverage alongside acceptance and yield. Conditional
coverage counts how often an accepted interval contains the truth. Yield
is the fraction of all trials that produce an accepted interval containing
the truth. A method can raise conditional coverage by rejecting difficult
cases. See the [comparison design](https://github.com/Vectigen/starel/blob/main/docs/paired-comparison-design.md).

### Identifiability and analytic controls

When a target and a nuisance produce identical spectral signatures, the
spectrum alone cannot separate their amplitudes. A prior can still produce
a finite posterior. Change `overlap` from `0.0` to `1.0` to explore this limit.

```python
from starel.diagnostics import gaussian_posterior, spectral_design

design = spectral_design(
    template=[0.020, 0.021, 0.019],
    sigma=[0.0001, 0.0001, 0.0001],
    overlap=0.0,
)
mean, covariance = gaussian_posterior(design, observations=[0.2, -0.3, 0.1], rho=0.9)
```

`observations` are centered, noise-whitened values. The prior has unit marginal
variances and correlation `rho`; the conditional observation-noise covariance is the identity.
`nuisance_projected_gls` provides the identifiable, prior-free reference, and
`constrained_linear_estimator` provides the best linear readout at a declared
nuisance-response cap. That frontier is not a universal bound on nonlinear models.

### Spectral retrieval

`Spectrum` stores validated spectral measurements. `SpectralLikelihood`
uses bounded uniform priors, and `NestedSampler` returns weighted posterior
samples. The [retrieval tutorial](https://starel.readthedocs.io/en/latest/tutorials/retrieval.html) compares the
sampler with an analytic linear solution.

```bash
uv run --extra inference python examples/synthetic_retrieval.py \
  --seed 42 --output /tmp/starel-demo.json
```

The [20-run check](https://github.com/Vectigen/starel/blob/main/examples/results/README.md) fixes the truth and repeats
the noise. It tests the implementation under those conditions. The
[`tierra` and `petitRADTRANS` adapters](https://github.com/Vectigen/starel/blob/main/docs/backend-integration.md) are
unimplemented and fail explicitly.

## Examples and results

### Field rotation

When two brown dwarfs appear as one, light from the cooler companion can
bias the inferred temperature of the primary. We simulated four optical
measurements, rotated the field by 90°, and repeated them. The pattern of
photon counts decided whether to fit one atmosphere or allow a companion.

![Simulated companion flags, false alarms and temperature error under five observing conditions](https://raw.githubusercontent.com/Vectigen/starel/main/examples/results/rotation/overview.svg)

With a **known pair direction and stable optics**, rotation reduced mean
absolute error on synthetic blends from **64.0 to 46.7 K** compared with
repeating the same view at equal incident photon budget. Coverage among
accepted temperature intervals rose from 51.5% to 91.3%. Acceptance fell
from 80.4% to 76.8%. A simpler widening rule covered more temperatures but
left the point error unchanged.

**Where it fails.** Changing the receiver's response between views caused
1,112 false flags in 1,152 single-source trials. Unknown directions also
reduced sensitivity. This study uses synthetic Sonora photometry and
simulated counts. It makes no claim of a newly discovered companion or
demonstrated instrument performance.

```bash
uv sync --locked --dev
uv run --locked python -m examples.cloud_audit.replay
uv run --locked python -m examples.cloud_audit.replay --full
```

The first command after setup checks the saved tables and independently
recomputes 41,472 decisions from recorded counts. The full replay downloads
about 1.2 MB of pinned model data and rebuilds five experiments in a temporary
directory. [Offline inputs and assumptions](https://github.com/Vectigen/starel/blob/main/RESEARCH.md#reproduce-the-experiments)

Open [explorer.html](https://github.com/Vectigen/starel/blob/main/examples/results/rotation/explorer.html) locally to
switch conditions and change the allowed calibration drift. The file works
offline. [Raw counts](https://github.com/Vectigen/starel/blob/main/examples/results/rotation/photons.csv) and
[temperature decisions](https://github.com/Vectigen/starel/blob/main/examples/results/blend-transfer/decisions.csv) are
included for independent analysis.

[All nine conditions](https://github.com/Vectigen/starel/blob/main/examples/results/rotation/README.md) · [Reference-star tests](https://github.com/Vectigen/starel/blob/main/examples/results/optical-probe/README.md) · [Receiver stress tests](https://github.com/Vectigen/starel/blob/main/examples/results/receiver-stress/README.md)

### Atmospheric models

| Study | Finding |
| --- | --- |
| [Opacity and noise](https://github.com/Vectigen/starel/blob/main/examples/opacity_pairs/README.md) | Paired training reduced the change in estimated C/O by 22.7% relative to pooled training. Error rose in all four held-out groups. Opacity and noise changed together. |
| [Unresolved companions](https://github.com/Vectigen/starel/blob/main/examples/comparison/README.md) | In this grid, fitting a mixture overtook a single atmosphere above 47.94% blends for temperature error and 14.25% for yield. |
| [Clouds](https://github.com/Vectigen/starel/blob/main/examples/results/sonora-photometry-evaluation/README.md) | The cloud-free estimator accepted 77 of 240 cloudy cases and covered 52 of those 77. Both rates missed the [protocol thresholds](https://github.com/Vectigen/starel/blob/main/docs/sonora-photometry-protocol.md). |
| [Clouds and blends](https://github.com/Vectigen/starel/blob/main/examples/results/cross-grid/README.md) | Adding the correct cloud physics still left many blends confidently wrong. [Always fitting a companion](https://github.com/Vectigen/starel/blob/main/examples/results/blend-transfer/README.md) hurt single stars. |
| [Chemical families](https://github.com/Vectigen/starel/blob/main/examples/results/physical-grid/README.md) | A network passed the [equilibrium test](https://github.com/Vectigen/starel/blob/main/docs/physical-grid-protocol.md) in four of five seeds. The grid reference was more accurate. On 116 external photochemical atmospheres, the network accepted every spectrum and its nominal 90% intervals covered 66.5%. |

The [adequacy study](https://github.com/Vectigen/starel/blob/main/examples/results/spectral-adequacy/README.md) found
that withholding wavelength blocks added little beyond ordinary residuals.
High coverage on shifted spectra required rejecting most cases. The grid
intervals describe discrete labels, and further validation requires fresh
held-out atmospheres.

**Observed spectrum.** The [WASP-39b PRISM example](https://github.com/Vectigen/starel/blob/main/examples/results/wasp39-prism/README.md)
compares the authors' fixed PICASO template plus a depth offset against a
flat spectrum. On 127 retained bins, χ² was 247.891 for 126 degrees of freedom
versus 1751.400 for the flat model. Both left excess scatter under independent
errors. The same observations informed template selection, so this in-sample
comparison cannot establish a molecular detection.

### Prior shift

The [controlled experiment](https://github.com/Vectigen/starel/blob/main/examples/results/causal-reliability/README.md)
uses synthetic labels and a template based on WASP-39b data. The target is
a template amplitude. Reversing the correlation between the target and a
nuisance reduced mean coverage of nominal 90% intervals from 89.6% to 45.3%.
The exact Bayesian estimator using the training prior also failed.

Removing a nuisance direction from the network's hidden representation
failed the [predeclared criteria](https://github.com/Vectigen/starel/blob/main/docs/causal-reliability-protocol.md) in
all five runs. The known-geometry linear control performed better. The
[configuration](https://github.com/Vectigen/starel/blob/main/examples/configs/causal-reliability-v1.json) fixes the
experiment settings.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
uv run --with h5py==3.16.0 python -m examples.causal_reliability \
  --config examples/configs/causal-reliability-v1.json \
  --output /tmp/starel-causal
```

## Contributing

[Open an issue](https://github.com/Vectigen/starel/issues) with the
command, Python version, input format and smallest example that reproduces
the problem. For a new scientific comparison, include the baseline, data
split, acceptance rule and failed checks. See the [research criteria](https://github.com/Vectigen/starel/blob/main/BACKLOG.md)
and [theory notes](https://github.com/Vectigen/starel/blob/main/docs/theory/index.md).

```bash
uv run ruff check .
uv run black --check .
uv run mypy src
uv run pytest -q
LC_ALL=C LANG=C uv run sphinx-build -M html docs docs/_build -W
uv run python scripts/bootstrap_public_data.py --verify-only
```

## Citation and license

Cite [STAREL](https://github.com/Vectigen/starel/blob/main/CITATION.cff) with the commit and input manifests used in
your analysis. The code uses the [Apache License 2.0](https://github.com/Vectigen/starel/blob/main/LICENSE). Published
spectra and [prepared grids](https://github.com/Vectigen/starel/blob/main/examples/data/physical-grid/README.md) retain
their own attribution and CC BY 4.0 terms.
