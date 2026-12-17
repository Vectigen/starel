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
