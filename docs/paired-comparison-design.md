# Paired comparison design

17 December 2026 · Fixed before computing the crossings. The six marginal
results in [the original experiment](../examples/results/blend-transfer/README.md)
are already public. This is a decision analysis of those simulations. It
does not estimate the fraction of real sources that are blends.

Use the complete decisions table at ee2d308. Keep all three methods, both
panels, every shared physical state (temperature, metallicity) and noise
draw. Require the same truth and key set across panels and arms, equal
numbers of draws per state and unique predictions. Fail closed for missing,
nonfinite, reversed or unpaired data. Include rejected predictions.

For each panel take all-trial mean absolute error, mean interval width,
acceptance, accepted and covered fraction, and accepted and missed fraction.
A covered interval includes its endpoints. For a specified second-panel
fraction p weight the two means by (1−p, p). Divide mixed joint yield by
mixed acceptance for conditional coverage. Leave it undefined at zero
acceptance. No weighting by the observed number of accepted cases in a
panel before mixing.

Compare mixture against single and against widening. Find the exact zero of
each linear difference on [0,1], preserving ties, endpoints and dominance.
Report the primary error and yield crossings. Remove each entire physical
state across panels and arms and repeat. Report the range of existing roots
and the number of runs with no unique crossing. This is a sensitivity
calculation, with no independence or confidence guarantee. Do not tune a
method, infer a population decision or claim a new observation.

Cross-check the browser arithmetic against a separate Python reduction.
Exercise malformed uploads, valid custom data, zero acceptance, ties,
units, reversed panel and method choices, and export. A valid analysis
uses the same target, units, nominal interval level and rejection policy
definition across panels for each method. A reviewer supplies that context.
