# Retrospective check on the integrated light of Gl 417BC

17 December 2026. The resolved status, age estimate, measured system
mass and photometry are already known. This is an exposed positive
control. Freeze before fitting or computing model photometry for it.

Use 2MASS J11122567+3548131 from the IRSA point source catalog.
Use only the combined J, H and Ks magnitudes and their catalog errors.
Take 21.93 ± 0.21 pc from [Dupuy, Liu & Ireland (2014), table 3](https://doi.org/10.1088/0004-637X/790/2/133)
to reproduce that historical distance scale. Exclude the orbit, total
mass, component contrasts, MKO magnitudes and age estimate from inference.
Keep the same finite [single and coeval binary supports](coeval-sed-protocol.md)
at both resolutions, fixed solar metallicity, no extinction, equal model
odds and no adjustable component scaling. The single prior excludes
higher masses. This cannot exclude other explanations or measure prevalence.

For every species evolution node, use the solar Bobcat magnitude table
at 10 pc, columns 13–15 (zero based) in the 2MASS system. Remove the
tabulated radius squared in linear flux, interpolate in surface gravity
and nominal grid temperature (round to the nearest 25 K, at most 1 K
difference), then restore the radius squared from the track. Sum fluxes
before taking magnitudes. Check by independently integrating the species
solar spectra with the SVO photon-counting profiles and CALSPEC Vega
assigned zero magnitude. Keep the two calculations separate.

Model independent Gaussian magnitude errors with a common distance
modulus error of 5 σd / (d ln 10). Marginalize that linearized offset.
Repeat adding 0.10 mag in quadrature independently per band as a
sensitivity test. Report the binary-minus-single log evidence, minimum
chi-square and model magnitudes, and the observed J−Ks compared with
the reddest available colour under each hypothesis. Use the same gross
residual diagnostic principle as in the transfer experiment. Above
11.345 (99th percentile of three squared standard normal deviates)
flag that hypothesis as inadequate. If neither passes, report
inconclusive regardless of the evidence ratio. This threshold is
descriptive. Retain all outcomes. Do not change the model, error floor
or priors in response to this object.
