# Second Look with STAREL

Use a small table to challenge a result before writing it up. Pick the
question that could change your conclusion.

| Question | What to prepare | What could overturn the result |
| --- | --- | --- |
| Does a faint spot stay fixed on the sky? | Calibrated east and north offsets at different camera angles | Remove one night and the preference disappears |
| Did a power fade precede pointing drift? | Last clear and first affected samples in each stream | Exposure times or clock offsets change the order |
| Does a retrieval still work on a single exposure? | Matched predictions with known answers in two conditions | Different trials succeed even when the totals agree |

[Noether Labs' Second Look Grants](https://www.noether.one/grants)
offer in-kind support for telescope archive and optical station work.
Describe your observations, question and planned output in the introduction.
These checks are optional. Use the [worksheet](worksheet.md) to outline the
question, then keep the detailed review record locally.

## Try an example

To prepare the reports and blank worksheet for a class or review session,
run `python -m examples.second_look.kit dist/second-look.zip` from the
installed checkout. The builder uses only the bundled simulations and
the checked public table. Unzip and open `index.html` to read the reports
without installing anything. The documentation build includes the same kit.

From a checkout containing this directory, use Python 3.11 or later and
`python -m pip install .`. The examples ship with the package. Run these
commands in an empty working directory.

```sh
starel second-look example positions > visits.csv
starel second-look positions visits.csv --tolerance-mas 2 --html > visits.html

starel second-look example timing > events.csv
starel second-look timing events.csv --html > events.html

starel second-look example transfer > predictions.csv
starel second-look transfer predictions.csv --second exposure --kind simulation --html > predictions.html
```

Open the HTML files locally. The examples are simulations. The fitted
positions, time brackets and known labels come from the investigator.
STAREL reads the prepared tables offline. It does not extract sources
from images, align raw station streams or determine orbital binding.

[Input columns, assumptions and replay](../../docs/tutorials/second-look.md) ·
[Control cases](protocol.md)

## One fewer success concealed 255 changes

We revisited the [published simulation records](../results/blend-transfer/README.md)
with a question about individual predictions. When a second source adds
light, which intervals still contain the known primary temperature?
A success requires the pipeline to accept the interval **and** the interval
to cover the label.

| Method | Single source | With blend | Retained | Lost | Gained |
| --- | ---: | ---: | ---: | ---: | ---: |
| One atmosphere | 881 | 477 | 387 | 494 | 90 |
| Mixture | 826 | 808 | 722 | 104 | 86 |
| Widened interval | 914 | 913 | 786 | 128 | 127 |

For the widened interval, 116 of 128 losses were rejections. The other
12 intervals were accepted but missed the label. Losses occurred in 24
of the 36 physical states. The 127 gains offset almost all of those
losses in the total. Each method used the same 1,152 pairs from 36
states and 32 draws per state. The counts describe this grid. They
cannot establish a failure rate for an observed population.

From the repository root run the following independent recount.

```sh
python -m examples.second_look.replay
```

[The script](replay.py) checks the input digest, recomputes coverage
from the endpoints and compares all 27 matrix cells against set
intersections built from the archived flags. This checks the calculation
on shared inputs. A separate observational test is still needed.

For a stack versus exposure study, hold out entire source objects.
Give each underlying observation one matched key. Repeating a stack
beside every exposure would give heavily sampled objects extra weight.
Use injections or independent reference labels for the known answer.
A stack made from the same exposures is a comparator, not ground truth.
