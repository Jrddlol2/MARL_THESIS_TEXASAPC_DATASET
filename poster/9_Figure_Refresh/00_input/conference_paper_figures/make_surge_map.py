"""make_surge_map.py -- what each surge shape does to rider arrivals, over time.

A methodology figure, not a result: it draws one example of each shape. The
parameters are still derived rather than chosen by eye --

  baseline       params.ARRIVALS_PER_MIN = 1 rider/min/stop = 10 per 10 min
  corridor-wide  arrivals x f for the whole run; f is seed 0's draw at
                 sigma_d = 3, from the same stream the runs use
  local event    passengers.LOCAL_T0 .. LOCAL_T1 at the three stops
                 local_surge_stops(0) picks, at 10 + X riders per 10 min

Styling follows the result figures (slides 11-13): black bold panel titles,
numeric axes, light grid, no colour-coded headings.

    py make_surge_map.py
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "simulator"))

import make_figures as MF  # noqa: E402
import params as P  # noqa: E402
from passengers import LOCAL_T0, LOCAL_T1, LOCAL_BLOCK, local_surge_stops  # noqa
from seeds import stream  # noqa: E402

OUT = os.path.join(MF.HERE, "results", "slides")
INK, GREY, ACCENT, C_FH = MF.INK, MF.GREY, MF.ACCENT, MF.C_FH

SEED, SD, X = 0, 3, 50
RUN_S = P.bus_depart(P.N_BUSES - 1) + 2400.0

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#C7D2DC",
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.color": "#E6EDF3",
    "grid.linewidth": 1.0,
})


def main():
    f = min(max(stream(SEED, "surge").normal(1, SD), 1.0), 10.0)
    stops = local_surge_stops(SEED)
    normal = P.ARRIVALS_PER_MIN * LOCAL_BLOCK / 60.0      # 10 riders / 10 min
    wide = normal * f                                     # whole run, every stop
    local = normal + X                                    # one hour, three stops
    end, t0, t1 = RUN_S / 60.0, LOCAL_T0 / 60.0, LOCAL_T1 / 60.0

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.9, 5.9), dpi=170, sharex=True)

    # --- corridor-wide --------------------------------------------------
    a1.plot([0, end], [wide, wide], color=MF.C_NC, linewidth=2.6,
            solid_capstyle="butt", zorder=4)
    a1.annotate("%.0f at every stop   (f = %.1f)" % (wide, f),
                xy=(end * 0.60, wide), xytext=(0, 9), textcoords="offset points",
                fontsize=13, fontweight="bold", color=INK, ha="center")
    a1.set_title("A.  CORRIDOR-WIDE SURGE", fontsize=16, fontweight="bold",
                 color=INK, loc="left", pad=14)

    # --- local event -----------------------------------------------------
    a2.plot([0, t0, t0, t1, t1, end], [normal, normal, local, local, normal, normal],
            color=MF.C_NC, linewidth=2.6, zorder=4)
    a2.annotate("%.0f at each of 3 stops   (X = %d)" % (local, X),
                xy=((t0 + t1) / 2, local), xytext=(0, 9), textcoords="offset points",
                fontsize=13, fontweight="bold", color=ACCENT, ha="center")
    a2.annotate("", xy=(t0, normal + 12), xytext=(t1, normal + 12),
                arrowprops=dict(arrowstyle="<->", color=GREY, linewidth=1.3))
    a2.text((t0 + t1) / 2, normal + 13.5, "one hour", fontsize=12, color=GREY,
            ha="center", va="bottom")
    a2.set_title("B.  LOCAL SURGE", fontsize=16, fontweight="bold",
                 color=INK, loc="left", pad=14)

    for ax in (a1, a2):
        ax.axhline(normal, color=GREY, linestyle=":", linewidth=1.6, zorder=2)
        ax.set_ylim(0, 76)
        ax.set_xlim(0, end * 1.10)
        ax.set_yticks([normal, 38, 60])
        ax.set_yticklabels(["10", "38", "60"])
        ax.tick_params(axis="y", labelsize=12.5)
        ax.set_ylabel("rider arrivals\nper 10-min headway", fontsize=12.5)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    a1.text(end * 1.02, normal + 2.0, "normal", fontsize=11.5, color=GREY,
            va="bottom", ha="left")
    a2.set_xticks([0, 20, 40, 60, 80, 100, 120, 140])
    a2.tick_params(axis="x", labelsize=12.5)
    a2.set_xlabel("time into the run (minutes)", fontsize=13.5)
    # explicit margins: tight_layout cannot see the footnote or the span arrow
    fig.subplots_adjust(left=0.125, right=0.985, top=0.925, bottom=0.115,
                        hspace=0.60)
    fig.savefig(os.path.join(OUT, "fig_surge_map.png"))
    plt.close(fig)
    print("normal %.0f / 10 min   corridor-wide %.1f (f=%.3f)   local %.0f   stops %s"
          % (normal, wide, f, local, stops))


if __name__ == "__main__":
    main()
