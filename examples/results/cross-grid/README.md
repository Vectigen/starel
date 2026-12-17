# Missing clouds and hidden light

[Design](../../../docs/cross-grid-protocol.md) · [Summary](summary.json) · [All 24,000 decisions](decisions.csv) · [Paired changes](changes.csv) · [Nearest alternatives](alternatives.csv)

Adding clouds improved the **cloudy synthetic test**, with both higher
accepted-and-covered fraction and lower mean absolute error in temperature.
All 48 coordinates improved on the first metric after averaging over clouds
and noise. On Bobcat singles, 4 improved, 14 regressed and 30 tied. This is
a comparison across model releases within the Sonora family.

| Test | Support | Accepted / total | Covered / accepted | Joint yield | MAE (K) |
|---|---|---:|---:|---:|---:|
| Clear | Clear | 1,341 / 1,536 | 1,214 / 1,341 | 79.0% | 22.1 |
| Clear | All clouds | 1,315 / 1,536 | 1,184 / 1,315 | 77.1% | 23.3 |
| Cloudy | Clear | 2,188 / 7,680 | 1,445 / 2,188 | 18.8% | 117.8 |
| Cloudy | All clouds | 6,789 / 7,680 | 6,524 / 6,789 | 84.9% | 22.6 |
| Bobcat | Clear | 1,266 / 1,536 | 1,143 / 1,266 | 74.4% | 22.7 |
| Bobcat | All clouds | 1,246 / 1,536 | 1,129 / 1,246 | 73.5% | 23.6 |
| Blends | Clear | 1,215 / 1,248 | 610 / 1,215 | 48.9% | 71.1 |
| Blends | All clouds | 1,206 / 1,248 | 666 / 1,206 | 53.4% | 66.9 |

The expanded grid passed both floors on cloudy data in 32/32 draws, but on
both clear and cloudy panels in 27/32. On blends this fell to **0/32**.
MAE includes rejected observations. The 32 draws repeat the same states.
The separate [frozen 16-band failure](../sonora-photometry-evaluation/README.md)
is unaffected by this 14-band diagnosis.

## Can the bands even separate the temperatures?

A grey shift is free. We whiten by the assumed covariance, project out the
constant and find each state's closest alternative more than 300 K away.
The smallest separation was 7.335 in whitened units, or 6.772 with extra
shared calibration errors. Both compared the 2000 K clear state at gravity
100 m/s² with the 2400 K fsed 1 state at 3160 m/s², metallicity −0.5.

For two equiprobable Gaussian hypotheses, the coordinate along the line of
centres has means ±d/2 and unit variance. At fixed acceptance, selecting the
largest absolute values maximizes conditional accuracy. Choose t so
Φ(d/2 − t) + Φ(−d/2 − t) equals acceptance. Divide the first term by
acceptance to obtain the best possible conditional coverage for intervals
too narrow to contain both labels. The [code](../../../src/tierra_plus/diagnostics/selective.py)
tests that formula against independent sampling.

**Zero of 1,440 starting states** fell below 85% maximum coverage at 70%
acceptance for either covariance. This specific impossibility test did not
explain the failure. It assumes the true observation is one of two templates.
It cannot license inference on arbitrary mixtures or missing physics.

## Attribution

Derived synthetic photometry from [Morley et al., Diamondback](https://doi.org/10.5281/zenodo.12735103)
and [Marley et al., Bobcat](https://doi.org/10.5281/zenodo.5063476), both
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The analysis
selects filters and coordinates, adds synthetic noise and blends, then
reports model predictions. No endorsement is implied.
