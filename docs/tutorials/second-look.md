# Check a result across observations

The [documentation home](../index.md) offers a downloadable kit with
four reports, their input tables and a review worksheet. Unzip the folder
and open `index.html`. Reading the examples requires no installation.

Choose one check. Run it in a local directory with STAREL 0.2.2 or a
checkout containing `starel second-look`. Each command prints JSON by
default. Add `--html` to create a printable report with no network requests.
The examples below use simulated values.

For [Second Look Grants](https://www.noether.one/grants), introduce
yourself and describe the data, question and proposed publication.
Use the {download}`review worksheet <../../examples/second_look/worksheet.md>`
to plan an independent check. Keep identifying labels, logs and
unpublished measurements private.

## Does the offset follow the sky?

A source fixed relative to a star can appear to rotate on the detector.
A detector feature can instead rotate in the calibrated sky image.
Use this check over a period short enough that real relative motion
would be negligible at the chosen precision.

```sh
starel second-look example positions > visits.csv
starel second-look positions visits.csv --tolerance-mas 2 > visits.json
starel second-look positions visits.csv --tolerance-mas 2 --html > visits.html
```

The example uses 2 milliarcseconds (mas) as a radial prediction tolerance.
For a measurement, set this in advance using external controls with
similar separation, brightness, sampling, scale and orientation errors.
An individual centroid error or scatter within a joint fit is insufficient.

| Column in [the example](https://github.com/Vectigen/starel/blob/main/src/starel/second_look/positions.csv) | Meaning |
| --- | --- |
| `kind` | One of `observation`, `simulation`, `check` throughout a file |
| `case` | One source and one reduction, using anonymous IDs |
| `block` | Group to hold out together, such as a night with a common calibration |
| `visit` | One joint fit within a case, even when multiple detector rows repeat it |
| `roll_deg` | Angle of parity-corrected detector +x, from east toward north, within ±360° |
| `east_mas`, `north_mas` | Signed offsets of the same feature relative to the same reference |
| `use` | 1 to include, 0 to retain as excluded. All three numeric fields may be blank on excluded visits |

Use calibrated 2D vectors. A one-dimensional scan or unsigned separation
lacks the required direction. Convert instrument angle conventions first.
For example, if detector +x points north, use 90°. A detector feature at
(+30, 0) then appears at (0, +30) on the sky. A 180° label swap changes
the test. Fix component identities independently.

The sky model uses the measured vector. The detector model rotates
it by minus the roll. In each frame, average visits within each block.
Predict each omitted block by averaging the other block means with equal
weight. Score the largest distance from a held-out visit to its prediction.
Errors are rounded to nine decimal places in mas before comparison.
A frame passes when all distances are within the tolerance.

STAREL repeats this procedure after dropping each block. A preference
requires at least three usable blocks and the same sole passing frame in
the full and every reduced comparison. Identical visit records count once.
Conflicting records require a joint fit or a separate reduction.

```python
from importlib.resources import files
from starel.second_look import check_positions, check_timing, check_transfer

samples = files("starel.second_look")
visits = samples.joinpath("positions.csv").read_bytes()
cases = check_positions(visits, tolerance_mas=2)["cases"]
assert cases["sky-test"]["decision"] == "sky"
assert cases["optic-test"]["decision"] == "detector"
assert cases["one-turn"]["without_block"]["n3"]["outcome"] == "both"
assert cases["one-turn"]["decision"] == "unstable"
```

| Decision | Next check |
| --- | --- |
| `sky` | Test background sources, optical features that follow the sky and relative motion |
| `detector` | Measure isolated stars at similar detector locations |
| `both` | Increase angle diversity or improve calibration |
| `neither` | Check motion, changing optics, source identity and fit failures |
| `unstable` | Inspect the deletion that erased the preference |
| `insufficient` | Obtain more separately calibrated blocks |

The test assumes a single fixed vector in one of two frames. It cannot
rule out every optical effect, assign gravitational binding or supply a
probability of companionship. Correlated blocks weaken interpretation.

## Did the fade begin first?

Use already identified events in a common time system. The
[link audit guide](https://www.noether.one/docs/link-audit) covers
preparing station logs. This check starts after alignment and event
selection. It does not ingest telemetry or compute delivered bits.

```sh
starel second-look example timing > events.csv
starel second-look timing events.csv --html > events.html
```

Each `case` is one matched episode, with one `fade` and one `drift`
row in the `event` column. Use the same `kind` rule as above.
Express times as integer milliseconds relative to a common origin.

| Column | Meaning |
| --- | --- |
| `last_clear_ms`, `first_changed_ms` | Ordered timestamps bracketing the transition in that stream |
| `stamp` | `start`, `mid` or `end` of the integration |
| `duration_ms` | Non-negative duration shared by those two samples. Use zero for instantaneous readings |
| `correction_ms` | Signed value **added** to the logged time to put it on the reference clock |
| `error_ms` | Non-negative bound on residual timing error including drift, jitter and rounding |

An onset may lie anywhere between the beginning of the last clear
integration and the end of the first changed one. Widen that interval
at both ends by the timing error. For fade window [a, b] and drift
window [c, d], the lag lies in [c − b, d − a]. These are conservative
bounds conditional on the declared timing model and correct event pairing.

```python
events = check_timing(samples.joinpath("timing.csv").read_bytes())["cases"]
assert events["clean"]["drift_minus_fade_ms"] == [11, 29]
assert events["clock"]["drift_minus_fade_ms"] == [-39, -21]
assert events["touch"]["decision"] == "overlap"
assert events["gap"]["decision"] == "unknown"
```

A positive lower bound means fade first. A negative upper bound means
drift first. Intervals containing zero leave order unresolved. Leave
unknown timing fields blank. A missing bracket yields `unknown`.
A gap between known bounds widens the window. If a gap could hide
multiple episodes, leave the pairing unresolved. Time order alone
cannot establish causation.

Both tables take UTF-8 CSV up to 2 MiB and 10,000 records. Use short
anonymous IDs of up to 64 ASCII letters, digits, dots, hyphens or
underscores, starting with a letter or digit. Position comparisons
accept up to 256 usable blocks per case.

## Did the same retrievals succeed?

Use the [paired CSV format](compare.md) with at least one method and
two states. Match each state and draw across two conditions. The
destination panel is `--second`. Declare a single evidence kind per file.
The same nominal interval level, measurement units and source of truth
must apply throughout. The CSV limit is 16 MiB.

```sh
starel second-look example transfer > predictions.csv
starel second-look transfer predictions.csv --second exposure --kind simulation
```

```python
predictions = samples.joinpath("transfer.csv").read_bytes()
result = check_transfer(predictions, second="exposure", kind="simulation")
fit = result["cases"]["fit"]
assert fit["first_successes"] == fit["second_successes"] == 2
assert fit["retained"] == 0
```

Both panels succeed twice. The successful trials are completely different.
Read `transitions` by row from the original panel and by column in the
destination. Rejection takes precedence. Otherwise an interval covering
the known label, including either endpoint, counts as covered.

Keep rejected predictions and avoid pairing a stack repeatedly with its
own individual exposures. Use separate labelled simulations or an
independent reference. See the
[recount on 1,152 matched pairs](https://github.com/Vectigen/starel/tree/main/examples/second_look).

## Repeat the calculation

```sh
starel second-look positions visits.csv --tolerance-mas 2 --verify visits.json
```

Use the original CSV bytes, software version, arguments and JSON.
Exit code 0 means an exact replay after normalizing report line endings,
1 a mismatch and 2 an input or command error. A match can reproduce
the same mistaken assumptions. Have a reviewer check the reduction,
clock or calibration against original records separately.

The reports include case or method IDs, derived quantities and a file
digest. Treat them as sensitive. Agree on access and retention before
sharing. Obtain written operator permission before release of station
records.
