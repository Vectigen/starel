# Second Look worksheet

## A short note for the application

[Second Look Grants](https://www.noether.one/grants) · Optional outline

- **Introduction** — My name, affiliation if relevant, and the part of the work where I need help.
- **Observations** — The archive, instrument, public programme or type of station record I can access.
- **Question** — I want to distinguish ___ from ___. The observation that would change my mind is ___.
- **Output** — I plan to publish ___ and credit ___.

Send a description only to the address on the programme page. Leave
credentials, station records, unpublished identifiers and attachments out.

---

## Private working record for the investigator and reviewer

**Before opening the test data**

- [ ] Write the main claim and a plausible alternative. Record the metric,
      units, comparison method, tolerance, exclusions and inconclusive outcome.
- [ ] Pin the input versions, checksums, code revision and permission scope.
      Assign anonymous IDs. Record which products share exposures or calibration.
- [ ] Separate tuning and test objects. Choose a positive control and a
      failure case. Decide which visit, date, object or pass to omit in turn.

**Choose the relevant checks**

- **Imaging** — Verify pixel scale, handedness, sky angle, model of the
  point spread function and fit flags on a reference field. Check for bright
  neighbours outside the crop. Record any changes under an independent fit.
- **Timing** — Specify the clock, units, stamp convention, integration
  length, correction sign and maximum residual offset. Preserve missing
  samples. Define the event thresholds and pairing rule before comparing.
- **Retrievals** — Record the source of each reference value. Preserve
  rejected fits. Compare stacked and individual spectra on matched objects.
- **Prior reports** — Record aliases, search date and release. Check
  object-level products as well as summary tables. For periodic signals
  compare epochs and half, nominal and double periods. Distinguish a
  linked observation, a pipeline alert, a classification and a published
  interpretation. Keep inaccessible sources marked unknown.

**Independent check**

| Evidence | Investigator | Independent reviewer |
| --- | --- | --- |
| Measured quantity, units and calibration limits | | |
| Simulation or injection, known answer and recovery | | |
| Numerical replay, version and mismatches | | |
| Independent reduction or alternative calculation | | |
| Rejected cases and remaining ambiguity | | |

Reviewer, repeat the main measurement from permitted source data before
reading the investigator's result. Record discrepancies and a narrower
claim if needed. A matching JSON report checks repeatability only.

**Release decision** — Record the exact claim, unresolved alternatives,
data rights, authorship, acknowledgements and any embargo. Station records
require written operator permission before release. Check derived reports
for identifying details and agree on handling and deletion with the operator.
