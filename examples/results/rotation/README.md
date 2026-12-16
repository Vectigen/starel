# Same target, two orientations

[Experiment design](../../../docs/rotation-design.md) · [Summary and complete criteria](summary.json) · [20,736 count records](photons.csv) · [Offline explorer](explorer.html) · [Research report](../../../RESEARCH.md)

![Detection and error rates across five of the nine simulated conditions](overview.svg)

All four preselected conditions passed the simulation criteria. An asterisk
marks these rows. For each scene there are 36 underlying model states and
32 noise draws per state. The same temperature predictions are reused
across cases. The test allows a 0.12 log odds difference under the null.

| Condition | False flags / 1,152 | Blend flags / 1,152 | Single MAE (K) | Blend MAE (K) | Paired shift (K) | Blend acceptance | Coverage if accepted |
|---|---:|---:|---:|---:|---:|---:|---:|
| No rotation | 3 | 2 | 31.66 | 64.03 | 78.22 | 80.4% | 51.5% |
| Gaussian * | 1 | 1,152 | 31.60 | 46.69 | 51.27 | 76.8% | 91.3% |
| Stable finite pupil * | 3 | 1,152 | 31.48 | 46.69 | 51.28 | 76.8% | 91.3% |
| Small pointing change * | 1 | 1,152 | 31.51 | 46.69 | 51.26 | 76.8% | 91.3% |
| Larger pointing change | 7 | 1,151 | 31.55 | 46.69 | 51.34 | 76.8% | 91.3% |
| Gain at assumed limit * | 8 | 1,152 | 31.77 | 46.69 | 51.45 | 76.8% | 91.3% |
| Width changes | 1,112 | 1,152 | 47.26 | 46.69 | 65.43 | 79.2% | 91.3% |
| Unknown axis | 1 | 459 | 31.55 | 55.70 | 66.30 | 78.8% | 68.7% |
| Half separation | 0 | 744 | 31.54 | 52.28 | 60.89 | 76.8% | 76.6% |

The mean absolute error (MAE) covers all temperature estimates. The paired
shift is the average absolute change between the single and blended estimates
for identical underlying primary and photometric noise. Smaller is preferable
only in conjunction with accurate temperatures. A constant predictor would
score zero shift and could be useless.

## How to read the counts

Each row in [photons.csv](photons.csv) stores two sets of counts in order
+x, +y, −y, −x. Join panel, draw, temperature and metallicity to the
[temperature ledger](../blend-transfer/decisions.csv). Choose `mixture` for
a guarded p-value ≤0.01 and `single` otherwise. The expected log ratio uses
the known simulation means for diagnosis only. It is unavailable to the test.
Each row contains both nominal and guarded probabilities. The separate
[recurrence](../../cloud_audit/recount.py) verifies all 41,472 choices and
recomputes coverage and error from the temperature ledger.

In the stable finite-pupil case 808 of 885 accepted blended intervals covered
the truth. The stationary control covered 477 of 926. The simple widening
control covered 913 of 925, with larger intervals and unchanged point error.
Across the 36 blended states, 27 improved in MAE versus always fitting one
atmosphere and nine got worse. The largest state-averaged regression was
72.82 K. Each of 32 draw-wise means favoured rotation over the stationary
control, by 2.22–29.20 K. This range describes Monte Carlo variation on a
fixed grid. It is not a population confidence interval.

At the designed gain limit the guarded test reduces false flags from 31 to 8.
At half separation it reduces true flags from 964 to 744. The larger pointing
case violates the stipulated single-star bound 134 times. The response-change
case violates it 1,152 times. An acceptable average can conceal an invalid
calibration assumption.

## Reproduce

From the repository root, run `uv run --locked python -m examples.cloud_audit.replay`
to verify the tables and recompute the final decisions offline once dependencies
are installed. Add `--full` to rebuild all five new studies from the original
archive files. Use `uv run --locked python -m examples.cloud_audit.figure` to
regenerate the static comparison. Download [explorer.html](explorer.html) and
open it locally for the nine-condition comparison. Its numbers are embedded
and checked against the shipped results.
