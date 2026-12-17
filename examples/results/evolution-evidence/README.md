# When a known binary looks single

17 December 2026 · [Reproduce the analysis](../../evidence/README.md) · [Model predictions](gl417bc/models.csv.gz) · [Observed case](gl417bc/summary.json)

**Gl 417BC is a known binary. The clear models preferred a single object.
Both fits failed.** The combined light is redder than any allowed single or
binary in this experiment. A relative ranking alone would give the wrong
answer. Check that at least one model can explain the observations before
using its evidence to decide.

![Combined J minus Ks of Gl 417BC lies far beyond both model ranges.](gl417bc/colour.png)

## An observational check

[Dupuy, Liu & Ireland (2014)](https://doi.org/10.1088/0004-637X/790/2/133)
measured the orbit. We used the historical distance in their Table 3
(21.93 ± 0.21 pc) and the integrated 2MASS point source
[J11122567+3548131](https://academic.oup.com/view-large/92549864).
The [IRSA catalog](https://irsa.ipac.caltech.edu/Missions/2mass.html) gives
J = 14.584 ± 0.033, H = 13.499 ± 0.032 and Ks = 12.721 ± 0.028 mag.
The implied J − Ks is 1.863 ± 0.043 mag assuming independent band errors.
A common distance offset cancels in the colour. We withheld the orbit, age,
contrasts and resolved photometry. This is one retrospective positive control.

The solar Sonora Bobcat grid reaches only 1.015 mag for one object and
1.014 mag for two at the finer resolution. Our independent integration
of the spectra through the [SVO 2MASS filters](https://svo2.cab.inta-csic.es/svo/theory/fps/index.php?mode=browse&gname=2MASS)
gave maxima of 1.012 and 1.011 mag. Both calculations use the same
atmosphere family. They check the photometry implementation.

| Fine grid calculation | Added error per band | Minimum χ² single | Minimum χ² binary | ln(Z binary / Z single) |
|---|---:|---:|---:|---:|
| Published magnitudes | 0 | 440.56 | 567.70 | −66.00 |
| Integrated spectra | 0 | 447.12 | 578.27 | −68.45 |
| Published magnitudes | 0.10 mag | 38.93 | 50.28 | −7.84 |
| Integrated spectra | 0.10 mag | 39.56 | 51.31 | −8.13 |

Both hypotheses exceeded the [predeclared](../../../docs/evidence-gl417bc.md)
gross residual limit of 11.345 in all eight comparisons, including the
coarser grid. The diagnostic is descriptive. The extra error is a sensitivity
test. **The photometric decision is inconclusive.** The known orbit remains
the evidence for multiplicity. This experiment cannot separate missing cloud
physics from restricted parameter support or other model errors.

## How often does choosing the winner improve temperature?

[Colour protocol](../../../docs/evolution-evidence-protocol.md) · [Metrics](colour/summary.json) · [Predictions](colour/paired.csv.gz) · [Log evidence ratios](colour/log_bf.csv.gz)

For each method, interpolate its mean absolute error (MAE) between the
all-single and all-blended panels. Compare this line with the line for
always fitting a single atmosphere. The intersection gives the blend
share above which that method improves on single. Keep the fitting prior
fixed while varying the evaluation sample. Joint yield is the fraction of
all trials accepted with an interval covering the true temperature.

| Rule | MAE on singles | MAE on blends | MAE break-even | Yield break-even |
|---|---:|---:|---:|---:|
| Always single | 31.54 K | 64.03 K | Reference | Reference |
| Always binary | 60.43 K | 38.25 K | 52.85% | 23.03% |
| Choose higher evidence | 49.72 K | 48.94 K | 54.63% | 33.13% |
| Average, equal prior odds | 47.50 K | 46.69 K | 47.94% | 14.25% |
| Choose, 10% binary prior | 37.59 K | 61.59 K | 71.28% | 50.84% |
| Average, 10% binary prior | 38.29 K | 56.35 K | 46.79% | 18.09% |

The [original mixture](../blend-transfer/README.md) averages the single
and binary posteriors using their probabilities after seeing the data.
The equal-odds average and the single baseline reproduced all 4,608
original predictions and acceptance decisions within 1.37 × 10⁻¹² K.
Equal-odds selection flagged 660/1,152 singles and 761/1,152 blends and
passed only two of seven original criteria. Deleting one physical state
at a time moves its MAE crossing to 49.61–57.73% and its yield crossing
to 29.97–35.28%. These are sensitivity ranges. None of these fractions
estimates the prevalence of real binaries.

The 14-band experiment removes an arbitrary magnitude offset. It uses
36 simulated primary states, 32 paired noise draws, a 300 K cooler
secondary contributing 25% of the J flux and different atmosphere grids
for generating and fitting. The following experiments change the physics
and the observations. Their scores answer different questions.

![Comparison of temperature decisions, flux priors and cloudy false positives.](overview.png)

## What changes with a shared age and a physical radius?

[Coeval protocol](../../../docs/coeval-sed-protocol.md) · [Results](coeval/summary.json) · [Scale protocol](../../../docs/evidence-scale-sensitivity.md) · [Sensitivity](sensitivity/summary.json)

We evaluated [species FitModel](https://github.com/tomasstolker/species/blob/957dcd5f6864b39cd40ed6f9b780009bce386b18/species/fit/fit_model.py#L1790-L1870)
at every age and mass node. The pinned PARSEC table had 201 rows in
1300–2400 K at log g 3.5–5.5 and none below 2302.5 K at those gravities.
The simulated primaries span 1196–2087 K. We used solar Bobcat tracks,
which supply temperatures, gravities and radii at a common age.

For each model, Z is the mean likelihood over a normalized, uniform
midpoint grid. The fine grid uses 20 ages over 200–1000 Myr and 24
primary masses over 34–58 Jupiter masses. Pairs have 20 secondary to
primary mass ratios over 0.5–1. This gives 480 and 9,600 nodes, all
valid. We explicitly integrated these priors outside the sampler.
The accelerated flux likelihood agreed with 48 native FitModel probes
to 1.14 × 10⁻¹² in log likelihood. The common-scale integrals agreed
with 64 numerical integrations to better than 10⁻¹¹.

Both generation and fitting used the same clear atmospheres, 50 mas
parallax, eight ideal filters and 5% independent noise. There are only
12 distinct primaries, each paired at three mass ratios q, with 32 draws
per state. Keep the observations fixed and vary the fit's prior on a
common multiplier of the predicted flux. Normal priors have centre one
and are truncated at zero. The percentages give the underlying standard
deviation. The uniform prior also changes the centre and shape.

| Fit assumption | False positives / 1,152 | Pairs recovered / 1,152 | q = 0.55 / 384 | q = 0.75 / 384 | q = 0.95 / 384 |
|---|---:|---:|---:|---:|---:|
| Exact scale | 0 | 1,152 | 384 | 384 | 384 |
| 1% normal | 0 | 1,152 | 384 | 384 | 384 |
| 3% normal | 0 | 1,151 | 383 | 384 | 384 |
| 5% normal | 0 | 1,151 | 383 | 384 | 384 |
| 10% normal | 0 | 1,150 | 382 | 384 | 384 |
| 20% normal | 11 | 1,149 | 381 | 384 | 384 |
| 30% normal | 23 | 1,146 | 379 | 384 | 383 |
| 50% normal | 47 | 1,034 | 373 | 354 | 307 |
| Uniform 0.4–2.2 | 69 | 591 | 360 | 183 | 48 |

A near-twin can add light with little colour change. A free scale can
absorb that signal. These results measure sensitivity to the assumed
prior with a true multiplier of one. They do not measure a calibration
tolerance. At fixed scale the equal-odds choice cut blend MAE from
74.52 to 24.99 K. With the broad uniform scale it cut blend MAE from
75.22 to 37.01 K but raised single MAE from 15.51 to 20.25 K
(break-even 11.04%). The coarser fixed-scale grid changed no equal-odds
decisions, yet single interval coverage moved from 73.6% to 93.4% on
refinement. The quadrature is finite. All intervals here are unconditional.

## What happens when the atmosphere is missing from the fit?

[Transfer protocol](../../../docs/evidence-atmosphere-transfer.md) · [Transfer results](transfer/summary.json) · [Flux audit](../../../docs/evidence-flux-audit.md) · [Rescaled results](origin/summary.json)

Replace the generating atmospheres with solar Diamondback spectra while
keeping the Bobcat tracks and fits. This deliberately combines different
models. Omit three pairs and their controls whose secondary is below
900 K. Each setting has 33 states × 32 paired draws = 1,056 per panel.
A strong choice has a Bayes factor over 100. The last two columns also
require a binary minimum χ² ≤ 20.09 across eight bands.

| Generator | Singles selected | Pairs selected | Strong false positives | Strong true positives | Strong and within residual limit, false | Strong and within residual limit, true |
|---|---:|---:|---:|---:|---:|---:|
| Bobcat control | 0 | 1,056 | 0 | 1,052 | 0 | 1,049 |
| Diamondback clear | 0 | 1,056 | 0 | 1,053 | 0 | 1,001 |
| Cloud fsed 1 | 83 | 159 | 57 | 120 | 0 | 0 |
| Cloud fsed 2 | 54 | 168 | 13 | 136 | 0 | 0 |
| Cloud fsed 3 | 46 | 149 | 7 | 120 | 0 | 0 |
| Cloud fsed 4 | 26 | 165 | 4 | 135 | 0 | 0 |
| Cloud fsed 8 | 0 | 458 | 0 | 337 | 0 | 25 |

Across the five cloudy settings, the residual check rejected all 81 strong
false positives and 823 of 848 strong true positives. These settings reuse
the same states and noise. Rejection means the fit is inadequate. Treating
rejection as a single object would lose many real simulated pairs.

**Hold on physical interpretation.** In the [integrated surface fluxes](sensitivity/spectra.csv.gz),
87 of 400 cloudy spectra departed from σT⁴ by more than 10%. The same
check flagged zero of 80 clear Diamondback and zero of 153 selected
Bobcat spectra. In [19 targeted comparisons](origin/archive.csv.gz)
with original cloudy spectra, the largest archive differences were
0.017% in integrated flux and 0.0042% in a band. Seven of those
originals also exceeded the 10% limit. The source of that offset is
unresolved. Rescaling each Diamondback spectrum to σT⁴ raised the number
of strong cloudy false positives to 115. Again none met the residual
limit. Both versions remain available. Neither determines the false
positive rate on the sky.

## Next independent test

Before inspecting new objects, freeze a cloudy model comparison at common
age and composition, varying whether the two cloud parameters are tied.
Include single-object controls and independent resolved binaries. Use
integrated light for the inference and reserve component flux ratios and
dynamical masses for validation. Report inconclusive cases separately.
Gl 417BC is now a development example and must stay out of that test.
