# Four offsets and one reference star

**17 December 2026 · Simulation design fixed before count generation**

The [companion correction](blend-transfer-protocol.md) reduced temperature
error on Bobcat blends and damaged the matched single stars. This follow-up
changes what the receiver measures. Can a separate J-band spatial probe tell
the inverse model when to use that correction? The spectral outcomes are
already known. The probe outcomes have yet to be generated. The experiment
tests a mechanism and cannot validate a telescope or identify an actual binary.

## Proposed measurement

Use four equal exposures at (+h,0), (0,+h), (0,−h), (−h,0) and repeat on
a single reference star. Units are the standard deviation of an ideal circular
Gaussian *intensity coupling* response. Use the same incident photon budget
at each radius. Independent Poisson counts have means

```text
N/4 × gain[j] × sum_i flux_fraction[i] exp(−(p[j]−r[i])ᵀ A (p[j]−r[i])/2).
```

Here A is diagonal with inverse squared widths. Gains are (1, 0.99, 1.01,
1.02). For each object allocate N=10,000 photons in units of expected counts
if perfectly centred at unit gain. Count losses are real. There is no
redistribution of lost photons. The equally bright reference adds another
10,000. These are normalized budgets, with no specified exposure in seconds.
The model omits background, read noise, scintillation and overhead.

Place the four counts in row-major order in a two-by-two table. Under the
single-source null the product ratio of the diagonal means to the off-diagonal
means depends on gains and the quadratic coupling shape, but is independent
of source brightness and constant pointing. The reference shares those
nuisances in the main experiment. Use the one-sided exact conditional test
of equal odds ratios at 0.01. Select the Mixture estimator if rejected and
Single otherwise, retaining its original score, threshold and intervals. No
fitting, tuning, target-specific width estimation or post-selection widening.

## Predeclared comparisons

Use all 1,152 single and 1,152 blend decisions per rule from the previous
transfer, in draw, temperature, metallicity order. Assign one count observation
per coordinate and draw. Keep 75% and 25% of incident J light at positions
±d/2 around the midpoint in blends. Simulate a single emitter at the midpoint
for the counterfactual singles. The known projected axis is x unless specified.
Add independent N(0,0.15²) pointing errors per axis for target and reference,
fixed across their four exposures. Share pointing and reference counts across
the single and blended counterfactual. Draw separate target counts. Use PCG64
with SeedSequence([20261217,3,case_index]), in the order below. For each case
draw pointing (2,1152,2), reference counts, single counts and blend counts.

| Index | Radius h | Separation d | Coupling widths (x, y) | Purpose |
|---:|---:|---:|---|---|
| 0 | 2 | 1 | (1.04, 0.96) both | Primary result |
| 1 | 0 | 1 | As above | Matched-time stationary control |
| 2 | 1 | 1 | As above | Less displaced, higher throughput |
| 3 | 2 | 0.5 | As above | Closer pair |
| 4 | 2 | 1 | (1, 1) both | 45° orientation, expected blind spot |
| 5 | 2 | 1 | (1.04, 0.96) target, (1, 1) reference | Deliberate calibration failure |

Compare with the same target-only table tested against unit odds, ignoring
anisotropy and gains. Keep all cases. Neither test can assign a component's
spectrum on its own. Use the unchanged Single, Mixture and Widen results
as additional controls. The stationary control receives the identical
exposure allocation and downstream rule. This comparison does not optimize
other uses of those photons. Conditional on the spectral state the probe
counts are independent of the earlier magnitude noise.

## Primary decision

Require all of the following for a positive **simulation** result in case 0.

1. Single-star trigger fraction ≤2% and blend trigger fraction ≥80%.
2. Lower mean absolute temperature error on blends than the stationary control.
   Increase on singles ≤5 K relative to the always-Single estimator.
3. Reduce the average absolute change in inferred temperature under blending
   relative to the stationary control. Keep the true primary, gravity,
   metallicity and magnitude noise fixed inside each pair.
4. Reach 70% acceptance and 85% coverage among accepted estimates, pooled
   separately on singles and blends.

Report CRPS, accepted-and-covered fraction, accepted misses, interval width,
throughput, triggers, paired error changes, regressions and exposure costs.
Check the previous stricter comparison with Widen separately. The new gate
cannot erase the earlier failure. Counts are Monte Carlo replicates, never
a binary occurrence rate. A 1% statistical test is a statement about an
ideal null distribution, not a 99% probability of binarity.
