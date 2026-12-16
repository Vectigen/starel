# Cross-grid temperature audit

**Design fixed on 17 December 2026, before new temperature fits.** The failed
[16-band experiment](../examples/results/sonora-photometry-evaluation/README.md)
is already exposed. Its protocol, one noise draw, rules and result stay frozen.
The following is a new diagnostic with one additional model release. Its inputs
and column headers were inspected to establish compatibility. No Bobcat fit
informed this design. This is a repository timestamp, not external preregistration.

## Questions

1. Does adding the missing cloud parameter improve temperature recovery on the
   cloudy Diamondback states relative to the identical cloud-free calculation?
2. Does that gain survive a change of atmosphere release on cloud-free inputs?
3. Can two states more than 300 K apart be so similar that even optimal selective
   classification cannot achieve both decision targets for that specific pair?
4. How sensitive is primary-temperature inference to unresolved companion light?

## Data contract

Use the [Diamondback release](https://doi.org/10.5281/zenodo.12735103) and the
[Bobcat release](https://doi.org/10.5281/zenodo.5063476). Both are synthetic
Sonora grids with shared physical heritage. Bobcat is an external model release,
not a different instrument, an independent population or measured sky data.

- Keep the existing SHA-256 checked 1,440-state Diamondback table. Support
  gravities in m/s² are 31.6, 316 and 3160. Use 100 for cloud-free calibration
  and 1000 for testing. Use 900–2400 K by 100 K and [M/H] of −0.5, 0.0 and +0.5.
  Compare the 144 cloud-free templates with 864 templates including all six
  settings (clear and fsed 1, 2, 3, 4, 8) at the same support gravities.
- Bobcat uses the three standard photometry tables in
  `evolution_and_photometery.tar.gz`, 950605 bytes, SHA-256
  `2198426d1ca0e410fda7b63c3b7f45f3890a8d9f2fcf0a3a1e36e14185283ca5`.
  Fix log g in cgs to 5.000, the same 48 temperatures and metallicities.
  Never use Bobcat to set thresholds or choose filters.
- Use 14 nominally shared bands in order MKO Y, J, H, K, L′, M′, four IRAC,
  four WISE. Drop K′ and Ks because the tables differ in filter systems.
  Include no 2MASS, Keck or SDSS magnitudes. Differences in passband realization
  or zero point can contribute to any transfer error.
- Create an additional controlled blend for each clear Diamondback test state
  with primary temperature ≥1200 K. Pair a 300 K cooler clear state at the same
  gravity and metallicity. Scale secondary flux to one third of primary in J.
  Sum **fluxes**. Recover the primary temperature. This fixed 25% J contamination
  stress test imposes no mass, age or occurrence-rate model. It has 39 pairs.

## Fixed comparison

Use a uniform prior over support rows, independent Gaussian errors of 0.05 mag,
a free common additive magnitude offset and central 90% discrete intervals.
For each arm and draw take the higher order statistic at the 90th percentile of
the 48 clear calibration minimum chi-squares. Accept if the score is at most
this threshold and width ≤300 K. Apply it unchanged to clear, cloudy, Bobcat
and blended test inputs. Run all diagnostic arms regardless of earlier failures.
Report validation failures explicitly. Never substitute a new score into the
original run.

Set 32 noise draws using NumPy PCG64 with SeedSequence([20261217, 1, draw])
for draw 0 through 31. Generate two independent arrays of shape (48, 14) per
draw in temperature-major, metallicity-minor order, calibration first. Reuse
the test noise for the same coordinate across both estimators, all five cloud
settings, Bobcat, the clear state and its blend. These are paired counterfactual
simulations. Noise repeats do not supply more atmospheric states.

Primary endpoints are **accepted and covered / all**, plus mean absolute
posterior-mean temperature error across all inputs. Report acceptance,
coverage among accepted, and accepted misses / all together. Use 70% acceptance
and 85% conditional coverage as reference floors and count draws meeting both,
including the intersection with clear validation. Report per-cloud results
and paired changes by physical coordinate, retaining regressions. Count a
cloud improvement only if joint yield increases and mean absolute error
decreases. Report transfer separately on Bobcat, without tuning after inspection.
No significance claims from treating replicated states or cloud settings as
independent. Common support and calibration also correlate coordinates.

## Information limit

For each of the 1,440 Diamondback templates, find its nearest alternative with
a temperature gap strictly greater than 300 K, across all gravities,
metallicities and cloud settings. Project away the grey offset in whitened
space. At 70% acceptance compute the best possible interval coverage for the
equal-prior two-state Gaussian problem with a width cap of 300 K. Report the
hardest pair, the number of directed states below 85%, and sensitivity to a
0.03 mag independent common offset per instrument family added to the
0.05 mag independent noise. Count each starting state once. Retain both
directions where nearest neighbours are mutual. These counts describe a grid,
not a population. A hard pair does not prove failure on average. Absence of
a hard pair does not guarantee multi-state success.

## Checks before interpretation

Require exact coordinate matches, no duplicated support or test labels within
a nuisance cell, input hashes, grey-offset invariance, an independent
likelihood calculation, synthetic tests of the analytic bound, and
an export containing every arm, group, draw, input coordinate and decision.
Separate the historical result, new diagnosis and possible next trial. Publish
negative results and reproducible commands. Do not infer continuous credible
intervals, temperatures of observed objects or a validated survey pipeline.
