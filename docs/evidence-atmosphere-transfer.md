# Can an unmodelled atmosphere mimic a companion?

17 December 2026. Follow-up frozen after seeing zero errors on the equal-odds
classification of the matched absolute-flux simulation, before fitting or
computing any Diamondback SEDs for this experiment.

Keep the [fine coeval Bobcat fits](coeval-sed-protocol.md), fixed absolute
calibration, solar composition, evolution tracks, radii, ideal filters,
mass-ratio settings, seeds and noise levels. Change only the generating
atmospheric spectra, first to clear Diamondback, then to each cloud setting
1, 2, 3, 4 and 8 in that release. Never fit the alternative grid. The
inconsistent atmosphere and interior pairing is a deliberate stress test.
Repeat Bobcat as an internal control. Never extrapolate a spectrum below
900 K. Exclude both members of a matched scene pair when its secondary is
too cool. The earlier injection table identifies s12, s24 and s27 in
advance. Keep the remaining 33 states and all 32 original draws per panel.
Singles still represent only 12 distinct primaries. No new random draws.

For each setting report the fraction selecting the binary at equal odds,
the count with binary to single Bayes factor above 100 and the count also
having a binary minimum chi-square at most 20.09. Apply the same check to
real simulated pairs. This fixed gross-residual diagnostic uses the
approximate 99th percentile for eight independent standard Gaussian errors.
It is not a calibrated p-value after fitting. Keep every failed case.
Report mean primary temperature error for a single fit, hard selection
and equal-odds averaging without conditioning on the diagnostic. Report
counts by physical primary for false positives. Verify native band
integration on at least two states for every new atmosphere. Do not reuse
these data to tune priors, choose filters or promote a detection threshold.
