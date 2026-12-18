# Replay a field rotation experiment

Two exposures can reveal a companion when the receiver response stays
stable. Use an equal incident photon budget to compare rotating by 90°
with repeating the original view. Test single stars too. Otherwise a rule
that always declares a companion would appear perfect.

![Five simulated observing conditions](../../examples/results/rotation/overview.svg)

## Recompute the rates

```python
import json
from pathlib import Path

root = Path("examples/results/rotation")
cases = json.loads((root / "summary.json").read_text())["cases"]
for name in ("stationary", "pupil", "unknown_axis", "width_change"):
    run = cases[name]["guarded"]
    single, blend = run["single_star"], run["blend"]
    print(name, single["triggers"], blend["triggers"],
          round(blend["mean_absolute_error_k"], 1))
    assert single["n"] == blend["n"] == 36 * 32
```

The stable finite pupil flags 1,152 blends and three single stars. With a
changed receiver width it still flags 1,152 blends, but also 1,112 single
stars. Dividing 1,112 by 1,152 gives the 96.5% false alarm rate.
An unknown pair direction reduces the blend count to 459. The 32 noise
draws per state probe repeated measurements of the same 36 atmospheres.

## Replay from counts

```bash
python -m examples.cloud_audit.replay
```

This checks the saved tables and recomputes 41,472 decisions from recorded
counts. Add `--full` to fetch pinned model data and rebuild five simulations
in a temporary directory. The [experiment design](../rotation-design.md)
states which conditions were selected in advance.

## Decide what to report

For aligned rotation, mean absolute error on blends fell from 64.0 to
46.7 K. Coverage among accepted estimates rose from 51.5% to 91.3%,
while acceptance fell from 80.4% to 76.8%. Report all three quantities
along with single-star errors and the assumed calibration stability.

{download}`Explore all nine conditions <../../examples/results/rotation/explorer.html>`
or inspect the [count records](https://github.com/Vectigen/tierra-plus/tree/main/examples/results/rotation).
These are synthetic measurements. The trial does not measure telescope performance.
