# Sensitivity to the prior on flux scale

17 December 2026. Follow-up after seeing the fixed and broad uniform scale
results and the [atmosphere transfer](evidence-atmosphere-transfer.md).
No additional observations. Freeze before measuring any intermediate width
or integrated surface flux. These diagnostics are exploratory.

1. Integrate each of the 480 solar-composition Diamondback spectra over
   its supplied wavelengths in microns and compare to the nominal surface
   flux σT⁴. Report the range, median and number outside 0.90–1.10 per
   family. Stop interpreting any family with an outlier until understood.
   This is a check on units and normalization. It cannot validate the
   near-infrared spectral shape.
2. Repeat the fine [coeval experiment](coeval-sed-protocol.md) at fixed
   equal prior odds. Marginalize the common multiplier under a normal
   distribution centered at one, truncated to positive values. Use
   underlying standard deviations of 1, 3, 5, 10, 20, 30 and 50 percent.
   Retain the same observations, true multiplier of one, uncertainties
   and discrete normalized priors. These are assumptions in the fit.
   No extra calibration errors are injected. Check the integral by
   independent quadrature for both hypotheses and the first and last
   case per panel at every width, with 1e-6 log tolerance.
3. Keep all log evidence differences and posterior means. Report the
   fraction selecting a binary by mass ratio, false positives, primary
   temperature errors for single, selection and averaging, and the
   blend share where selection breaks even against single. Do not
   interpolate a threshold between tested widths or select a prior
   based on performance. A real observation needs its own uncertainty
   model for flux, parallax, extinction and radius.
