# Can cloud freedom hide a real companion?

17 December 2026. Frozen after the Gl 417BC development case. The source
tables, the known multiplicity of the systems and selected component
measurements have been inspected. This is retrospective. No cloudy
inference on them has been made. Keep all results, including exclusions.

## Panel and held-out quantities

Use the L-primary systems with a quoted log total mass uncertainty
below 0.05 dex in Table 7 of [Dupuy & Liu 2017](https://doi.org/10.3847/1538-4365/aa5e4c)
with a direct parallax in Table 8 and catalogued integrated 2MASS J H Ks
in Table 9. List objects without direct parallaxes. Keep Gl 417BC
separately at the same 21.93 ± 0.21 pc as the earlier check. Record
out-of-support masses, known higher multiplicity, ambiguous labels,
lower quality sources and prior exposure. Do not select by model score.
Use only integrated light and distance for fitting. Withhold the total
dynamical mass and unsigned J H Ks contrasts for prediction checks.
Some contrasts are derived from other bands and share data with the
totals. They are descriptive checks, not independent detections.
No real single-star ground truth or false-positive rate is inferred.

## Treat cloud physics as a nuisance

Use solar Diamondback spectra, synthetic 2MASS photon photometry, zero
magnitude CALSPEC Vega and the hybrid solar evolution table. Verify radii
against luminosity and gravity before using them. Check the archive's
radius header against the species reader. Linearly interpolate the
track in log age and linear mass within each tabulated age, then
the band surface flux in nominal temperature and log gravity. Reject
outside 900–2400 K or log g 3.5–5.5. Sum component flux at a shared
distance. No extrapolation. Keep the previous integration and surface
normalization warning. Repeat after scaling spectra individually to
σT⁴ before band integration. No post hoc choice of normalization.

Use midpoint grids of 12 log-spaced ages from 0.2 to 8 Gyr, 16 uniform
primary masses from 25 to 82 Jupiter masses and 10 uniform mass ratios
from 0.5 to 1. Double each count for the primary results. Keep only
age and primary mass nodes admitting at least one secondary, in both
hypotheses. Weight these nodes equally. At each node normalize the mass
ratio prior over valid secondaries. Flag any loss of support. The cloud
settings are clear and fsed 1, 2, 3, 4, 8. Compare a single object with
a coeval pair with a shared cloud setting and a pair with independently
drawn settings. Allow both components to have the same setting in the
independent model. Use equally weighted settings. Compare each binary
model separately to the same single at equal model odds.

## Scores and limits

Assume independent Gaussian magnitude errors plus a shared linearized
distance modulus uncertainty. Use published errors and repeat with an
additional independent 0.10 mag per band. Report log evidence differences,
minimum χ² and an inconclusive flag if neither minimum is ≤11.345.
Keep the relative preference and adequacy separate. Require the
winning fit itself to pass to make a descriptive choice. Repeat each
fit leaving out one band at a time. Compute the log density of the
omitted measurement by subtracting the retained log evidence from the
joint log evidence, including normalization and shared errors. Compare
summed scores and prediction errors at matched settings. Never tune a cut
or claim independent trials from repeated bands. Report posterior median
total masses, central 90% intervals and expected unsigned component
contrasts even if a fit fails. Keep every coarse/fine pair.

## Synthetic controls

Sample 48 age and primary mass cells uniformly without replacement
from the fine support using NumPy PCG64(20261217). Select one valid
mass ratio per cell uniformly, a random primary setting, and a distinct
secondary setting by a uniform cyclic offset from 1 to 5. Generate
one single, a shared-setting pair and a different-setting pair per
cell. Pair the standard normal noise across all three, with 0.05 mag
independent band errors and a 0.03 mag shared distance error. Use raw
spectra and fit on the coarser grid. Report selection, adequacy and
errors by scene with no removals. Count disagreements by cell. The
family is shared across generation and fitting. This is a numerical
control and cannot establish performance on unseen systems.
