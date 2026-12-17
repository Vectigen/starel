# Finite-pupil and reference-free stress tests

[Design](../../../docs/receiver-stress-design.md) · [Results](summary.json) · [Every count and decision probability](photons.csv) · [Study overview](../../../RESEARCH.md)

**Neither geometry passed all four primary conditions.** Each cell gives
false flags on 1,152 singles and true flags on 1,152 blends. The line test
spends the entire incident budget on the target. The cross test spends half
on a reference.

| Case | Cross with reference | Line without reference |
|---|---:|---:|
| Matched Gaussian | 5 / 1,054 | 10 / 302 |
| Mismatched Gaussian | 1,096 / 1,152 | 5 / 317 |
| Finite pupil | 25 / 1,110 | 566 / 114 |
| Finite pupil, mismatch | 1,122 / 1,152 | 516 / 109 |
| Diagonal | 9 / 1 | 14 / 40 |
| Tenfold budget | 13 / 1,152 | 9 / 1,151 |

Conditioning on the first two moments and total removes a quadratic log
response in the line measurement. The circular pupil breaks that assumption.
Its response uses a normalized Bessel transform cross-checked against direct
angular quadrature. It is a physical stress model with no measured telescope
parameters. The [same-target experiment](../rotation/README.md) asks how much
can be recovered by changing sky orientation.
