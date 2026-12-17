# Tierra+

**Which model still works when the spectrum changes?**

Compare two methods on paired predictions with known answers. Measure
error, interval coverage, rejected cases and how far each prediction moves
when you change one part of the experiment.

**[Download the offline comparison](examples/comparison/compare.html)** ·
[CSV template](examples/comparison/template.csv) ·
[Import your own results](examples/comparison/README.md) ·
[Citation](CITATION.cff)

On GitHub, save the raw HTML and open it locally. No account or server is
needed. Choose a study or open your own CSV. Files stay in the browser.

| Question | Result on synthetic data |
|---|---|
| [Can a steadier prediction be worse?](examples/opacity_pairs/README.md) | Yes. The matched C/O model moved 22.7% less and lost to pooled training in all four perturbed test groups. |
| [When should we fit a companion?](examples/comparison/README.md) | Averaging single and binary models beats fitting one atmosphere above 47.94% blends on temperature error. Choosing the higher evidence requires 54.63%. |
| [Is rotating the instrument worthwhile?](RESEARCH.md) | At an assumed 10% blend share, the simulated advantage disappears if 13.33% of rotated visits experience the tested width change. |

## Does the right classification give the right mass?

[Run the 12-system check](examples/results/cloud-validation/README.md).
For one tested model, nine systems passed as binaries. Just four central
90% mass intervals included the measured total. In matched simulations,
giving each component its own cloud setting recovered nine more of 48
mixed pairs and incorrectly labelled three more of 48 single objects.

[Compare your own libraries](examples/cloud_validation/README.md)
with a full error covariance and a prediction for each omitted band.

```sh
python -m pip install -e .
tierra-plus assess examples/cloud_validation/mini.json --max-chi2 11.345
python -m examples.cloud_validation.replay
```

**[A check on a known binary](examples/results/evolution-evidence/README.md).**
Using only integrated 2MASS light and distance, the tested clear models
favoured a single object for Gl 417BC. Both fits missed its colour by
a wide margin. The result shows why a model comparison needs a check
of the absolute fit.

### Compare predictions from a checkout

```sh
uv sync --locked
uv run tierra-plus compare examples/comparison/template.csv \
  --baseline A --candidate B --second noisy --fraction 0.25
```

