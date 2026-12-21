# Changes

## 0.2.2.0 · 22 December 2026 · For review

- Added `starel second-look` for held-out sky and detector positions, event timing bounds and matched changes in interval coverage and acceptance.
- Added offline HTML reports, JSON replay, packaged CSV examples and an optional worksheet for independent review. The documentation build creates a downloadable teaching kit.
- Recounted three methods on the existing 1,152 simulated pairs per method. The widened intervals lost 128 successes and gained 127. The existing `compare` output remains unchanged.

## 0.2.1.0 · 22 December 2026

- Renamed Tierra+ to STAREL. Install the new checkout with `python -m pip install .`, replace `import tierra_plus` with `import starel` and use `starel` in place of `tierra-plus` on the command line.
- Existing paired report schema identifiers and archived experiment records remain unchanged. The separate upstream `tierra` backend keeps its original name.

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
