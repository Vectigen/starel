# Choosing a single or binary fit by evidence

17 December 2026. The 47.94% primary-temperature error crossing and 14.25%
joint-yield crossing are known. This is a new analysis of an exposed benchmark.
Freeze these choices before computing any new likelihood ratio or score.
Keep the earlier experiment unchanged.

## A. Exactly matched colour evidence

Rebuild all 36 Bobcat primaries, simulated companions, 32 paired noise draws,
14 bands, support, 0.05 mag noise and calibration observations in the
[original transfer protocol](blend-transfer-protocol.md). Evaluate the likelihood
on the 13-dimensional space orthogonal to a common magnitude offset. Equal
normalization constants cancel. Average likelihoods over the 12 primary
temperatures and the 54 single settings or 216 paired settings per primary.
The two models have separate, normalized priors. Compare the log evidence
difference with zero, selecting a pure two-component fit only if positive.
Keep ties single. Also test prior binary probability 0.10 (threshold ln 9).
Contrast both hard choices with a posterior average under each prior, always
single and always binary. The 50% average must reproduce the original mixture.

Use posterior means, discrete central 90% intervals and the original 300 K
width cap. Calibrate each rule's minimum chi-square threshold on that draw's
36 calibration cases (higher 90th percentile). Use the chosen model's minimum
for hard choices and the union minimum for averaging. Score rejected cases
in mean absolute error and CRPS. Joint yield divides the count both accepted
and covering by all cases. Also report sensitivity, false-positive fraction,
paired state deletions and linear break-even blend shares against single,
including dominance and no-crossing cases. Keep prior odds fixed while varying
evaluation share. No threshold optimization. Evaluate the existing seven
criteria on the equal-odds hard choice. An evidence ratio is not a probability
of physical binding.

## B. Evolutionary support audit

Compare the official species release with a pinned upstream source. Verify
both PARSEC and the Bobcat evolution inputs against the relevant checksums.
Count the PARSEC rows with finite, positive mass, valid luminosity and
temperature between 1300 and 2400 K, and count those also within log g
3.5–5.5. Do not extrapolate or silently substitute stars for brown dwarfs.
Check domains before designing a separate experiment with real evolution
tracks, an absolute flux scale and paired components of the same age. Freeze
that experiment separately before simulating observations. Keep its results
apart from A because the original J fractions were set by hand.
