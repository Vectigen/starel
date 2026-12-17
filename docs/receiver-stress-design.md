# Can the reference be removed?

**17 December 2026 · Design fixed after the matched-reference failure**

The four-offset experiment produced 1,084 false alarms in 1,152 synthetic
single stars when the reference had a different response. The spectral
predictions and that failure are exposed. This follow-up predefines a second
sampling geometry and a deliberate violation of their shared Gaussian
assumption. There is no new astronomical observation.

## Second measurement

Place four equally spaced offsets along x at −2.25, −0.75, 0.75 and 2.25.
Give the target the full nominal budget of 20,000 on-axis counts in four
equal exposures. Assume measured multiplicative gains as in the [first
design](probe-design.md). With a single emitter, fixed pointing and any
fixed elliptical Gaussian response, log mean counts after removing log
gain are a quadratic in position index. Condition on the counts’ zeroth,
first and second moments over indices 0 to 3. Enumerate every nonnegative
integer table along the direction (−1,3,−3,1). Include gains in the
conditional law. Use twice the smaller inclusive tail capped at one. Select
the same mixture estimator when p ≤0.01. This is a two-sided asymmetry test.
A centred equal-light pair has zero odd contrast.

## Stress cases and comparisons

Use all 1,152 earlier physical-state and noise combinations per scene.
The cross design uses 10,000 target and 10,000 reference photons in the
same nominal units. Pointing standard deviation stays at 0.15 per axis.
Both designs receive the same random pointing within each case. Widths are
(1.04, 0.96) in the target and reference unless explicitly varied.
Keep the previous gain vector, 25% secondary J flux and separation 1.

| Index | Condition | Intended check |
|---:|---|---|
| 0 | Matched Gaussian | Statistical cost of removing the reference |
| 1 | Gaussian, circular reference | Immunity to a change in reference shape |
| 2 | Matched, finite circular pupil in normalized coordinates | Departures from quadratic log response |
| 3 | Finite pupil, circular reference | Combined failure |
| 4 | Matched Gaussian, 45° pair | Directional loss |
| 5 | Matched Gaussian, nominal budget ×10 for both designs | Is the shortfall photon-limited? |

For finite pupils use radial amplitude weighting exp(−u²) on 0 ≤ u ≤ 1.
Evaluate the normalized squared circular Fourier integral with argument
u times the elliptical radius divided by the square root of the weighted
mean of u² under measure u exp(−u²) du. This scaling matches the Gaussian
quadratic coefficient at the origin. Keep the anisotropic coordinate
stretch as a controlled distortion. No atmospheric phase evolution, measured
adaptive-optics telemetry or actual instrument passbands enter.

Use NumPy PCG64 with SeedSequence([20261217,4,index]). Draw pointing
(2,1152,2), cross reference counts, cross single and blend counts, then
line single and blend counts. Preserve all counts including zeros.
Report both methods on every condition, including paired temperature
stability, point errors, coverage, yield, width, trigger rates and counts.
A substitute must keep false positives ≤2% and sensitivity ≥80% in
each of cases 0 through 3 at the original budget. High-count and angular
cases are diagnostic only. Never promote a solution using the best case.
