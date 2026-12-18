# Simulate unocculted starspots

A transit measures the blocked light relative to the total stellar light.
A dark region outside the transit chord can deepen a transit even when the
planet is unchanged. Here we hold the planet fixed and vary only spot coverage.

## Build a flat transit

```python
import numpy as np
from tierra_plus.models import Spectrum
from tierra_plus.contamination import contaminate_transit

planet = Spectrum((1.1, 1.4, 1.7), (0.01,) * 3, (0.0001,) * 3)
for fraction in (0.0, 0.1):
    observed = contaminate_transit(
        planet, photosphere=[1, 1, 1], spots=[0.5, 0.7, 0.9],
        faculae=[1, 1, 1], spot_fraction=fraction,
    )
    shift = (np.array(observed.flux) - planet.flux) * 1e6
    print(np.round(shift, 1))
np.testing.assert_allclose(shift, [526.3, 309.3, 101.0], atol=0.1)
```

## Check the first bin by hand

With no spots the shift is zero. At 10% coverage the first bin has
disk intensity `0.9 × 1 + 0.1 × 0.5 = 0.95`. The inferred depth is
`0.01 / 0.95`, an increase of about 526 parts per million. Different spot
contrasts across the three bins give a flat planet an apparent slope.

## Change the control

Set all spot intensities to 0.5 and repeat. The offset remains but the
slope vanishes. To model a star, replace these illustrative values with
positive specific intensities in common units on the same wavelength grid.
The calculation assumes a quiet transit chord and omits limb dependence.
The scaled measurement uncertainties exclude uncertainty in the intensities.

[Forward models](../api/spectra.md) · [Physical assumptions](../theory/index.md)
