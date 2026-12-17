# Does fitting a hidden companion fix the error?

[Design](../../../docs/blend-transfer-protocol.md) · [Summary](summary.json) · [Every prediction](decisions.csv) · [Coordinate changes](changes.csv) · [Source attribution](../cross-grid/README.md)

**The proposed correction failed three of seven conditions.** The same
mixture prior that reduced error on composites increased it on singles.
An elementary 100 K upward expansion of the single-model interval covered
more primaries overall, despite leaving its point estimates unchanged.

| Scene and rule | Accepted | Covered | Joint yield | Mean width (K) | MAE (K) | CRPS (K) |
|---|---:|---:|---:|---:|---:|---:|
| Single, one atmosphere | 982 | 881 | 76.5% | 45.1 | 31.5 | 25.6 |
| Single, mixture | 913 | 826 | 71.7% | 93.9 | 47.5 | 34.0 |
| Single, widen | 981 | 914 | 79.3% | 129.2 | 31.5 | 25.6 |
| Blend, one atmosphere | 925 | 477 | 41.4% | 43.1 | 64.0 | 57.3 |
| Blend, mixture | 885 | 808 | 70.1% | 105.6 | 46.7 | 35.9 |
| Blend, widen | 925 | 913 | 79.3% | 134.4 | 64.0 | 57.3 |

Each row has 1,152 trials from 36 matched Bobcat states × 32 noise draws.
Covered counts only accepted intervals containing the discrete truth.
Joint yield divides that count by all 1,152. Width and error include all
estimates. The continuous ranked probability score (CRPS) integrates squared
CDF error in kelvin. Lower is better. Widen changes only the reported interval.

The proposed model beats the original on MAE at 27 of 36 blended coordinates
and 10 of 36 single coordinates. It fails the single-star budgets for both
MAE and yield. It also fails to beat widening on blended yield. Every trial
is retained. [The next test](../optical-probe/README.md) adds new information
to decide when to use the mixture.
