# Four offsets and a separate reference

[Design](../../../docs/probe-design.md) · [Results](summary.json) · [Every count and decision probability](photons.csv) · [Study overview](../../../RESEARCH.md)

All seven primary simulation conditions pass with a matched reference.
The failure with a changed response motivates a different measurement.

| Condition | Singles flagged | Blends flagged | Blend MAE (K) | Paired shift (K) |
|---|---:|---:|---:|---:|
| Aligned | 10 | 1,048 | 48.1 | 53.6 |
| Stationary control | 17 | 10 | 64.1 | 78.7 |
| Smaller offset | 18 | 467 | 56.8 | 66.6 |
| Half separation | 5 | 89 | 62.2 | 75.5 |
| Diagonal | 7 | 10 | 64.0 | 78.1 |
| Mismatched reference | 1,084 | 1,152 | 46.7 | 64.8 |

Each column of counts has 1,152 synthetic trials. A flag selects a mixture
fit. The target-only test ignored gain and shape and flagged all 1,152 singles
in the aligned case. The reference condition removes a common odds ratio.
The two orientations here refer to the axis of the pair in the detector.
The [later rotation experiment](../rotation/README.md) uses the same target
twice instead of a different star.
