"""Draw the three diagnostic panels from the saved trial summaries."""

import argparse
import csv
import gzip
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import ScalarFormatter

INK = "#172f46"
SEA = "#00796e"
RUST = "#b8431f"
MUTED = "#536675"
SOFT = "#dce3e9"


def draw(folder, output):
    def load(name):
        return json.loads((folder / name / "summary.json").read_text())

    plt.rcParams.update(
        {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": SOFT,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.labelsize": 10,
            "axes.labelpad": 8,
            "font.size": 10,
            "legend.fontsize": 9,
            "legend.frameon": False,
            "axes.axisbelow": True,
        }
    )
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(14, 5.1))
    fig.subplots_adjust(left=0.062, right=0.986, bottom=0.23, top=0.74, wspace=0.35)
    fig.text(0.03, 0.917, "What makes a binary fit win?", fontsize=19, weight="bold")
    fig.text(
        0.031,
        0.851,
        "Synthetic brown dwarfs     /     Equal prior odds     /     32 noise draws per state",
        color=MUTED,
        fontsize=11,
    )
    for ax, label in zip(
        (a, b, c),
        ("A    Temperature error", "B    Pairs recovered", "C    False binary choices"),
        strict=True,
    ):
        ax.set_title(label, loc="left", fontsize=12, weight="bold", pad=14)
        ax.grid(axis="y", color=SOFT, lw=0.65)
        ax.tick_params(length=0, pad=5)
    m = load("colour")["methods"]
    for arm, title, col, ls in [
        ("single", "Single fit", INK, "-"),
        ("select50", "Choose winner", RUST, "--"),
        ("average50", "Average models", SEA, "-"),
    ]:
        a.plot(
            [0, 100],
            [m[arm][k]["mae"] for k in ("single_star", "blend")],
            color=col,
            lw=2.3,
            ls=ls,
            label=title,
        )
        if arm != "single":
            x = m[arm]["crossings"]["mae"]["fraction"]
            y = m["single"]["single_star"]["mae"] * (1 - x) + x * m["single"]["blend"]["mae"]
            a.scatter([100 * x], [y], color=col, s=48, zorder=5, edgecolors="white")
    a.set(
        xlim=(0, 100),
        ylim=(28, 67),
        xlabel="Blend share in the sample (%)",
        ylabel="Mean absolute error (K)",
    )
    a.legend(loc="upper left", borderaxespad=0.3)
    ratios = ["0.55", "0.75", "0.95"]
    x = np.arange(3)
    base = load("coeval")["results"]
    sens = load("sensitivity")["results"]
    for i, (tag, label, col) in enumerate(
        [("10", "10% normal", INK), ("50", "50% normal", SEA), ("scale", "Broad uniform", RUST)]
    ):
        if tag == "scale":
            q = base[tag]["selected_binary"]["select50"]["blend"]["by_ratio"]
            y = [100 * q[r] for r in ratios]
        else:
            y = [100 * sens[tag]["blend"]["by_ratio"][r] / 384 for r in ratios]
        b.bar(x + (i - 1) * 0.235, y, width=0.21, label=label, color=col)
    b.set(
        ylim=(0, 117),
        yticks=[0, 20, 40, 60, 80, 100],
        xticks=x,
        xticklabels=ratios,
        ylabel="Selected as binary (%)",
        xlabel="Secondary / primary mass",
    )
    b.legend(
        loc="upper center",
        ncol=3,
        borderaxespad=0.0,
        fontsize=8.2,
        handlelength=1.0,
        columnspacing=1.0,
        handletextpad=0.45,
    )
    data = []
    for p in sorted((folder / "transfer").glob("fsed_*.csv.gz")):
        with gzip.open(p, "rt") as f:
            for row in csv.DictReader(f):
                d = float(row["log_bf_binary_over_single"])
                if row["panel"] == "single_star" and d > 0:
                    data.append((d / np.log(10), float(row["chi2_binary"])))
    x, y = np.array(data).T
    c.vlines(2, 20.09, 2750, color=MUTED, lw=1, ls="--")
    c.set_yscale("log")
    c.axhspan(9, 20.09, color="#d9f0ea")
    c.axhline(20.09, color=SEA, lw=1)
    c.scatter(x, y, s=14, alpha=0.75, color=np.where(x > 2, RUST, INK), lw=0)
    c.set(
        xlim=(-0.18, 8.25),
        ylim=(9, 2750),
        yticks=[10, 20, 50, 100, 200, 500, 1000, 2000],
        xlabel="log₁₀ (binary / single evidence)",
        ylabel="Minimum binary χ²",
    )
    c.yaxis.set_major_formatter(ScalarFormatter())
    c.minorticks_off()
    c.text(2.35, 308, f"{sum(x>2)} above 100:1", color=RUST, weight="bold")
    c.text(0.15, 12.2, "Within residual limit", color=SEA, fontsize=9)
    for ax, msg in zip(
        (a, b, c),
        (
            "14 bands, common magnitude offset removed",
            "Matched atmospheres, varying flux prior",
            "Cloudy singles fitted with clear models",
        ),
        strict=True,
    ):
        fig.text(ax.get_position().x0, 0.048, msg, color=MUTED, fontsize=9.3)
    fig.savefig(output, dpi=145, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    draw(opts.folder, opts.output)
