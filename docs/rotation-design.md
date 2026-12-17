# Paired field rotation at fixed incident flux

**Final simulated receiver comparison · 17 December 2026**

The [stress experiment](receiver-stress-design.md) failed. This follow-up
keeps the same count test but replaces the second star with the same target
rotated on the sky by 90 degrees. Its prior art includes [angular differential
imaging](https://arxiv.org/abs/astro-ph/0512335) and [calibration of lantern
outputs](https://arxiv.org/abs/2608.22548). We test an exact conditional rule
for choosing a temperature estimator, without claiming a new optical device.
This design is fixed before generating its counts. Previous temperatures,
noise and simulations are exposed. All decisions after this run will be
reported without adjusting thresholds.

## Design

Use the same 36 Bobcat states and 32 draws of the transfer. Each scene gets
two four-position observations, radius two, 10,000 normalized incident counts
per observation, fixed gains and (1.04,0.96) response widths. Centre on
the J photocentre in both orientations. For separation one, place 75% at
−0.25 and 25% at +0.75 along the scene axis. This removes the need to acquire
a hidden geometric midpoint. Rotate the sky, keeping detector axes fixed.
Time to rotate, weather, motion within a sequence, absolute flux and
calibration overhead are outside the comparison. Do not assume these
photons are available for free.

Use the two-table conditional tail from the [first design](probe-design.md).
Under an unchanged single-source spatial response the positions can have
arbitrary coupling. A common change of brightness cancels. The comparison
depends on stability of just one number, the ratio of the tables' underlying
odds. In addition to the nominal test, allow an upper bound **0.12** on its
natural logarithm by tilting each conditional weight by exp(0.12 k), where k
is the first upper-left count. This is a design tolerance, not an achieved
device calibration. The likelihood ratio is monotone in k, so the tilted
upper tail is conservative whenever the stated bound holds. Use ≤0.01 in
both cases. The tilted rule is primary.

## Fixed cases

Use PCG64 with SeedSequence([20261217,5,case_index]). Always draw first pointing
(1152,2) with independent standard deviation 0.15, a second array of standard
normal increments, and a vector of 1,152 uniform angles on [0,π). For each
scene in order single then blend, draw exposure one then two. Add the listed
pointing increment to the first pointing. Use the same finite pupil integral
as the stress study. The first angle is zero unless specified. Rotate by
90° except in the stationary control.

| Index | Coupling | Increment σ | Perturbation |
|---:|---|---:|---|
| 0 | Finite pupil | 0 | No rotation |
| 1 | Gaussian | 0.15 | Stable widths |
| 2 | Finite pupil | 0 | Stable detector |
| 3 | Finite pupil | 0.02 | Small recentering error |
| 4 | Finite pupil | 0.15 | Larger recentering error |
| 5 | Finite pupil | 0 | First exposure x gains multiplied by exp(0.06), at tolerance |
| 6 | Finite pupil | 0 | Second response changes to circular unit widths |
| 7 | Finite pupil | 0 | Unknown uniform axis, one-sided test unchanged |
| 8 | Finite pupil | 0 | Separation 0.5 |

Cases 1, 2, 3 and 5 must **each** have ≤2% false triggers, ≥80% blend
sensitivity, lower blend mean absolute error and lower mean absolute paired
temperature shift than the stationary tilted rule. Require ≤5 K extra mean
absolute error on singles versus always using a single and both the 70%
acceptance and 85% conditional coverage floors on each scene. Report every
condition, plus yield versus Widen and paired regressions. No generic
claim for arbitrary position angles, arbitrary drift or measured stars.
This concludes this sequence of simulations, whether positive or negative.
