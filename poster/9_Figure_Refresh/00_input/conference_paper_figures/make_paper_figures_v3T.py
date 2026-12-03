"""make_paper_figures_v3T.py -- conference-paper figures from Jared's v3T re-run.

Source: poster/2026-12-01_draft/01_Research_Audit/rerun_v3/{means,degradation,
surge_split}.csv on jared/poster-draft-2026-12-01. Build v3T = dwell fix plus
the re-measured travel-time table, chosen by the group on 2 December 2026.

Addresses the QA points on the old figures: no lines joining separate cases,
value axes start at zero, and fewer settings per axis.

    py make_paper_figures_v3T.py
"""
import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "rerun_v3")
OUT = os.path.join(HERE, "results", "paper_v3T")
os.makedirs(OUT, exist_ok=True)
BUILD = "v3T"

INK, GREY = "#1F2933", "#5C6B7A"
COLS = {"NC": "#0072B2", "FH": "#E69F00", "EH": "#009E73"}
MARK = {"NC": "o", "FH": "s", "EH": "^"}
CTRL = ["NC", "FH", "EH"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "axes.edgecolor": "#C7D2DC",
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.color": "#E6EDF3",
    "grid.linewidth": 0.7,
})


def load(name):
    return list(csv.DictReader(open(os.path.join(SRC, name))))


MEANS = [r for r in load("means.csv") if r["build"] == BUILD]
DEGR = [r for r in load("degradation.csv") if r["build"] == BUILD]
SPLIT = [r for r in load("surge_split.csv") if r["build"] == BUILD]


def mean(setting, metric, ctrl="NC"):
    for r in MEANS:
        if r["setting"] == setting and r["metric"] == metric:
            return float(r[ctrl])
    raise KeyError((setting, metric))


def ratio(setting, metric, ctrl):
    for r in DEGR:
        if (r["setting"] == setting and r["metric"] == metric
                and r["controller"] == ctrl):
            return float(r["ratio"]), float(r["lo"]), float(r["hi"])
    raise KeyError((setting, metric, ctrl))


# ---------------------------------------------------------------- figure 2
def fig_surge():
    """Headway CV and incomplete trips under no control, by surge setting."""
    settings = ["global_sd1", "global_sd2", "global_sd3",
                "local_10", "local_20", "local_50"]
    labels = ["$\\sigma_d$=1", "$\\sigma_d$=2", "$\\sigma_d$=3",
              "X=10", "X=20", "X=50"]
    cv = [mean(s, "cv") for s in settings]
    unf = [mean(s, "unfinished") for s in settings]
    base_cv = mean("base", "cv")
    x = np.arange(len(settings))

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.4, 3.5), dpi=400, sharex=True)

    a1.bar(x, cv, 0.62, color=COLS["NC"], edgecolor="white", linewidth=0.7,
           zorder=3)
    a1.axhline(base_cv, color=GREY, linestyle="--", linewidth=1.1, zorder=4)
    a1.text(5.42, base_cv + 0.004, "undisturbed %.3f" % base_cv, fontsize=7.5,
            color=GREY, ha="right", va="bottom")
    for i, v in zip(x, cv):
        a1.text(i, v + 0.005, "%.3f" % v, ha="center", fontsize=7.5,
                fontweight="bold", color=INK)
    a1.set_ylabel("headway CV")
    a1.set_ylim(0, max(max(cv), base_cv) * 1.32)
    a1.set_title("(a)  Headway CV, no control", loc="left", fontweight="bold")

    a2.bar(x, unf, 0.62, color="#44505E", edgecolor="white", linewidth=0.7,
           zorder=3)
    for i, v in zip(x, unf):
        a2.text(i, v + max(unf) * 0.03, "{:,.0f}".format(v), ha="center",
                fontsize=7.5, fontweight="bold", color=INK)
    a2.set_ylabel("incomplete trips")
    a2.set_ylim(0, max(unf) * 1.22)
    a2.set_title("(b)  Incomplete passenger trips", loc="left",
                 fontweight="bold")
    a2.set_xticks(x)
    a2.set_xticklabels(labels)
    a2.set_xlabel("corridor-wide surge          local event")

    for ax in (a1, a2):
        ax.axvline(2.5, color="#C7D2DC", linewidth=1.0, zorder=1)
        ax.grid(axis="x", visible=False)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout(pad=0.4)
    fig.savefig(os.path.join(OUT, "fig_surge_v3T.png"))
    plt.close(fig)
    print("fig_surge_v3T   baseline %.3f   cv %s" % (base_cv, [round(v, 3) for v in cv]))


