# Separate a signal from a nuisance

Can a spectrum distinguish a target from a contaminant with a similar
shape? Hold signal strength and noise fixed, then vary only the cosine
overlap of the two whitened signatures.

```python
import numpy as np
from tierra_plus.diagnostics import (
    gaussian_posterior, nuisance_projected_gls, spectral_design,
)

y = [0.2, -0.3, 0.1]
for overlap in (0.0, 0.9, 0.99, 1.0):
    design = spectral_design([0.020, 0.021, 0.019], [0.0001] * 3, overlap)
    if overlap < 1:
        estimate, variance = nuisance_projected_gls(design, y)
        print(overlap, round(variance, 3))
        assert np.isclose(variance, 1 / (4 * (1 - overlap**2)))
    else:
        assert np.linalg.matrix_rank(design) == 1
```

The observations are centered and expressed in units of their noise.
The default target norm is two. Projecting out the nuisance leaves
squared target length `4(1 − overlap²)`. Its reciprocal is the variance.
It grows from 0.25 through 1.316 to 12.563. At exact overlap,
`nuisance_projected_gls` raises `ValueError` because only one direction remains.

## Inspect the role of a prior

Keep the last, rank-one design. Compare posterior means under two
different prior correlations.

```python
for rho in (-0.9, 0.9):
    mean, covariance = gaussian_posterior(design, y, rho=rho)
    print(rho, mean[0], covariance[0, 0] ** 0.5)
    assert np.isfinite(covariance).all()
```

The prior supplies information about combinations that the observations
cannot separate. A finite posterior width alone therefore cannot establish
identifiability. For a real spectrum, check the model derivatives and noise
covariance before treating this synthetic overlap as physically meaningful.

[Linear controls](../api/diagnostics.md) · [Prior-shift experiment](../causal-reliability-protocol.md)
