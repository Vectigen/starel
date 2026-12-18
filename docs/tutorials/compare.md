# Compare two estimators

Suppose a pipeline can reject uncertain predictions. How should you compare
it with one that always reports an estimate? Use known answers for every
observation, including those the pipeline would reject.

## Match observations

Open {download}`template.csv <../../examples/comparison/template.csv>`.
The eight rows cross two methods with two states and two conditions.
Each state has one draw. A draw identifies a simulated observation, while
posterior samples describe uncertainty about that observation.

```bash
tierra-plus compare examples/comparison/template.csv \
  --baseline A --candidate B --second noisy --fraction 0.25
```

## Find the crossover

```python
from pathlib import Path
from tierra_plus.paired import compare

raw = Path("examples/comparison/template.csv").read_bytes()
for fraction in (0, 0.25, 1 / 3, 0.5, 1):
    result = compare(raw, baseline="A", candidate="B",
                     second="noisy", fraction=fraction)
    a, b = result["baseline"], result["candidate"]
    print(round(fraction, 3), round(a["mixed"]["mae"], 3),
          round(b["mixed"]["mae"], 3))
```

| Noisy fraction | A error | B error |
|---:|---:|---:|
| 0 | 0 | 1 |
| 0.25 | 0.5 | 0.75 |
| 0.333… | 0.667 | 0.667 |
| 0.5 | 1 | 0.5 |
| 1 | 2 | 0 |

A gains two units of error per unit increase in the noisy fraction.
B starts at one and drops to zero. Solving `2f = 1 − f` gives a tie at
one third. This is a property of the supplied rows. Estimate the mix in
your own population independently.

## Account for rejected trials

At 25% noise, A covers 75% of trials. B rejects one clean observation.
Inspect `mixed.acceptance`, `mixed.conditional_coverage` and `mixed.yield`
together. Yield divides accepted, covered cases by all attempted cases.
A high conditional coverage can coexist with low yield.

## Import posterior samples

```python
from tierra_plus.paired import compare, from_samples

rows = []
for arm, bias in [("A", 0.5), ("B", 0.25)]:
    for panel in ("clean", "noisy"):
        for state, truth in [("low", 1.0), ("high", 3.0)]:
            x = truth + bias if panel == "noisy" else truth
            rows.append((arm, panel, state, "r0", truth, [x-1, x, x+1], True))
csv = from_samples(rows, level=0.90)
report = compare(csv, baseline="A", candidate="B", second="noisy", fraction=0.25)
assert report["candidate"]["mixed"]["mae"] == 0.0625
```

Replace each three-value list with equally weighted posterior draws.
For nested sampling, resample according to the posterior weights first.
Keep the same units, nominal level and state identities. Mismatched
identifiers break the comparison. Identical identifiers alone cannot
guarantee that the observations really were paired.

[Comparison API](../api/comparison.md) · [Study design](../paired-comparison-design.md)
