# Example studies

Each example pairs a scientific question with a calculation you can inspect.

| Question | Work through | Inspect the evidence |
|---|---|---|
| Can a steadier estimate be worse? | [Compare two estimators](tutorials/compare.md) | [Carbon-to-oxygen predictions](https://github.com/Vectigen/starel/tree/main/examples/opacity_pairs) |
| Can the star change a transit spectrum? | [Vary spot coverage](tutorials/contamination.md) | [Stellar intensity assumptions](theory/index.md) |
| Which information comes from the prior? | [Vary spectral overlap](tutorials/geometry.md) | [Controlled study](causal-reliability-protocol.md) |
| Does a second view help? | [Replay photon counts](tutorials/rotation.md) | [Receiver drift](receiver-stress-design.md) |
| Do the same predictions succeed? | [Revisit matched trials](tutorials/second-look.md) | [Count lost and gained intervals](https://github.com/Vectigen/starel/tree/main/examples/second_look) |
| Should a retrieval report a value? | [Interpret an abstention](tutorials/audit.md) | [Cloud challenge](sonora-photometry-protocol.md) |
| How closely does sampling match an analytic solution? | [Run a retrieval](tutorials/retrieval.md) | [Repeated noise trials](https://github.com/Vectigen/starel/tree/main/examples/results) |

## From simulation to observations

In the [opacity experiment](opacity-pairs-design.md), the matched model
moved 22.7% less than the pooled fit, but error increased in all four
held-out groups. Both opacity and noise changed. The comparison cannot
separate their individual effects.

In the [WASP-39b example](https://github.com/Vectigen/starel/tree/main/examples/results/wasp39-prism),
a fixed model fits the observed spectrum better than a flat line.
Both leave excess residual scatter under independent errors. The same
data informed template selection, so this checks a conditional fit.
A molecular detection would require additional evidence.
