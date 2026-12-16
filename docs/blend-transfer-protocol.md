# Does a companion model help on a second grid?

**17 December 2026. Follow-up designed after inspecting the first audit.**
The [first comparison](cross-grid-protocol.md) found that allowing clouds
helped on cloudy inputs. When a simulated companion contributed 25% of
J light, just 666 of 1,206 accepted intervals covered the primary temperature.
The prior analysis already exposed individual Bobcat states. Bobcat blends
and the following correction have not been evaluated at this point. This
is a stress test of a proposed mechanism, not a blind population validation.

## Matched transfer test

Keep the [two published releases and 14 bands](cross-grid-protocol.md).
Train on Diamondback support gravities only. Calibrate on clear Diamondback
at 100 m/s². Test exclusively on Bobcat at log g = 5.0 cgs, including a
paired single-star control for each blend. Choose primaries 1300–2400 K
in steps of 100 K, at all three metallicities. The lower cut ensures every
support primary allows each companion prescription. This deliberately
changes the target domain relative to the first study.

The 36 injected mixtures combine a Bobcat primary and a companion 300 K
cooler at the same gravity and metallicity. Use 25% secondary J-band flux,
as before. No fitting template has either that temperature gap or that
fraction. Retain the matched 36 Bobcat singles to measure damage when no
companion is present.

## Interventions

Compare the same cloud-inclusive support as in the first study with
each of three rules.

1. **Single.** Fit one atmosphere, marginalizing over cloud state,
   metallicity and support gravity. Use the primary domain above.
2. **Mixture.** Marginalize over one atmosphere (prior weight 1/2) and
   four paired templates (1/8 each). Use all combinations of 200 or 400 K
   cooler with secondary J fractions of 10% or 35%. Within a pair share
   gravity, metallicity and cloud setting. Add fluxes under the specified
   normalization. These weights are a design assumption, not a measured
   binary fraction.
3. **Widen.** Keep the single fit, extend only the hot end of its reported
   interval by one grid step, capped at 2400 K. Reapply the same width cap.
   This simple directional adjustment tests whether higher coverage could
   be obtained by widening alone. Do not change the point estimate.

Use the same Gaussian observation law, grey offset, central 90% intervals,
higher 90th percentile calibration rule and ≤300 K width cap as the first
study. For each draw 0–31 use NumPy PCG64 with SeedSequence([20261217, 2, draw])
to generate two independent 36 × 14 normal arrays, calibration then test.
Reuse the test noise across all arms and both versions of each coordinate.
Keep every result. Report acceptance, coverage given acceptance, their
product, unconditional mean absolute error (MAE), mean interval width and
per-coordinate changes. Also report the continuous ranked probability
score (CRPS) on all observations using the discrete CDF sum with a 100 K
step. The widening control retains the original posterior and CRPS.

## Decision fixed before the new fit

Call the mixture an improvement worth taking to a new grid only if all hold.

- On Bobcat blends, MAE and CRPS both decrease relative to Single and the
  accepted-and-covered fraction exceeds both Single and Widen.
- On untouched-in-form Bobcat singles, MAE increases by at most 5 K and
  the accepted-and-covered fraction declines by at most two percentage points.
- The mixture reaches 70% acceptance and 85% conditional coverage in
  aggregate on each of singles and blends. Report per-draw failures too.

These are descriptive criteria on this finite design. Quantify regressions
without changing the cutoffs. Repeated noise draws cannot establish how
common such systems are. A useful estimator would require validation on
independently characterised pairs including different gravities, contrasts,
cloud states and noise correlations.
