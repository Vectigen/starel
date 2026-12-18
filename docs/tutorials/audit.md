# Interpret an abstention

A spectral grid can return narrow intervals on the few cases it accepts.
Use a separate validation sample to check whether enough cases survive.

## Run the bundled audit

From the repository root, create a fresh output directory for each run.

```bash
AUDIT_DEMO=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
python -m examples.reliability_audit_demo --output "$AUDIT_DEMO/run"
ls "$AUDIT_DEMO/run"
```

## Check the denominator

In the full equilibrium panel, 22 out of 32 validation states are accepted.
All 22 intervals contain their labels. The acceptance rate is 68.75%, below
the prescribed 70% floor. The correct decision is to abstain. Restricting
the panel to interior labels after seeing these outcomes gives an example
of the acceptance path but invalidates it as independent evidence.

## Supply your own observation

Prepare four separate [input bundles](../reliability-audit.md#input-bundles).
Keep the model grid fixed. Set the threshold using calibration cases and
evaluate it on new validation states before opening the observation.

```bash
tierra-plus audit --help
```

Inspect the failure reasons before changing any threshold. A measurement
outside the supported wavelength geometry needs a compatible grid.
A failed validation floor calls for a new study with independent cases.
Even a successful audit remains conditional on the supplied grid and the
population represented by validation.

[Audit API](../api/audit.md) · [Recorded cases](https://github.com/Vectigen/tierra-plus/tree/main/examples/results/reliability-audit)
