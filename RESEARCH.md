# Can rotating a blended source improve a temperature estimate?

**Tierra+ · Methods and results · 17 December 2026 · Synthetic study, unreviewed**

[Full results](examples/results/rotation/README.md) · [Explorer](examples/results/rotation/explorer.html) · [Conditional tests](src/tierra_plus/diagnostics/optical.py) · [Reproduction](#reproduce-the-experiments) · [Related research](#what-is-different-here)

See also the [population decision analysis](examples/comparison/README.md) and [test on another group’s simulated spectra](examples/opacity_pairs/README.md).

## Finding

Suppose an apparently single brown dwarf is actually two unresolved sources.
Adding a companion to every fit improves primary temperatures on blends but
harms single objects. We tested a different strategy. Measure how the light
changes when the field rotates relative to a four-position optical receiver.
Use that information to choose which physical model to fit.

In a synthetic experiment with the pair direction known and the optical
response stable, a 90° rotation reduced mean absolute temperature error on
blends from **64.03 K to 46.69 K** relative to repeating the first orientation
at the same incident photon budget. The mean absolute change caused by
adding the companion fell from **78.22 K to 51.28 K**. Only three of 1,152
single-source trials selected a companion model.

**An instrument change can mimic a companion.** Altering the response width
between observations raised that count to **1,112 of 1,152**. With a random
unknown axis, only 459 of 1,152 blends were flagged. These failure cases are
central to the result.

![Blend and single-star trigger fractions with primary temperature errors in five simulated settings](examples/results/rotation/overview.svg)

This is an experiment on discrete model photometry and simulated photon
counts. It supplies no binary identification, new astronomical spectrum,
measured instrument performance or discovery probability.

## The question shared by optics and inverse modelling

In an optical downlink, the received power depends on where the light lands
and how well it couples into the receiving mode. A change in pointing can
look like a change in brightness. Work on [satellite-to-ground fibre coupling](https://opg.optica.org/josaa/abstract.cfm?origin=search&uri=josaa-35-1-148)
and [telescope injection](https://arxiv.org/abs/2005.10737) motivates treating
the receiver as a part of the measurement model.

A blended spectrum presents a related difficulty. Changing the proportion
of a cooler companion's light can look like a change in the primary's
temperature. [Spectroastrometric separation](https://arxiv.org/abs/astro-ph/0408284)
and [spectral binary templates](https://arxiv.org/abs/0912.3808) offer
different sources of information about that problem.

Here the physical intervention is on the **measurement**. The primary and
its photometric noise remain fixed while we add companion light. A second
intervention rotates the sky relative to the detector. The test statistic
should stay quiet for one emitter under the stipulated calibration bound.
The downstream estimate should remain accurate for both single and mixed
scenes. A constant-temperature estimator would be perfectly invariant and
scientifically useless. We therefore score both stability and truth error.

## Experimental sequence

The original [16-band Sonora result](examples/results/sonora-photometry-evaluation/README.md)
failed on cloudy states. It remains unchanged. Each new design was committed
before running that stage. Each subsequent stage was informed by earlier
results. These are prospective decisions inside an iterative study on
reused states, with no independent preregistration or blind sky validation.

| Step | Frozen design | Main comparison | Outcome |
|---|---|---|---|
| 1 | [14-band transfer](docs/cross-grid-protocol.md) · `9557786` | Add cloud physics at the same training gravities | [Cloudy MAE fell from 117.8 to 22.6 K](examples/results/cross-grid/README.md). Clear-state and cross-release errors increased slightly. |
| 2 | [Companion prior](docs/blend-transfer-protocol.md) · `7e09e14` | Mixture versus one atmosphere and a wider interval | [Correction failed](examples/results/blend-transfer/README.md). On singles MAE rose from 31.5 to 47.5 K. |
| 3 | [Controlled offsets](docs/probe-design.md) · `419ccf3` | Four positions on source and reference | [Matched control passed](examples/results/optical-probe/README.md). A mismatched reference caused 1,084 false triggers. |
| 4 | [Optical stress](docs/receiver-stress-design.md) · `698b553` | Cross versus reference-free line under a finite pupil | [Both failed](examples/results/receiver-stress/README.md). The line test lost sensitivity or false-alarm control. |
| 5 | [Paired rotation](docs/rotation-design.md) · `ec05c72` | Same target twice with or without a 90° change | [All four preselected simulation cases passed](examples/results/rotation/README.md). Unconstrained response changes and unknown axes remain unresolved. |

The five stages use distinct designs. Only within-stage comparisons share
the relevant controls. The final rule selects from the second study's fixed
temperature predictions. It cannot improve the conditional model for an
individual blend once the correct class has been selected.

## Spectral calculation

We use [Morley et al.'s Diamondback](https://doi.org/10.5281/zenodo.12735103)
for the estimator and [Marley et al.'s Bobcat](https://doi.org/10.5281/zenodo.5063476)
for transfer. Both are Sonora products and share physical assumptions.
The aligned 14-band comparison uses MKO Y, J, H, K, L′, M′, four IRAC and
four WISE filters. Similar filter names in other systems are excluded.
A grey magnitude offset is integrated out under a common flat prior.
The same independent 0.05 mag noise law applies to every band.

For the final test the primary grid runs from 1300 to 2400 K in steps of
100 K at three metallicities. Gravity is held out between support, calibration
and testing. With probability one half the mixture arm uses a single atmosphere.
The other half is divided over secondary temperature gaps of 200 and 400 K
and secondary J fractions of 10% and 35%. Simulated blends use **300 K and 25%**,
which are absent from that template bank. For each band we scale the companion
flux to the prescribed J ratio, sum fluxes and convert back to magnitudes.
The injected ratio does not impose a coeval evolution model.

We enumerate the finite posterior over temperatures and nuisance rows. The
point estimate is the posterior mean. Acceptance requires a calibrated fit
score and a central 90% interval at most 300 K wide. The [recovery test](examples/cloud_audit/checks.py)
uses a separate scalar likelihood. The [selective error bound](examples/results/cross-grid/README.md)
found no pair separated by more than 300 K that *forced* failure in a simple
two-state experiment. That result leaves model inadequacy and multi-state
ambiguity open.

## From a measurement to a model choice

Place equal-time probes at (+h, 0), (0, +h), (0, −h), (−h, 0). Arrange their
photon counts as a two-by-two table in that order. Call the ratio of the
products of diagonal and off-diagonal **expected counts** θ. An observed
zero is allowed. The test never divides observed counts.

### Why a single emitter can cancel

For a source at position **r** and positive quadratic response matrix **A**,
take expected counts proportional to gain times
exp[−(**p** − **r**)ᵀ **A** (**p** − **r**)/2].
Adding log means at opposite offsets cancels the term linear in **r**.
Subtracting the two sums also removes total light and the source-dependent
constant. What remains is

```text
log θ = log(g₁g₄ / g₂g₃) + h²(Ayy − Axx).
```

A matched reference cancels these unknowns under the single-source model.
For a circular Gaussian of width σ and two emitters with separation components
dx, dy, let w be the secondary's fraction of coupled light at zero offset.
After dividing by the single-source ratio, the two-source response is

```text
[1 + 4w(1−w) sinh²(h dx / (2σ²))] / [1 + 4w(1−w) sinh²(h dy / (2σ²))].
```

This follows by multiplying the sums of the two exponentials at opposite
offsets. Equal absolute projections give a blind direction. For a small
aligned separation the excess log ratio scales with separation squared.
Poisson fluctuations shrink with the inverse square root of exposure.
At fixed geometry, halving an already small separation can therefore cost
about 16 times as many incident photons for the same local signal to noise.
It is a small-separation scaling, with no universal exposure prediction.

### How rotation changes the inference

For two observations of the same stationary point, **any** positive response
that repeats up to a common intensity factor gives identical odds. An elliptical
Gaussian can additionally tolerate independent static pointing offsets in
each orientation. A general diffraction pattern cannot. We modelled a circular
pupil with Gaussian radial apodization, normalized by the on-axis response.
A [direct angular integration](tests/test_cloud_audit_pupil.py) checks the
[independent Bessel-series calculation](examples/cloud_audit/pupil.py).
The receiver samples a synthetic J-band channel. It is separate from the
14-band photometry and conditionally independent of its noise.

Let k denote the first cell in table one. Hold fixed the margins of each
table and the sum of their first cells. For independent Poisson observations
this leaves one integer degree of freedom. Conditional probability is
proportional to

```text
exp(k δ) / product of all eight cell factorials,
where δ = log θ₁ − log θ₂.
```

This is an application of [exact inference for several contingency tables](https://academic.oup.com/biomet/article-abstract/58/1/129/224327).
The ratio of probabilities at two values of δ increases with k when δ increases.
Consequently the largest upper-tail probability under δ ≤ 0.12 occurs at
0.12. We select the companion model only if that inclusive tail is ≤0.01.
This controls an ideal conditional false-alarm probability **only when the
bound holds**, with independent Poisson counts and the specified sampling.
The allowance of 0.12 is a design assumption. It has no laboratory certification.

For comparison, [four collinear offsets](docs/receiver-stress-design.md)
condition away a quadratic log response using the third finite difference
(−1, 3, −3, 1). At matched cost the method flagged 302 of 1,152 Gaussian
blends. Under the finite pupil it falsely flagged 566 of 1,152 singles.
Conditioning works only for the nuisance family that was actually removed.

## Interpreting the gain

Each optical comparison allocates 20,000 incident count units across two
sets of four exposures. Off-axis loss matters. In the stable finite-pupil
case the target delivered an average of 2,238 detected counts in blends
and 1,935 in singles. Exposure units do not include field-rotation time,
weather or calibration. Single and blended scenes use 36 primary coordinates
and 32 noise draws each. Repeated draws estimate simulation variation.
They do not expand the sample to 1,152 independent stars.

| Rule on blended inputs | MAE over all (K) | Covered / accepted | Covered / all | Mean width (K) |
|---|---:|---:|---:|---:|
| One atmosphere | 64.03 | 477 / 925 | 41.4% | 43.1 |
| Widen the hot end by 100 K | 64.03 | 913 / 925 | 79.3% | 134.4 |
| Always allow a companion | 46.69 | 808 / 885 | 70.1% | 105.6 |
| Stationary spatial control | 64.03 | 477 / 926 | 41.4% | 43.1 |
| Rotate, stable finite pupil | 46.69 | 808 / 885 | 70.1% | 105.6 |

A cheap widening rule still wins on accepted-and-covered yield. It leaves
the original error untouched. Always including a companion obtains the same
blend MAE as rotation but raises single-star error to 47.50 K. Rotation
holds that error at 31.48 K in the stable case. A trigger and an accepted
temperature are separate decisions. In this setting all 1,152 blends
triggered and only 885 temperatures were accepted.

Against the stationary control, mean blend error fell by 17.34 K (27.1%)
and paired temperature shift fell by 26.94 K (34.4%). Nine of 36 underlying
blended states had **larger** mean errors than the one-atmosphere model.
For the worst state that increase reached 72.82 K. See the
[coordinate changes](examples/results/blend-transfer/changes.csv).
Success on aggregated metrics does not protect every temperature.

## What is different here?

The research contribution proposed for review is a **testable link between
a controlled optical measurement and the decision to trust a spectral
estimator**. It includes an exact conditional rule, an explicit calibration
budget, a matched stationary control and an independent reduction from
recorded counts. Several ingredients have substantial prior art.

| Line of work | What it contributes and what remains different |
|---|---|
| [Cross-grid retrieval comparisons](https://arxiv.org/abs/2305.07719) and [2026 JWST retrievals](https://arxiv.org/abs/2604.05104) | Motivate checking model-family mismatch and confronting real spectra. The present labels come from model photometry. |
| [Field rotation](https://arxiv.org/abs/astro-ph/0512335) and [kernel amplitudes](https://academic.oup.com/mnras/article/463/4/3573/2646318) | Rotation and combinations that reject instrumental errors are established techniques. Our data are direct coupling counts with a specified conditional nuisance law. |
| [Photonic lantern spectroastrometry](https://arxiv.org/abs/2409.09120), [on-sky demonstration](https://arxiv.org/abs/2510.19911) and [2026 calibration work](https://arxiv.org/abs/2608.22548) | Show why real receivers need explicit wavefront and misalignment calibration. Our four samples are a simplified response model. |
| [Spatially resolved spectroscopy by mode sorting](https://arxiv.org/abs/2409.01190), [on-sky binary testing](https://arxiv.org/abs/2606.18025) and [blind superresolution theory](https://arxiv.org/abs/2610.28089) | These address spatial information in different measurement regimes. We establish no quantum optimum, angular resolution record or hardware detection. |
| [Nonparametric causal identifiability](https://arxiv.org/abs/2306.00542) | Identifiability results require specific assumptions about interventions and mixing. The known synthetic interventions here test response to a specified change. They cannot prove latent causal understanding. |
| [Spectral model-informed networks](https://arxiv.org/abs/2609.33062), [Bayesian discrete-loss inversion](https://arxiv.org/abs/2510.15664) and [surrogate inversion](https://arxiv.org/abs/2602.04537) | Useful when a forward operator or differential equation is too costly to evaluate. Exact template enumeration is tractable here. A new surrogate would have to beat that baseline and quantify approximation error. |
| [Conformal prediction under covariate shift](https://arxiv.org/abs/1904.06019) | Coverage under shift requires additional assumptions. The empirical score threshold in this study carries no distribution-free guarantee for arbitrary missing physics. |

The literature check did not establish priority for the complete combination.
Any publication would need a broader search for the same statistical design,
including non-astronomical optical metrology, calibration and exact regression.

## What would change the conclusion?

1. **Measure the calibration budget on withheld singles.** Use a two-source
   optical bench with variable contrast, known beam displacement and repeated
   orientations. Record raw counts, dark current, centring telemetry, gain,
   wavelength and wavefront residuals. Separate calibration sessions from test
   nights. Check the empirical distribution of the odds drift before selecting
   a tolerance on fresh data. A change of response can be indistinguishable
   from a real second source in this statistic.
2. **Blind the angle, brightness ratio and source count.** On a new sample
   compare multiple orientations with an optimized fixed receiver, direct
   imaging, the wider-interval control and a probabilistic joint likelihood.
   Equalize elapsed time, overhead and incident flux. Propagate the cost of
   learning the axis. Include background, temporal correlation, chromatic
   response, unequal gains and non-Poisson noise. Freeze the intervention and
   coverage rule before revealing labels.
3. **Measure temperatures externally.** Use independently resolved systems
   with component spectra, bolometric fluxes, distances and radius information.
   Block by system and observing night. Test the inferred primary against
   an external constraint with its uncertainty. Neither photometric model
   family provides that validation.
4. **Test the idea in optical links separately.** With a controlled optical
   source and logged coupling, compare an imposed pointing change, a true
   source-power change and a detector-response change. Score incorrect
   interventions and loss of coupled power under identical disturbances.
   A result on binary photometry says nothing quantitative about link margin.

## Reproduce the experiments

From a checkout with Python 3.11 and [uv](https://docs.astral.sh/uv/), run

```bash
uv sync --locked --dev
uv run --locked python -m examples.cloud_audit.replay
uv run --locked python -m examples.cloud_audit.replay --full
uv run --locked pytest -q
```

The first replay verifies table hashes and independently reconstructs all
41,472 nominal and guarded rotation choices. The second downloads two pinned
archives (about 1.2 MB total), checks them, regenerates all five studies in
a temporary directory and compares every table and summary. To work offline
after setup, supply `--archives PATH` with the original `photometry.zip` and
`evolution_and_photometery.tar.gz` files. The spelling is the archive's.
Numerical comparison allows 10⁻⁸ absolute or 10⁻⁹ relative tolerance.
The independent count recurrence requires identical choices and probability
agreement to 10⁻⁹. It checks computational consistency using the same observations.

[Source attribution and licences](examples/results/cross-grid/README.md) ·
[Software citation](CITATION.cff) · [Previous negative results](examples/results/README.md)
