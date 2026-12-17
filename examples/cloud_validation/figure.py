"""Regenerate the interval check from the two public CSV files (optional matplotlib)."""

import csv

import matplotlib.pyplot as plt
import numpy as np

from . import OUTPUT


def draw():
    with (OUTPUT / "withheld.csv").open() as f:
        truth = {r["name"]: float(r["total_Mjup"]) for r in csv.DictReader(f)}
    with (OUTPUT / "fits.csv").open() as f:
        data = [
            r
            for r in csv.DictReader(f)
            if (r["factor"], r["scaled"], r["floor"], r["model"])
            == ("2", "False", "0", "independent")
        ]
    data.sort(key=lambda r: truth[r["name"]])
    fig, ax = plt.subplots(figsize=(9.2, 6.2))
    ink, blue, red = "#172d3d", "#007879", "#ba461b"
    fig.subplots_adjust(top=0.80, left=0.23, bottom=0.16, right=0.97)
    fig.text(
        0.03, 0.94, "How much mass does the light predict?", color=ink, fontsize=18, weight="bold"
    )
    fig.text(
        0.03,
        0.89,
        "Integrated J, H and Kₛ  /  independent cloud settings  /  published errors",
        color=ink,
        fontsize=11,
    )
    ax.axvspan(164, 200, fc="#f3eee8", zorder=-3)
    for i, r in enumerate(data):
        low, mid, hi = (float(r[k]) for k in ("m05", "m50", "m95"))
        color = blue if r["adequate"] == "True" else "#87949c"
        ax.hlines(i, low, hi, lw=2.4, color=color)
        ax.scatter(mid, i, s=36, color=color, zorder=4)
        ax.scatter(truth[r["name"]], i, s=48, marker="D", color=red, edgecolors="white", zorder=5)
    ax.set_yticks(np.arange(len(data)), [r["name"] for r in data])
    ax.set(xlim=(0, 200), ylim=(len(data) - 0.4, -0.6), xticks=np.arange(0, 201, 20))
    ax.set_xlabel("Total mass in Jupiter masses", color=ink, labelpad=9)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#dfe5e8")
    ax.tick_params(length=0, pad=6, labelsize=9, colors=ink)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(0.03, 0.035, "●   Median and 90% interval", color=blue)
    fig.text(0.33, 0.035, "●   Failed fit", color="#66737a")
    fig.text(0.49, 0.035, "◆   Dynamical mass", color=red)
    fig.text(0.75, 0.035, "Shading beyond grid", color=ink)
    fig.savefig(OUTPUT / "mass.png", dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    draw()
