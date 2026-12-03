"""make_figures.py -- result figures for the demand-surge section.

Reads results/disturbance_runs.csv and results/baseline_v2_runs.csv and writes
the figures used in the MSA 3 slides. Nothing here changes the results; it only
plots what the CSVs already contain.

    py make_figures.py
"""
import csv
import os
import sys
import collections
import statistics as st

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "simulator"))
from seeds import stream  # noqa: E402

RES = os.path.join(HERE, "results")
SRC = "Source: shared test corridor, 30 seeds per controller per level."

C_NC, C_FH, C_EH = "#22306E", "#3A83BA", "#2E5D89"
ACCENT = "#D1402C"
INK = "#2C2C2C"
GREY = "#6B7280"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#C7D2DC",
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.grid": True,
    "grid.color": "#E6EDF3",
    "grid.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

GLOBALS = ["global_sd1", "global_sd2", "global_sd3"]
LOCALS = ["local_10", "local_20", "local_50"]
CTRL = ["NC", "FH", "EH"]
COLS = {"NC": C_NC, "FH": C_FH, "EH": C_EH}


def load():
    d = list(csv.DictReader(open(os.path.join(RES, "disturbance_runs.csv"))))
    b = [r for r in csv.DictReader(open(os.path.join(RES, "baseline_v2_runs.csv")))
         if r["experiment"] == "E3"]
    return d, b


def vals(rows, setting, ctrl, field):
    return [float(r[field]) for r in rows
            if r["setting"] == setting and r["controller"] == ctrl]


def source(fig, text=SRC):
    fig.text(0.012, 0.015, text, fontsize=7.5, color=GREY, ha="left")


# --------------------------------------------------------------------------
def fig_surge_factor():
    """Verification: where the clip at 1 lands, per sigma_d."""
    fig, ax = plt.subplots(figsize=(7.4, 3.0), dpi=200)
    for row, sd in enumerate((1, 2, 3)):
        fs = []
        for seed in range(30):
            f = stream(seed, "surge").normal(1, sd)
            fs.append(min(max(f, 1.0), 10.0))
        fs = np.array(fs)
        y = np.full(len(fs), 3 - row) + np.random.default_rng(0).normal(0, 0.055, len(fs))
        clipped = fs == 1.0
        ax.scatter(fs[~clipped], y[~clipped], s=26, color=C_FH,
                   edgecolor="white", linewidth=0.6, zorder=3,
                   label="surge applied" if row == 0 else None)
        ax.scatter(fs[clipped], y[clipped], s=26, color=ACCENT,
                   edgecolor="white", linewidth=0.6, zorder=3,
                   label="clipped to f = 1 (no surge)" if row == 0 else None)
        ax.text(10.35, 3 - row, f"mean {fs.mean():.2f}", va="center",
                fontsize=9, color=INK, fontweight="bold")
    ax.axvline(1.0, color=ACCENT, linestyle="--", linewidth=1.1, zorder=2)
    ax.set_yticks([3, 2, 1])
    ax.set_yticklabels(["σd = 1", "σd = 2", "σd = 3"], fontsize=10)
    ax.set_xlabel("demand factor f", fontsize=9.5)
    ax.set_xlim(0.4, 11.6)
    ax.set_ylim(0.4, 3.6)
    ax.set_title("Demand factor by level", fontsize=10.5, fontweight="bold",
                 loc="left", pad=10)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", ncol=2,
              bbox_to_anchor=(0.45, -0.22))
    ax.grid(axis="y", visible=False)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    source(fig, "Source: stream(seed, 'surge'), seeds 0-29. Identical draws for every controller.")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(RES, "fig_surge_factor.png"))
    plt.close(fig)


def _grouped(ax, rows, settings, labels, field, base, title, ylab, pct=False):
    x = np.arange(len(settings))
    w = 0.26
    for i, c in enumerate(CTRL):
        means = [st.mean(vals(rows, s, c, field)) for s in settings]
        ax.bar(x + (i - 1) * w, means, w, label=c, color=COLS[c],
               edgecolor="white", linewidth=0.8, zorder=3)
        ax.axhline(base[c], color=COLS[c], linestyle=":", linewidth=1.1, zorder=2)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel(ylab, fontsize=9.5)
    ax.set_title(title, fontsize=10.5, fontweight="bold", loc="left", pad=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", visible=False)


def fig_levels(rows, base, settings, labels, fname, head):
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.2), dpi=200)
    _grouped(axes[0], rows, settings, labels, "cv", {c: base[c][0] for c in CTRL},
             "Headway CV", "CV")
    _grouped(axes[1], rows, settings, labels, "wait_s", {c: base[c][1] for c in CTRL},
             "Waiting time", "seconds")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=9, ncol=3,
               loc="lower center", bbox_to_anchor=(0.5, 0.055))
    source(fig, SRC + "  Dotted lines are the ideal-condition baseline.")
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(os.path.join(RES, fname))
    plt.close(fig)


def fig_unfinished(rows, base_unf):
    fig, ax = plt.subplots(figsize=(7.4, 3.1), dpi=200)
    settings = GLOBALS + LOCALS
    labels = ["σd = 1", "σd = 2", "σd = 3", "X = 10", "X = 20", "X = 50"]
    means = [st.mean(vals(rows, s, "NC", "unfinished")) for s in settings]
    colors = [C_FH, C_EH, C_NC, C_FH, C_EH, C_NC]
    bars = ax.bar(range(len(settings)), means, 0.6, color=colors,
                  edgecolor="white", linewidth=0.9, zorder=3)
    for b, m in zip(bars, means):
        ax.text(b.get_x() + b.get_width() / 2, m + 40, f"{m:,.0f}",
                ha="center", fontsize=9.5, fontweight="bold", color=INK)
    ax.set_xticks(range(len(settings)))
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel("riders never picked up", fontsize=9.5)
    ax.set_ylim(0, max(means) * 1.18)
    ax.set_title("Riders left behind", fontsize=10.5, fontweight="bold",
                 loc="left", pad=10)
    ax.text(1.0, max(means) * 0.92, "corridor-wide", fontsize=9, color=GREY, ha="center")
    ax.text(4.0, max(means) * 0.92, "local event", fontsize=9, color=GREY, ha="center")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", visible=False)
    source(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(os.path.join(RES, "fig_unfinished.png"))
    plt.close(fig)


def main():
    d, b = load()
    base = {}
    for c in CTRL:
        rows = [r for r in b if r["controller"] == c]
        base[c] = (st.mean(float(r["cv"]) for r in rows),
                   st.mean(float(r["wait_s"]) for r in rows))
    base_unf = st.mean(float(r["unfinished"]) for r in b if r["controller"] == "NC")

    fig_surge_factor()
    fig_levels(d, base, GLOBALS, ["σd = 1", "σd = 2", "σd = 3"],
               "fig_global.png", "Corridor-wide surge, against the ideal baseline")
    fig_levels(d, base, LOCALS, ["X = 10", "X = 20", "X = 50"],
               "fig_local.png", "Local event surge, against the ideal baseline")
    fig_unfinished(d, base_unf)
    print("figures written to", RES)


if __name__ == "__main__":
    main()
