# Changes

## 0.2.1.0 · 17 December 2026 · For review

- Added `tierra-plus assess` for discrete spectral libraries with shared measurement errors.
- Published [mass and contrast checks](examples/results/cloud-validation/README.md) for 12 L-primary systems and the matched three-scene experiment.
- Added a NumPy-only replay and the input reconstruction scripts.

## 0.2.0.0 · 17 December 2026 · For review

- Added the offline paired comparison, CSV import, posterior sample adapter and matching command-line reports.
- Measured break-even blend shares and sensitivity to changes in the optical receiver.
- Added five C/O baselines, the failed all-wavelength run, 512 external test pairs and a noise-free sensitivity.

## 0.1.1.0 · 17 December 2026

The Python package version is 0.1.1. The last field tracks research revisions.

- Added conditional Poisson tests for paired and collinear measurements and a two-state selective coverage bound with full covariance support.
- Tested single and composite temperature inference on synthetic Diamondback and Bobcat photometry. Published all paired decisions and the failed companion correction.
- Compared stationary, reference-based and rotated measurements at fixed incident photon budgets. The rotation result is conditional on the instrument response and pair orientation.
- Added an offline explorer, complete simulation records, a second probability calculation and a five-study replay command.
- Corrected the status of the original Sonora cloud challenge. The frozen experiment failed both cloud metrics.

[Research report](RESEARCH.md) · [Original evaluation](examples/results/sonora-photometry-evaluation/README.md)
