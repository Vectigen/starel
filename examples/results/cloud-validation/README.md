# Finding the pair and getting its mass right

A three-band fit can identify a known pair and still miss its dynamical
mass by a wide margin. On 12 L-primary systems, the binary library with
independent cloud settings improved the summed held-out log density over
the single library in **12 of 12** cases. Nine passed the absolute fit
screen as binaries. Only **four** published total masses fell inside the
binary model's central 90% intervals.

![In twelve systems, many model intervals fall below the dynamical mass.](mass.png)

The figure uses the fine grid, unscaled spectra and reported errors. Each
horizontal line is conditional on the binary model. Diamonds are Table 7
central estimates. The nominal mass errors are ignored for this check.
The two masses to the right of 164 Jupiter masses are beyond the binary
prior. Even after separating those two, the count is four of ten.
These intervals describe the discrete model. This selected sample cannot
establish calibration or a false-positive rate on the sky.

[Protocol](../../../docs/cloud-validation-protocol.md) ·
[Use your own data](../../cloud_validation/README.md) ·
[All fits](fits.csv) · [Comparisons](comparisons.csv) ·
[Matched controls](injections.csv) · [Summary](summary.json)

## Where the result changes

The hypotheses use the same distribution over age and primary mass.
The binary components either share a cloud setting or draw independently
from six settings, including clear. The mass ratio is uniform over the
available secondary cells at each primary. Both models lose support at
the edge of the evolution and atmosphere grids. Of 768 primary cells, 628
survive. Of those, 306 have only partial mass-ratio support.

| Fine grid | Additional error per band | Binary / single / inconclusive | Mass inside interval | Median absolute mass error in Jupiter masses |
|---|---:|---:|---:|---:|
| Shared, raw | 0 | 9 / 0 / 3 | 4 | 58.1 |
| Independent, raw | 0 | 9 / 0 / 3 | 4 | 61.1 |
| Shared, rescaled | 0 | 8 / 0 / 4 | 3 | 57.4 |
| Independent, rescaled | 0 | 8 / 0 / 4 | 4 | 61.2 |
| Shared, raw | 0.10 mag | 9 / 3 / 0 | 7 | 45.7 |
| Independent, raw | 0.10 mag | 9 / 3 / 0 | 7 | 45.8 |
| Shared, rescaled | 0.10 mag | 9 / 3 / 0 | 7 | 45.1 |
| Independent, rescaled | 0.10 mag | 10 / 2 / 0 | 6 | 45.5 |

Minimum χ² at or below 11.345 is a descriptive screen for three bands.
We report the relative winner only if it passes. No p-value follows after
searching a library. The unscaled independent model improves mean absolute
omitted-band error in 11 of 12 systems. Its median absolute error in unsigned
contrast, averaged across bands within a system first, is 0.36 mag.
Contrasts share measurements and transformations with the fitted totals.

The previous [clear-grid Gl 417BC check](../evolution-evidence/README.md)
favoured a single object and rejected both fits. The raw independent
Diamondback binary model here passes with χ² 8.23 but predicts a median of
68.3 Jupiter masses against 99.2. Its rescaled counterpart fails at 23.14.
Both the atmosphere library and the evolution model changed between studies.
An isolated causal effect of clouds cannot be inferred from that comparison.

**Sensitivity is material.** The integrated flux of 87 of 400 cloudy
spectra differs from σT⁴ by over 10%. The second run scales each node
to that total before interpolation. This is a sensitivity analysis. A
finite wavelength range and spectral resampling can change the integral.
Resolution also matters. Doubling the three grid counts changed one
unscaled independent-cloud decision at the reported errors. The maximum
change in natural log evidence ratio was 3.74 there and 9.17 after rescaling.
No convergence or physical mass accuracy is claimed.

## What the controlled pairs show

Each row uses the same 48 primary cells and the same noise draws across
the three scenes. Truth uses a finer mesh within the same model family.
Cells were sampled once. Do not treat the scenes as 144 independent stars.

| Injected scene | Shared model calls binary | Independent model calls binary | Changes to binary / away from binary |
|---|---:|---:|---:|
| Single | 6 / 48 | 9 / 48 | 4 / 1 |
| Pair, same setting | 35 / 48 | 33 / 48 | 1 / 3 |
| Pair, differing settings | 21 / 48 | 30 / 48 | 9 / 0 |

Three of the nine additional recoveries were previously inconclusive.
Six were previously called single. The more flexible library gains on
mixed pairs at a cost on both other scenes. A survey deciding which
targets to follow up needs a representative single-object control sample
and a loss for false alerts before it could choose between these rules.

## Data and scope

[Dupuy & Liu (2017)](https://doi.org/10.3847/1538-4365/aa5e4c) Tables
7, 8 and 9 supply the mass, direct parallax and photometry. HD 130948BC
lacks a direct Table 8 entry and is excluded. Gl 417BC is a previously
examined development case with the earlier 2MASS crossmatch and
[21.93 pc distance](https://doi.org/10.1088/0004-637X/790/2/133).
2MASS J0920+3517AB has suspected higher multiplicity. Its mass and that
of Kelu-1AB exceed the nominal support. Signed differences in
[withheld.csv](withheld.csv) preserve the two J-band reversals. The
fit scores their absolute values. Table 9 combines direct and transformed
photometry. Errors up to 0.095 mag in Ks are retained. No new imaging,
resolved classification or discovery is implied.

[Morley et al., Sonora Diamondback](https://doi.org/10.5281/zenodo.12735103),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), provides the
solar hybrid evolution sequence and the atmosphere spectra. The derived
[track](track.csv) selects an age and mass range and converts the mass
unit. The [surface table](surface.csv) integrates spectra through SVO
2MASS profiles against CALSPEC Vega at zero magnitude, assuming a nominal
Jupiter radius at 10 pc. See the [source recipe](../../cloud_validation/README.md).
