# A coeval synthetic SED test with species

17 December 2026. Frozen after inspecting source and track domains, before
generating any mock photometry, fitting objects or measuring model preference.
This second test is separate from the [colour experiment](evolution-evidence-protocol.md).

Use species at 957dcd5f6864b39cd40ed6f9b780009bce386b18. The 0.11.2 wheel
does not expose this option. Initialize FitModel for one and two objects with
the solar Sonora Bobcat atmosphere and sonora-bobcat+0.0 evolution tracks.
Fix parallax to 50 mas and metallicity to zero. The tracks supply temperature,
radius and log gravity. Require common age, mass ordering and physical flux
addition. Omit the optional joint ordering of radius and temperature. Do not
fit free temperatures, component normalizations or angular separations.

## Observation

Use eight synthetic photon-counting trapezoids in microns with outer
bounds (0.98,1.10), (1.16,1.34), (1.36,1.48), (1.50,1.80), (2.00,2.35),
(3.15,3.45), (3.55,4.00), (4.40,4.95). Each taper occupies 10% of its
full width. Retain native model wavelength sampling. These are ideal filters.

Cross ages 310, 530 and 870 Myr with primary masses 37, 43, 49 and 55
Jupiter masses and mass ratios 0.55, 0.75 and 0.95. Retain all 36 states.
Each ratio has its own paired single control. For each draw 0–31 generate
one 36 × 8 standard-normal matrix with PCG64 SeedSequence([20261217, 7,
draw]) in age, primary mass, ratio order. Reuse across scenes and fits.
Independent Gaussian errors have standard deviations of 5% of each scene's
noiseless band flux. Supply their actual values to both fits. Preserve
the entire set including rare or ambiguous cases.

## Fitting

Use explicit normalized, discrete midpoint priors. Age uniform over
200–1000 Myr and primary mass uniform over 34–58 Jupiter masses in both
models. In binaries draw q uniformly over 0.5–1 independent of those
coordinates. This conditions on mass order without sacrificing half the
binary prior volume. Enumerate 10 × 12 × 10 midpoints and repeat at
20 × 24 × 20, omitting q for singles. Report the finer grid as primary,
including grid sensitivity and every model-choice flip. Do not interpret
as converged continuous inference. Reject unphysical grid points and report
the count. Check the vectorized flux likelihood against actual FitModel
evaluations for both models at the first, middle and last grid nodes and
the first and last mock object per panel, at absolute tolerance 1e-5 in log
likelihood. Stop interpretation on disagreement. All applied priors and
the evidence integration are explicit here, outside the sampler.

Use posterior mean primary temperatures and central 90% intervals. Compare
always single, always binary, hard selection at positive log Bayes factor,
and posterior averaging with equal odds. Repeat selection and averaging
with a 10% prior probability of binaries. Ties go to single. Report errors,
interval coverage, mean width, true and false positive rates, and crossings
for mean absolute error. No rejection gate. These are unconditional
intervals, so comparisons with earlier accepted-and-covered results are invalid.

As a matched ablation repeat the fine fit with a common unknown positive
multiplicative flux scale, uniform from 0.4 to 2.2, integrated analytically
with the same error bars. Verify the marginal likelihood against numerical
quadrature. Do not change the observations. This tests how strongly absolute
flux constrains the decision under an explicit nuisance prior. Report
disagreement between regimes, including results by injected mass ratio.
All results are conditional on the assumed tracks, noise, sample and filters.
No observed binaries, population prevalence or physical association claims.
