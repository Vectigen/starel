# Second Look control cases

22 December 2026 · Software validation plan

Freeze these cases before running the implementation. The examples are
constructed tests of the calculations. They provide no estimate of the
accuracy of a telescope, a station or a detection pipeline.

## Relative positions

Use signed east and north offsets, a right-handed rotation from corrected
detector coordinates into the east–north plane, and a **2 mas** prediction
tolerance for this exercise. The detector axis angle increases from east
toward north. Choose a tolerance for real work on separate calibration data.

1. Collapse identical repeats of a fit within a visit. Reject conflicting
   copies. Count excluded visits and remove them before fitting.
2. For each coordinate frame, average the usable visits within each block.
   Predict each omitted block from the unweighted mean of the other block
   means. Record the largest Euclidean prediction error across all held-out
   visits. A frame passes when that error is at most the declared tolerance.
3. Report a preference only with at least three usable blocks, exactly one
   passing frame and the same sole passing frame after deleting any one
   block and repeating the prediction test. Keep both, neither, unstable
   and insufficient outcomes distinct. These are sensitivity checks.
4. For four quarter-turns and sky offsets (30, 31, 29, 30) mas along
   east, the sky error must be 4/3 mas and the sky frame must survive.
   Inject a fixed detector feature at 30 mas and require the converse.
   Equal rolls must leave the frames tied. If just one block changes
   angle, removing it must prevent a preference. Include a case where
   both predictions fail and a case with too few usable blocks.
5. Check invariance to reordered rows, repeated records and a change
   of sky axes. Compare the optimized prediction with explicit refits
   including unequal block sizes. Keep failed cases in the example.

## Event timing

Use a shared relative time origin and integer milliseconds. Bracket
each onset from the start of the last clear integration through the
end of the first changed integration. Add the signed clock correction
and widen both ends by its residual error bound. Subtract the entire
fade interval from the drift interval. Positive means fade first.
Negative means drift first. Intervals containing zero include a tie.
Missing bounds leave the order unknown. Never interpolate across a gap.

For 2 ms integrations stamped at their start, last clear and first
changed at (90, 95) and (110, 115) ms, with zero corrections and 1 ms
uncertainty on each stream, expect [11, 29] ms. Test reversed order
after a clock correction, overlap, exact contact, unknown markers
and odd-duration midpoint stamps. Cross-check all endpoint combinations.

## Replay

Keep observations, simulations and numerical checks in separate files.
Require the same file digest, software version, parameters and decisions
on local replay. Reject mixed evidence, malformed records and altered
reports. Compare a second implementation against the fixtures. Replaying
the same calculation alone cannot verify calibration or the underlying
physical interpretation.

## Transfer across two conditions

Retrospective design, 22 December 2026. The aggregate results are public.
Freeze the following calculation before counting the matched transitions.
Use the existing [blend experiment](../results/blend-transfer/README.md)
at revision `7f44582`. The SHA-256 of its `decisions.csv` is
`211898dd250a6903d3ed36349a48b0bc36e57484b4b953988aa5996d469927d2`.

* Keep all three methods, 36 temperature–metallicity states and 32 paired
  draws per state. Compare single star to blend in this direction.
  Treat one state and draw as one pair. Reuse of the same state limits
  generalization.
* Classify each interval as rejected, accepted and missing its label,
  or accepted and covering it. Cross-tabulate all nine transitions per
  method. Report how many covered intervals stay covered, how many
  lose coverage or acceptance, and how many new successes replace them.
  Count the states affected by at least one loss and by at least one gain.
* Check the matrix against direct set intersections from the original CSV,
  bypassing the library's reader and estimate logic. Require exact counts
  and the known margins 881/477, 826/808 and 914/913 for single, mixture
  and widen respectively. A disagreement blocks interpretation.
* Preserve all outcomes. No fitting, population rate, uncertainty level,
  causal attribution or new detection is inferred from these counts.