# ---------------------------------------------------------------- figure 3
def fig_split():
    """The surged runs only, against the same seeds' undisturbed result."""
    rows = sorted(SPLIT, key=lambda r: r["setting"])
    labels = ["$\\sigma_d$=1", "$\\sigma_d$=2", "$\\sigma_d$=3"]
    ideal = float(rows[0]["ideal_same_seeds"])
    surged = [float(r["surged_cv"]) for r in rows]
    below = [int(r["below_ideal"]) for r in rows]
    p = [float(r["p_holm"]) for r in rows]
    x = np.arange(len(rows))
    w = 0.36

    fig, ax = plt.subplots(figsize=(3.4, 2.1), dpi=400)
    ax.bar(x - w / 2, [ideal] * len(x), w, color="#B9C6D2", edgecolor="white",
           linewidth=0.7, label="same seeds, no surge", zorder=3)
    ax.bar(x + w / 2, surged, w, color=COLS["NC"], edgecolor="white",
           linewidth=0.7, label="surge applied", zorder=3)
    for i, v in enumerate(surged):
        ax.text(i + w / 2, v + 0.004, "%.3f" % v, ha="center", fontsize=7.5,
                fontweight="bold", color=INK)
    ax.set_xticks(x)
    # count and p-value ride in the tick label, clear of the bars
    ax.set_xticklabels(["%s\n%d/15 lower\np = %.3f" % (l, b, pp)
                        for l, b, pp in zip(labels, below, p)], fontsize=7.5)
    ax.set_ylabel("headway CV")
    ax.set_ylim(0, ideal * 1.55)
    ax.set_title("Surged runs only, no control", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="upper right", ncol=1)
    ax.grid(axis="x", visible=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout(pad=0.4)
    fig.subplots_adjust(bottom=0.30)
    fig.savefig(os.path.join(OUT, "fig_surge_split_v3T.png"))
    plt.close(fig)
    print("fig_surge_split_v3T  ideal %.3f  surged %s" % (ideal, [round(v, 3) for v in surged]))


# ---------------------------------------------------------------- figure 4
def fig_degradation():
    """Waiting-time degradation per controller, a few representative cases."""
    settings = ["global_sd3", "local_50", "w250", "B1", "B3", "severe"]
    labels = ["surge\n$\\sigma_d$=3", "local\nX=50", "weather\n25%",
              "1 bus\ndown", "3 buses\ndown", "all three\nsevere"]
    x = np.arange(len(settings))
    w = 0.26

    fig, ax = plt.subplots(figsize=(3.4, 2.3), dpi=400)
    for i, c in enumerate(CTRL):
        vals = [ratio(s, "wait_s", c) for s in settings]
        r = [v[0] for v in vals]
        err = [[v[0] - v[1] for v in vals], [v[2] - v[0] for v in vals]]
        ax.bar(x + (i - 1) * w, r, w, yerr=err, capsize=1.6, color=COLS[c],
               edgecolor="white", linewidth=0.6, label=c, zorder=3,
               error_kw={"linewidth": 0.7, "ecolor": "#44505E"})
    ax.axhline(1.0, color=GREY, linestyle="--", linewidth=1.1, zorder=4)
    ax.text(-0.48, 1.14, "no change", fontsize=7.5, color=GREY, ha="left")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylabel("waiting time / undisturbed")
    ax.set_ylim(0, 5.2)
    ax.set_title("Waiting time vs undisturbed day",
                 loc="left", fontweight="bold", fontsize=9)
    ax.legend(frameon=False, ncol=3, loc="upper center", fontsize=8)
    ax.grid(axis="x", visible=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout(pad=0.4)
    fig.savefig(os.path.join(OUT, "fig_degradation_v3T.png"))
    plt.close(fig)
    print("fig_degradation_v3T  severe NC x%.2f" % ratio("severe", "wait_s", "NC")[0])


if __name__ == "__main__":
    fig_surge()
    fig_split()
    fig_degradation()
    print("written to", OUT)
