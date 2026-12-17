# Does training on matched opacity changes improve C/O inference?

17 December 2026 · Freeze before downloading training spectra, reading flux
values, fitting models or evaluating any predictions. Earlier work identified
the [public data](https://huggingface.co/datasets/Kaileh57/opacity-marginalization)
and inspected the names, shapes and paired parameter equality of shard 7773.
Its first 16 parameter columns, including carbon-to-oxygen ratio, matched in
128/128 rows. We know the published paper's direction. The [file compatibility
check](external-comparison-design.md) supplied no reusable pair of prediction
tables. This separate experiment fits small baselines on external simulations.
It does not reproduce the author's trained models.

## Inputs and admission

Use dataset revision 9e8eb0d43f53c8c9fa8899a49855d03928f274d7.
Take shards 0000–0007 in spectra/v6_cloud and spectra/v7_opmarg for
training. Use clean v6_cloud 0008–0009 exclusively for calibration.
Use 7773–7776 of heldout/clean and heldout/perturbed for test. Check grid
identity, unique physical states, finite positive normalization and no
cross-split overlaps. Require exact equality of all 16 clean parameter
columns within each pair and one row per physical state per panel. Preserve
all failures. No substitution if a cohort fails. Check whether standardized
noise residuals match before attributing shifts to opacity alone. If they
differ, describe the joint change and retain the paired states.

## Frozen comparison

Normalize each noisy flux by its RMS and average consecutive groups of 20
of the 10,000 samples. Center and scale each feature on pooled training
inputs, ignoring zero-variance columns. Use no metadata or error bars as
input. Fit carbon_to_oxygen with an intercept and ridge penalty 0.1 times
squared slope norm added to mean squared error. Use the same feature
transform across all arms. No clipping or tuning.

1. Constant mean of training truths.
2. Clean spectra alone.
3. Both panels pooled, equal weights.
4. Same pooled loss plus the mean squared difference of the two predictions
   on each matched training pair, coefficient one.
5. Same penalty with the second training panel cyclically shifted by one row,
   leaving training labels and pooled loss intact.

Calibrate each symmetric interval by the ceil(0.90 × (n+1)) order statistic
of absolute residuals on the 256 clean calibration cases. All predictions are
accepted. Report coverage on each panel. Do not transfer a clean calibration
guarantee across a shift. Export every prediction and its common state key.

Primary contrast is matched versus pooled. Require strictly lower perturbed
mean absolute error (MAE), lower mean absolute paired prediction change,
clean MAE no more than 1% higher, and improvement over shifted pairing
on perturbed MAE. Report clean, pooled, shifted and constant controls,
interval widths, coverage, four shard-wise error differences, population
crossings and state deletion sensitivity. No generalization claim from four
shards. Treat the split-level result as exploratory regardless of direction.
A constant prediction is invariant by construction. Stability alone cannot
establish recovery of a physical parameter.

## Second protocol after the input rejection

The original all-wavelength run stopped at v6_cloud shard 0000 before a fit.
Of 33,280,000 noisy samples, 56,912 are nonfinite. Counts by training
clean, training perturbed, calibration, test clean and test perturbed are
17,291 / 16,192 / 3,663 / 9,441 / 10,325. Affected rows are 70/1024,
70/1024, 20/256, 45/512 and 45/512. No row is entirely missing.
The 16 primary parameters match on 1,024 training and 512 test pairs.
408 of 500 consecutive blocks are complete across both training panels.
These data quality facts are known. No prediction has yet been made.
This says nothing about how the source study handled those values.

Freeze a second analysis using precisely those 408 blocks, selected solely
on the noisy training matrices. Never drop a test row or block based on
test performance. Average each selected block before scaling only after
normalizing the row by its RMS over the retained samples. For a missing
value within the retained range in calibration or test, replace only that
channel by the median across both training panels for that channel, and
record all such replacements. No other normalization changes. Measure
standardized noise differences where both spectra, both noise-free inputs
and both strictly positive uncertainties are finite in retained channels.
Keep the change in model inputs separate from the paired-state match.
Preserve all five methods, shards, calibration, output metrics and the
primary decision. A pass for this filtered study cannot overwrite the
strict failure. If the state or grid integrity check fails, stop this run.

## Noise-free diagnostic after the paired loss

The matched model reduced the mean prediction change but lost to pooled
training on both panels. All four perturbed shard errors increased. The
largest difference in (spectra − spectra_clean) / error_bars exceeds
10¹⁸ in retained test channels. These ratios are diagnostics of the
supplied arrays, not calibrated draws from a noise model. Do not infer
incorrect simulation or attribute the change to opacity alone.

Before reading distribution quantiles or fitting any other model, freeze
a sensitivity run using the supplied spectra_clean arrays throughout.
Use the exact same 408 training-selected blocks, state pairs, estimation
procedure, order statistic, evaluation and acceptance criteria. For any
nonfinite retained noise-free samples, use the per-channel training median
of finite noise-free samples and report counts. Fail if a training channel
has no finite samples. Report the median, 99th percentile and maximum
of the absolute difference of the two finite scaled residuals, with the
fraction above 10. Also report whether the matched model beats pooled on
each shard in this sensitivity. Keep the primary analysis unchanged.
The simulated noise-free arrays are a diagnostic unavailable to observers.
