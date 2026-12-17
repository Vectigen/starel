# Compare two methods on your own predictions

Open [compare.html](compare.html) locally in a browser. On GitHub, download
the raw file first. It runs offline and contains both studies. Choose
**Open predictions** for your own data. Nothing leaves the browser.

1. Start with [eight example rows](template.csv). Replace A and B with two
   methods. Each row gives a point estimate, an interval and a decision to
   accept or reject one case.
2. Use two experimental conditions, such as an unmodified spectrum and the
   same object with a second light source. Keep the same state and draw IDs
   in both conditions and every method. Use a new state for each physical
   configuration. Every state needs the same number of draws, even if one.
3. Move the slider to a plausible mix. Compare average error, width, accepted
   misses and yield. Look at paired change to see how much the intervention
   moved the prediction. Use **Export JSON** to save the result.

The template gives a tie at one third of noisy cases. At 25%, A has mean
absolute error 0.50 and B has 0.75. Load the file and check that result
before adapting it.

## Reproduce in a script

From the repository root with Python 3.11 and uv, run

```sh
uv sync --locked
uv run tierra-plus compare examples/comparison/template.csv \
  --baseline A --candidate B --second noisy --fraction 0.25 > comparison.json
```

For a retrieval pipeline with equally weighted posterior draws, write the
rows directly. Each list below represents one posterior. One CSV draw ID
refers to one simulated observation, regardless of posterior sample count.

```python
from pathlib import Path
from tierra_plus.paired import from_samples

rows = [
    (arm, panel, f"state-{y}", "r0", y, [y - 1, y, y + 1], True)
    for arm in ("method-a", "method-b")
    for panel in ("original", "modified")
    for y in (1.0, 2.0)
]
Path("paired.csv").write_bytes(from_samples(rows, level=0.90))
```

Replace the toy sample list with draws of the same scalar quantity. The
adapter uses the median and central quantiles. Weighted posteriors require
an appropriate resampling or weighted quantile step first. Supply a Boolean
acceptance flag from your frozen rule. If you have only aggregate scores,
recover the per-observation predictions before using this tool.

| Column | Meaning |
|---|---|
| arm, panel | Method and condition, using exactly two conditions |
| state, draw | Physical state ID and matched observation ID |
| truth | Known scalar, constant within each state |
| estimate, lower, upper | Finite point estimate and ordered endpoints in the same units |
| accepted | 1 for accepted, 0 for rejected. Include rejected estimates |

The UTF-8 CSV limit is 16 MiB. Use the exact header, include a minimum of two
states and two methods, and check that nominal interval levels and units
agree. No identifiers can establish the actual pairing on their own.

## Compare selection with averaging

The [evidence analysis](../results/evolution-evidence/README.md) separates
choosing one model from averaging their posterior distributions. To load
the six decisions on identical observations, decompress the
[paired predictions](../results/evolution-evidence/colour/paired.csv.gz)
and choose **Open predictions**. Compare `single` with `select50` or
`average50`. The suffix gives the assumed binary prior in percent.
The slider changes the sample being evaluated and leaves this prior fixed.

## What the two studies show

- **Temperature.** In 36 synthetic states × 32 noise draws, the mixture
  improves mean error over a single atmosphere above **47.94%** blends.
  The crossing is **14.25%** for joint yield. Widening has higher yield
  than the mixture throughout, at the cost of wider intervals. The state
  deletion ranges are 43.11–50.12% and 11.65–16.62%. These ranges measure
  sensitivity to the grid. No prevalence has been measured.
- **C/O.** [Training for stability](../opacity_pairs/README.md) made paired
  estimates move 22.7% less while raising error in each perturbed test group.
  The constant control moves least and has the largest error.

The nine additional temperature choices reuse the atmosphere predictions
under [simulated optical conditions](../results/rotation/README.md). When
the guarded tail probability is at most 0.01 we use the mixture. Otherwise
we use the single fit. The 27,648 output rows reuse 2,304 labelled cases.
The matched photometry is shared. Independent optical simulations can have
different noise.

| Assumed blend share | No rotation MAE | Stable rotation MAE | Width-change MAE | Rotated visits with width change at break-even |
|---:|---:|---:|---:|---:|
| 5% | 33.27 K | 32.24 K | 47.23 K | 6.90% |
| 10% | 34.89 K | 33.00 K | 47.20 K | 13.33% |
| 25% | 39.75 K | 35.28 K | 47.12 K | 37.74% |
| 50% | 47.84 K | 39.09 K | 46.98 K | No crossing |

At 10%, omitting each complete state gives 12.32–16.00% for the drift
crossing. This reweights two specified receiver scenarios while leaving
the no-rotation baseline fixed. A different drift, selection rule, state
distribution or response of the baseline would require a new comparison.

[Design](../../docs/paired-comparison-design.md) · [Twelve comparisons](reference.json) · [Stress calculation](stress.json)

Rebuild with `uv run python -m examples.comparison.build`. Run
`node examples/comparison/check.cjs` to compare both browser examples with
13 saved Python reports. The browser uses Web Crypto to include the CSV
hash where available. The CLI always hashes the original bytes.

The temperature example derives from [Morley et al., Diamondback](https://doi.org/10.5281/zenodo.12735103)
and [Marley et al., Bobcat](https://doi.org/10.5281/zenodo.5063476). The C/O
example uses [Heraty's synthetic spectra](https://huggingface.co/datasets/Kaileh57/opacity-marginalization).
All three datasets are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Tierra+ added the predictions, model routing and diagnostics. Retain these
credits when sharing the examples.
