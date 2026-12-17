# Try a library comparison

From a checkout with Python 3.11 or newer, run

```sh
python -m pip install -e .
tierra-plus assess examples/cloud_validation/mini.json --max-chi2 11.345
python -m examples.cloud_validation.replay
```

The first command after installation uses a [small synthetic case](mini.json).
Replace the arrays with your measured vector, covariance and two or more
candidate libraries. Each row of predictions is a complete possible spectrum.
All columns follow the order of the unique band labels. Use consistent units
and squared units for the covariance. Include shared calibration errors.
Pass nonnegative **probability masses** for library rows, including cell
widths. The tool normalizes each prior separately and uses equal model odds.

The Gaussian marginal density averages over each library. A smaller minimum
χ² measures the best supported fit. The choice is null for tied evidence or
if the leading library misses the stated χ² limit. Set this limit before
looking at the answers. The example value is specific to this demonstration.
For each omitted band, the tool refits using the remaining observations and
reports the conditional prediction, observed minus predicted and log density.
The log density is the joint log evidence minus the retained log evidence,
with covariance and normalization included. The conditional mean includes
the predicted measurement noise given the retained residuals. Splits overlap.

The replay uses NumPy alone and checks all published fit, comparison and
injection rows, including negative results. It prints the mesh sensitivity
and matched decision changes. Floating values allow 1e-8 relative or 1e-9
absolute difference. To inspect mass intervals see the
[results and limitations](../results/cloud-validation/README.md).

## Rebuild the reduced tables

For the optional spectral integration, follow the [source setup and filter
downloads](../evidence/README.md) including the clear members and cloudy
archive. Use Python 3.12 with NumPy 2, SciPy, Astropy and requests in that
environment. Let W be its working directory with raw and real subdirectories.
From the repository root run

```sh
curl -fLsS https://zenodo.org/api/records/12735103/files/evolution.zip/content -o "$W/evolution.zip"
curl -fLsS https://content.cld.iop.org/journals/0067-0049/231/2/15/revision1/apjsaa5e4ct9_mrt.txt -o "$W/phot.txt"
python -m examples.cloud_validation.panel "$W/phot.txt"
python -m examples.cloud_validation.tracks "$W/evolution.zip"
python -m examples.cloud_validation.photometry "$W"
python -m examples.cloud_validation.replay
```

The first three Python commands regenerate the reduced input tables in the
checkout. The first uses the checked transcription of Tables 7 and 8 in
[panel.py](panel.py). The aperture integrals reuse the same zero point as
the earlier check. The [species reader](https://github.com/tomasstolker/species/blob/957dcd5f6864b39cd40ed6f9b780009bce386b18/species/data/isochrone_data/iso_sonora_diamondback.py#L129-L143)
flags a misleading solar-radius header. Interpreting the values as Jupiter
radii agrees with both gravity and luminosity within 0.4% over 2,967 rows.
See [the check](../results/cloud-validation/radius.json). To redraw the mass
figure install matplotlib and run `python -m examples.cloud_validation.figure`.
