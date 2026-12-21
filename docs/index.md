# STAREL

**Stellar and Atmospheric Retrieval Evaluation Library**

**Which model still works when the spectrum changes?**

A cooler companion can make a brown dwarf appear colder. A change in the
instrument can make a single star look like a pair. With `starel` you can
simulate both effects and measure how often an inference method confuses them.

```bash
pip install starel
```

[Install STAREL](installation.md) · [Run your first comparison](tutorials/compare.md) · [Python API](api/index.md) · [GitHub](https://github.com/Vectigen/starel)

## One source, two views

![Simulated companion detections, false alarms and temperature errors](../examples/results/rotation/overview.svg)

With a known pair direction and stable optics, rotating the field reduced
mean absolute temperature error from 64.0 to 46.7 K on synthetic blends.
When the receiver response changed, the same rule flagged 96.5% of single
stars. [Replay the experiment](tutorials/rotation.md) to trace those rates
back to the recorded photon counts.

## Revisit an observation

[Second Look](tutorials/second-look.md) checks whether an offset follows
the sky or detector, bounds the order of a power fade and pointing drift,
and traces which retrievals fail across conditions. Run one example
locally and save the report for independent review.

<a href="_static/second-look.zip" download>Download the Second Look kit</a>
and open `index.html` after unzipping. All four example reports work offline.

## Explore the data

{download}`Download the offline comparison tool <../examples/comparison/compare.html>`
and the {download}`example CSV <../examples/comparison/template.csv>`.
Open the HTML locally and select **Open predictions**. Change the share of
noisy observations to see where the preferred method changes.

```{toctree}
:hidden:
:caption: Getting started

installation
tutorials/index
examples
```

```{toctree}
:hidden:
:caption: Reference

api/index
theory/index
backend-integration
```

```{toctree}
:hidden:
:caption: Experiments

paired-comparison-design
external-comparison-design
opacity-pairs-design
causal-reliability-protocol
physical-grid-protocol
spectral-adequacy-diagnosis
reliability-audit
sonora-photometry-protocol
cross-grid-protocol
blend-transfer-protocol
probe-design
receiver-stress-design
rotation-design
```
