"""Show the integrated colours of a known pair against every allowed clear model."""

import argparse
import csv
import gzip
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .figure import INK, MUTED, RUST, SEA, SOFT


def draw(folder, output):
    data = json.loads((folder / "summary.json").read_text())
    with gzip.open(folder / "models.csv.gz", "rt") as f:
        rows = [r for r in csv.DictReader(f) if r["source"] == "table" and r["factor"] == "2"]
    fig, ax = plt.subplots(figsize=(10, 3.45))
    fig.subplots_adjust(left=0.205, right=0.976, bottom=0.24, top=0.73)
    fig.text(
        0.04,
        0.876,
        "Gl 417BC is redder than every clear model tested",
        weight="bold",
        fontsize=16,
        color=INK,
    )
    fig.text(
        0.04,
        0.78,
        "Observed combined light and full ranges of the two Sonora Bobcat model grids",
        color=MUTED,
        fontsize=10.5,
    )
    ax.set_xlim(-0.15, 2.15)
    ax.set_ylim(-0.55, 2.56)
    ax.set_yticks([2, 1, 0], ["2MASS observation", "Single model", "Binary model"])
    ax.set_xticks(np.arange(0, 2.01, 0.25))
    ax.tick_params(length=0, pad=8, colors=INK)
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color=SOFT, lw=0.75)
    ax.set_axisbelow(True)
    for y, mode, col in [(1, "single", INK), (0, "binary", SEA)]:
        k = [float(r["J"]) - float(r["Ks"]) for r in rows if r["model"] == mode]
        ax.plot([min(k), max(k)], [y, y], lw=9, c=col, solid_capstyle="butt")
        ax.text(max(k) + 0.04, y, f"{max(k):.3f} max", va="center", color=col, fontsize=10)
    err = np.hypot(data["errors"][0], data["errors"][2])
    obs = data["j_ks"]
    ax.errorbar(obs, 2, xerr=err, fmt="o", color=RUST, lw=2, capsize=5, markersize=7)
    ax.text(
        obs - 0.10, 2, f"{obs:.3f} ± {err:.3f}", ha="right", va="center", color=RUST, weight="bold"
    )
    ax.set_xlabel("J − Kₛ colour (mag)                       Redder →", labelpad=9, color=INK)
    fig.savefig(output, dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    draw(args.folder, args.output)
