# Reproduce the evidence tests

[Findings and limitations](../results/evolution-evidence/README.md) · [Offline tests](../../tests/test_evidence.py)

## Inspect the decisions offline

From the repository root, with the development dependencies installed,
run the following commands. The first command installs the locked environment
if needed. The tests use local tables only. The optional inference extra
includes SciPy for the quadrature test.

```sh
uv sync --locked --dev --extra inference
uv run --no-sync pytest -q tests/test_evidence.py
D=examples/results/evolution-evidence
mkdir -p .evidence-review
gzip -dc "$D/colour/paired.csv.gz" > .evidence-review/colour.csv
uv run --no-sync tierra-plus compare .evidence-review/colour.csv \
  --baseline single --candidate select50 --second blend --fraction 0.25
```

Open the decompressed file in the [offline comparison](../comparison/README.md)
to change the blend share. Use `average50` to reproduce the former mixture.
For physical pairs use `coeval/fine_paired.csv.gz` or
`coeval/scale_paired.csv.gz`. In these two files every row is accepted.
Use `state` to join `coeval/injections.csv.gz`. The projected colour
experiment and the coeval experiment have different states.

Every study stores hashes of the uncompressed CSV files in `summary.json`.
The tests also recompute the Gl 417BC evidence from all 22,800 saved
model rows, eliminating the common magnitude shift independently of
the original covariance calculation. That check uses no spectra or
network. Use the study-specific scripts below to regenerate photometry.

## Build a fresh research environment

Use Python 3.12 for the evolutionary models. The [0.11.2 wheel](https://pypi.org/project/species/0.11.2/)
does not expose `evolution_model`. The [pinned source](https://github.com/tomasstolker/species/tree/957dcd5f6864b39cd40ed6f9b780009bce386b18)
does. The code uses private methods at that revision. The explicit
quadrature requires neither UltraNest nor MultiNest. Import warnings
about those optional samplers are expected. The research environment is
separate from the library. The large inputs, HDF5 database and extracted
archives belong in a fresh local directory. Allow several GB of free space
and a filesystem supporting sparse temporary files for the ZIP reader.

```sh
set -eu
W=.evidence-replay
mkdir "$W"
mkdir "$W/raw" "$W/real"
uv venv --python 3.12 "$W/env"
P="$W/env/bin/python"
uv pip install --python "$P" -r examples/evidence/requirements.txt
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
base=https://home.strw.leidenuniv.nl/~stolker/species
for file in parsec_evolution.dat alpha_lyr_stis_011.fits sonora-bobcat.tgz sonora-diamondback.tgz
do
    curl -fLsS --retry 3 "$base/$file" -o "$W/raw/$file"
done
file=evolution_and_photometery.tar.gz
curl -fLsS --retry 3 "https://zenodo.org/api/records/5063476/files/$file/content" -o "$W/raw/$file"
"$P" -m examples.evidence.species_grid "$W" --init
"$P" -m examples.evidence.coeval "$W" --output "$W/coeval"
```

Use the same shell for the following blocks. Inputs are hash checked.
If a source changes, inspect it before considering a new record. Do not
rerun initialization on an existing database. Output directories must
be new. The data for the original colour study are small and can be
replayed with the standard Python 3.11 environment.

```sh
uv run --no-sync python -m scripts.prepare_sonora_photometry --output "$W/diamondback"
uv run --no-sync python -m examples.evidence.colour --diamondback "$W/diamondback" \
  --bobcat "$W/raw/evolution_and_photometery.tar.gz" --output "$W/colour"
"$P" -m examples.evidence.clear "$W"
"$P" -m examples.evidence.transfer "$W" --output "$W/transfer"
"$P" -m examples.evidence.sensitivity "$W" --output "$W/sensitivity"
"$P" -m examples.evidence.origin "$W" --spectra "$W/sensitivity/spectra.csv.gz" \
  --download --output "$W/origin"
MPLBACKEND=Agg "$P" -m examples.evidence.figure "$W" "$W/overview.png"
```

The ZIP reader retrieves only the central directory and byte ranges for
80 clear spectra and 19 targeted cloudy checks. It validates the directory
digest and member CRCs. The clear files are original high resolution
spectra. The cloudy library in the transfer experiment uses the species
resampling. The audit checks a subset against the originals. It cannot
establish agreement everywhere. File names, SHA-256 hashes and all
sensitivity outcomes appear in the respective results.

## Retrieve the observational control

Use [IRSA TAP](https://irsa.ipac.caltech.edu/TAP/) for the one-row catalog
query and the [SVO Filter Profile Service](https://svo2.cab.inta-csic.es/svo/theory/fps/)
for the three measured bandpasses. The scripts verify both the raw files
and the source quality flags. The checked output is for the historical
distance in [Dupuy et al. 2014](https://doi.org/10.1088/0004-637X/790/2/133).

```sh
curl -fLsS --retry 3 -G https://irsa.ipac.caltech.edu/TAP/sync \
  --data-urlencode REQUEST=doQuery --data-urlencode LANG=ADQL --data-urlencode FORMAT=csv \
  --data-urlencode "QUERY=select designation,ra,dec,j_m,j_msigcom,h_m,h_msigcom,k_m,k_msigcom,ph_qual,cc_flg,rd_flg,bl_flg from fp_psc where designation='11122567+3548131'" \
  -o "$W/real/photometry.csv"
for b in J H Ks
do
    curl -fLsS --retry 3 "https://svo2.cab.inta-csic.es/svo/theory/fps/fps.php?ID=2MASS/2MASS.$b" \
      -o "$W/real/$b.xml"
done
"$P" -m examples.evidence.gl417bc "$W" --real "$W/real" --output "$W/gl417bc"
MPLBACKEND=Agg "$P" -m examples.evidence.observed_figure "$W/gl417bc" "$W/gl417bc/colour.png"
```

Compare decompressed table hashes for exact replay on matching builds.
Across platforms compare numerical tolerances and decisions first.
The quantitative tests specify probes for the native likelihood,
bandpass integration, scale marginalization and the evidence ratio.

## Sources

The analysis uses [species](https://github.com/tomasstolker/species),
the [PARSEC](https://stev.oapd.inaf.it/cgi-bin/cmd) table distributed
with that software and [CALSPEC Vega](https://www.stsci.edu/hst/instrumentation/reference-data-for-calibration-and-tools/astronomical-catalogs/calspec).
It derives simulated and model photometry from [Marley et al., Sonora Bobcat](https://doi.org/10.5281/zenodo.5063476)
and [Morley et al., Sonora Diamondback](https://doi.org/10.5281/zenodo.12735103),
both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Changes include interpolation, filter integration, radius scaling,
combining sources, adding noise and the separately marked rescaling test.
The original grids are not redistributed.

This work also uses data products from the Two Micron All Sky Survey,
a joint project of the University of Massachusetts and the Infrared
Processing and Analysis Center at Caltech funded by NASA and NSF, accessed
through the NASA/IPAC Infrared Science Archive. The SVO Filter Profile
Service supplied the independent transmission curves.