The example gives mean absolute errors of 0.50 and 0.75. For posterior
samples, the [Python adapter](examples/comparison/README.md#reproduce-in-a-script)
computes a median and central interval for each case.

[Research report](RESEARCH.md) · [All nine observing conditions](examples/results/rotation/README.md) · [Rotation explorer](examples/results/rotation/explorer.html) · [Methods](docs/index.md)

## Two views of one source

When two brown dwarfs appear as one, light from the cooler companion can
bias the inferred temperature of the primary. We simulated four optical
measurements, rotated the field by 90°, and repeated them. The pattern of
photon counts decided whether to fit one atmosphere or allow a companion.

![Simulated companion flags, false alarms and temperature error under five observing conditions](examples/results/rotation/overview.svg)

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

### Reproduce the result

From a source checkout with Python 3.11 and [uv](https://docs.astral.sh/uv/)

```bash
uv sync --locked --dev
uv run --locked python -m examples.cloud_audit.replay
uv run --locked python -m examples.cloud_audit.replay --full
```

The first command after setup checks the saved tables and independently
recomputes 41,472 decisions from recorded counts. The full replay downloads
about 1.2 MB of pinned model data and rebuilds five experiments in a temporary
directory. [Offline inputs and assumptions](RESEARCH.md#reproduce-the-experiments)

Open [explorer.html](examples/results/rotation/explorer.html) locally to
switch conditions and change the allowed calibration drift. The file works
offline. [Raw counts](examples/results/rotation/photons.csv) and
[temperature decisions](examples/results/blend-transfer/decisions.csv) are
included for independent analysis.

### How the result developed

| Experiment | What it exposed |
|---|---|
| [Missing cloud physics](examples/results/cross-grid/README.md) | The right atmospheric family helped on cloudy cases and left many blends confidently wrong. |
| [Fit a companion every time](examples/results/blend-transfer/README.md) | Improved blends at the expense of single stars. |
| [Measure a reference star](examples/results/optical-probe/README.md) | A mismatched reference could mimic a companion. |
| [Remove the reference](examples/results/receiver-stress/README.md) | A reference-free test lost sensitivity and failed under diffraction. |
| [Rotate the same field](examples/results/rotation/README.md) | A matched experiment isolated a useful regime and exposed its calibration limits. |

## Earlier spectral reliability experiments

### Audit a supplied spectral grid

The supported `audit` command goes from a supplied finite spectral grid to one
inference with an empirical accept/abstain decision and explicit failure reasons.
This copy-paste demonstration uses the bundled, already exposed physical assets:

```bash
uv sync --dev
AUDIT_DEMO=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
uv run python -m examples.reliability_audit_demo --output "$AUDIT_DEMO/run"
```

It creates four recorded cases: full-state qualification, an outcome-informed
interior-label software example, a fixed photochemical observation, and a geometry
rejection. Read the [standalone result](examples/results/reliability-audit/README.md)
and the [bundle input format](docs/reliability-audit.md#input-bundles) before using
your own support, calibration, validation and observation data. A
`conditional_accept` remains conditional on the supplied finite model family and
empirical validation; it is not a general reliability certificate.

The bundled physical demo's lead full panel uses all 32 exposed RCTE calibration
states and all 32 exposed RCTE validation states. Under the corrected operational
rule it abstains: 22/32 states are accepted (68.75%, below the 70% floor), while all
22 accepted intervals cover their discrete labels. A separately labelled,
outcome-informed interior-label panel accepts 11/12 states and exists only to
exercise the accept path; it is invalid as general RCTE qualification. An earlier
demo that omitted boundary abstention from validation is retained as invalidated
development evidence, not as a research acceptance.

The [frozen Sonora Diamondback cloud challenge](examples/results/sonora-photometry-evaluation/README.md)
**failed**. A temperature estimator restricted to cloud-free models accepted
42 of 48 cloud-free validation states and covered 36 of those 42. On the 240
cloudy counterparts it accepted 77 and covered 52 of the 77. Both cloudy
rates fell below the [protocol](docs/sonora-photometry-protocol.md) floors.
These synthetic 16-band measurements have one fixed noise realization. The
original preparation record describes an earlier stage of that experiment.

The first controlled experiment uses **synthetic observations and known synthetic labels**, with its
grid, error scale and target shape anchored to hashed public WASP-39b PRISM assets.
The target is a template amplitude, not a molecular abundance. This controlled
problem makes paired interventions and exact reference solutions available; it
does not establish a failure in a deployed atmospheric retrieval.

For the first controlled study, read the [frozen protocol](docs/causal-reliability-protocol.md),
[experiment configuration](examples/configs/causal-reliability-v1.json), and
[experiment records](examples/results/causal-reliability/README.md).
The protocol fixes the hypotheses, controls, splits and decision rules before the
main experiment. A hypothesis may fail; running the benchmark is not evidence that
its correction works.

**First result:** all five primary runs reproduced the specified prior-shift
failure: mean nominal 90% coverage fell from 89.6% to 45.3%. The proposed hidden
correction passed zero of five runs and was dominated by the known-geometry GLS
control. Exact training-prior Bayes also failed under the changed prior, while the
network's intervention effects exceeded the predeclared oracle-explanation
tolerance. Read the [results and retained negative findings](examples/results/causal-reliability/README.md).

**Physical-grid result:** a separately trained nuisance-augmented network passed
the predefined gate in 4/5 seeds on held-out PICASO equilibrium atmospheres,
improving on matched ridge. A training-support physical-grid reference was still
more accurate. On 116 external photochemical atmospheres, the neural estimator's
nominal 90% coverage fell to 66.5% despite accepting every spectrum; the grid
reference also became overconfident. Its often zero-width intervals describe
discrete metallicity labels, not continuous atmospheric precision.

Read the [physical protocol](docs/physical-grid-protocol.md) and
[complete results, width/abstention tradeoffs and reproduction commands](examples/results/physical-grid/README.md).
The subsequent [adequacy diagnosis](examples/results/spectral-adequacy/README.md)
found that withholding wavelength blocks adds little over ordinary residuals.
High accepted coverage required rejecting most shifted spectra. Including the
correct chemical family helped an oracle reference, but this does not identify
missing physics automatically. These exposed states remain diagnosis data;
a new reliability claim requires fresh held-out physics.

## Reproduce the causal experiment

```bash
git clone https://github.com/Vectigen/tierra-plus.git
cd tierra-plus
uv sync --dev
uv run pytest -q
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
uv run --with h5py==3.16.0 python -m examples.causal_reliability \
  --config examples/configs/causal-reliability-v1.json \
  --output /tmp/tierra-causal
```

The predictor and analytic controls use NumPy. HDF5 loading requires `h5py`; plotting
is separate and optional. No GPU, hosted model or paid service is required.

## What would change the conclusion?

**Prior shift:** a small neural predictor must first fit the training distribution
well. Only then can poor prediction and interval coverage under a reversed nuisance
correlation qualify as the specified failure. The exact training-prior Bayes
estimator is a mandatory control: ordinary Bayesian prior dependence must not be
presented as a distinctive neural defect. The deployment-prior oracle shows the
performance possible when the changed prior is known.

**Hidden intervention:** a nuisance direction selected on an independent discovery
split is removed without retraining. On untouched test pairs, it must reduce
nuisance response, preserve signal response and approach an analytically constrained
linear predictor's error. Random hidden directions, a nuisance-projected estimator
and a network trained with independent nuisances test whether the internal
intervention adds anything useful. Failure stops promotion of the correction.

**Identifiability:** target and nuisance signatures range from orthogonal to exactly
collinear. In the collinear case, spectral evidence cannot identify both amplitudes;
the prior can still produce a finite posterior. The unregularized estimator must
refuse this case rather than manufacture an estimate. These deliberately mixed
directions are statistical stress tests, not validated contamination physics.

All three comparisons are defined in the [protocol](docs/causal-reliability-protocol.md).
Approximate neural intervals use validation residuals, never test residuals. The
hidden intervention is coordinate-dependent and does not identify a unique circuit
or guarantee concept erasure. No novelty claim is made for neural retrieval,
sensitivity analysis or calibration; the protocol links the relevant prior work.

## Analytic controls

```python
from tierra_plus.diagnostics import gaussian_posterior, spectral_design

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

## Supporting spectral inference

The existing components remain available: validated `Spectrum` objects, bounded
uniform-prior `SpectralLikelihood`, seeded `NestedSampler` with weighted posterior
samples, top-hat tabulated-spectrum binning, supplied-intensity stellar mixing,
and public-asset provenance. The Gaussian causal oracle is separate from the
uniform-prior nested-sampling bridge.

```bash
uv run --extra inference python examples/synthetic_retrieval.py \
  --seed 42 --output /tmp/tierra-demo.json
```

The [synthetic retrieval tutorial](docs/tutorials/index.md) checks inference against
an analytic linear solution. Its [20-run repeated-noise check](examples/results/README.md)
is a software check with fixed truth, not prior-predictive calibration.

The [published WASP-39b PRISM check](examples/results/wasp39-prism/README.md)
uses the original CC-BY-4.0 observations and authors' fixed PICASO model. On 127
retained bins, the template plus a depth offset gives χ² = 247.891 for 126 degrees
of freedom; the flat null gives 1751.400. Both leave excess residual scatter under
the assumed independent errors. The template was selected using these data, so
this is a conditional, in-sample check, not a fresh retrieval or molecular detection.

The `tierra` and `petitRADTRANS` adapters remain deferred interface contracts and
fail explicitly. `tierra-plus retrieve ...` does not run the causal experiment.
NEO characterization is unimplemented and outside the active research direction.
Promotion to physical retrieval claims has explicit [research gates](BACKLOG.md).

## Verify and read

```bash
uv run ruff check .
uv run black --check .
uv run mypy src
uv run pytest -q
LC_ALL=C LANG=C uv run sphinx-build -M html docs docs/_build -W
uv run python scripts/bootstrap_public_data.py --verify-only
```

See the [documentation](docs/index.md), [theory and references](docs/theory/index.md),
[API](docs/api/index.md), and deferred [backend integration contract](docs/backend-integration.md).
For scientific outputs, retain input and source hashes, configuration, model weights,
split identities, raw predictions and failed checks. A passing software test does
not establish reliability on real observations.

Public-data downloads become visible at their destination only after checksum
verification; failed transfers are discarded and existing files are never replaced.
Use the locked development environment for patched tooling dependencies. Tagged
releases build without publishing credentials, then pass the built distributions
to a separate publishing job.

Code is Apache-2.0 licensed; see [LICENSE](LICENSE). Published spectral assets
retain their separate attribution and CC-BY-4.0 terms, including the
[prepared physical grids](examples/data/physical-grid/README.md).
