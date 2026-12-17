# More stable, less accurate

**17 December 2026 · External simulations · Exploratory result**

A model trained to report similar carbon-to-oxygen ratios for the same
atmosphere under two opacity assumptions changed its answer **22.7% less**
than the pooled fit. Its perturbed mean absolute error increased in all
four held-out shards. **Two of four predeclared checks failed.** This is a
counterexample to choosing a model on stability alone.

[Try the C/O study](../comparison/compare.html) · [Design and amendments](../../docs/opacity-pairs-design.md) · [Predictions](decisions.csv) · [Scores](summary.json)

| Method | Clean MAE | Perturbed MAE | Mean paired change | Clean covered | Perturbed covered | Width |
|---|---:|---:|---:|---:|---:|---:|
| Training mean | 0.34863 | 0.34863 | 0 | 460 | 460 | 1.25138 |
| Clean only | 0.27537 | 0.28106 | 0.03524 | 459 | 454 | 1.12303 |
| Pooled | 0.27810 | 0.28198 | 0.03042 | 458 | 455 | 1.12563 |
| Matched | 0.28274 | 0.28372 | 0.02351 | 459 | 458 | 1.13158 |
| Deliberately wrong pairing | 0.31011 | 0.31103 | 0.01485 | 466 | 463 | 1.16504 |

Each panel has 512 cases. All were accepted. MAE is mean absolute error
in C/O. The same nominal 90% interval rule uses the 232nd ordered absolute
residual from 256 clean calibration cases. Clean calibration gives no
shifted coverage guarantee. Matched fitting beat the wrong pairing but
raised clean error by 1.67%, outside the 1% budget. The four perturbed
MAE differences versus pooling were +0.00231, +0.00033, +0.00295 and
+0.00137. No mix of the two test panels reversed the MAE ordering.

## What changed

- **First run stopped.** There were 56,912 nonfinite flux samples among
  33,280,000. The first training file violated the strict requirement.
  The released spectra have their own processing conventions. This result
  concerns the inputs to our analysis.
- **Second protocol.** Training data alone selected 408 of 500 contiguous
  blocks. We replaced 326 remaining invalid test samples with corresponding
  training medians. All 512 state pairs match on 16 parameters. The
  standardized residuals differ, including extreme ratios. The input
  change combines opacity and noise. It cannot isolate opacity's effect.
- **Noise-free sensitivity.** The [second set of predictions](noise_free_decisions.csv)
  uses the supplied noise-free arrays and the same blocks with 318
  replacements. The matched model reduced movement by 22.5% but increased
  perturbed MAE from 0.28158 to 0.28367, again in all four groups.
  [Full diagnostics](noise_free_summary.json) include scaled residual
  differences. Neither analysis establishes performance on observed data.

## Replay

The paired and pooled ridge models share the same 1,024 training pairs.
The matched loss adds a squared difference between predictions with the
same input parameters. The wrong-pair control shifts one panel by a row.
The source study used other estimators. This experiment makes no assessment
of those estimators.

```sh
uv run pytest -q tests/test_opacity_pairs.py
uv run tierra-plus compare examples/opacity_pairs/decisions.csv \
  --baseline pooled --candidate matched --second perturbed --fraction 0.5 --unit C/O
```

The raw replay fetches about 340 MiB from a fixed dataset revision.
Use the recorded environment for byte comparisons. No pretrained weights
or third-party analysis code are needed.

```sh
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
run_study() {
  uv run --no-project --python 3.12.0 --with h5py==3.16.0 --with numpy==2.5.5 python "$@"
}
run_study -m examples.opacity_pairs.fetch .cache-opacity
run_study -m examples.opacity_pairs.experiment .cache-opacity
run_study -m examples.opacity_pairs.experiment .cache-opacity --noise-free
```

Use `--strict` to reproduce the initial rejection. The training and test
arrays are pinned by [26 SHA-256 hashes](shards.json). BLAS implementations
may differ in the last decimals. Investigate any mismatched reproduction.

## Data credit

Derived from Kellen Heraty, [Amortized Opacity Marginalization](https://huggingface.co/datasets/Kaileh57/opacity-marginalization/tree/9e8eb0d43f53c8c9fa8899a49855d03928f274d7),
[paper](https://arxiv.org/abs/2609.01665), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Tierra+ selected the subset, masked incomplete channels, fit the five models
and computed intervals. The derived prediction tables carry the same data
license. The repository software license applies to the code.
