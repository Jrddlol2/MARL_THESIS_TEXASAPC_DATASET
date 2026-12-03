"""Conference poster charts, restyled to match the paper figures (look only; same data files as
8_Conference_Poster/02_Data_and_Figures/make_conference_figures.py). Drawn at the size they are placed on the A1
poster (mm), so the poster layout does not move. Writes out/*.svg, *.pdf, *.png.

    python make_poster_figures.py
"""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b3_figstyle as st

DATA = os.path.join(HERE, '..', '..', '8_Conference_Poster', '02_Data_and_Figures', 'data')
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
N = json.load(open(os.path.join(DATA, 'conference_numbers.json'), encoding='utf8'))
assert N['build'] == 'v3T'
S = st.use('poster')
W = 269                                    # placed width on the poster (mm), as before
SD = r'$\sigma_d$'
PLOTTED = {}


def fig(w, h):
    return plt.figure(figsize=(w / 25.4, h / 25.4))


def save(f, name):
    st.save(f, os.path.join(OUT, name), kinds=('svg', 'pdf', 'png'), dpi=200); plt.close(f)


# ------------------------------------------------------------------ method diagram: plain block diagram (paper style)
def m_workflow(w=W, h=106):
    """Square boxes, thin black lines, one font: disturbances -> corridor -> measures, with the holding rule as a loop."""
    f = fig(w, h); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis('off')
    LW, FS, TS, STEP = S['frame'] * 1.25, 20, 22, 8.6        # STEP: one text line (mm), the same in every box

    def box(x0, y0, x1, y1, title, lines):
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc=st.WHITE, ec=st.INK, lw=LW))
        cx = (x0 + x1) / 2
        ax.text(cx, y1 - 4.5, title, ha='center', va='top', fontsize=TS, fontweight='bold')
        for i, s in enumerate(lines):                        # one text call per line, so spacing is identical
            ax.text(cx, y1 - 18 - i * STEP, s, ha='center', va='baseline', fontsize=FS)

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=20, lw=LW, color=st.INK, shrinkA=0, shrinkB=0))

    top = h - 1.5; bot = top - 18 - 3 * STEP - 7                # fits title + 4 lines
    box(1, bot, 84, top, 'Disturbances', ['Demand surge', 'Weather slowdown', 'Bus breakdown', 'alone or all three'])
    box(100, bot, 169, top, 'SUMO corridor [3]', ['20 stops, 10 buses', '10-min headway', '55 seats per bus', ''])
    box(185, bot, 268, top, 'Measures', ['Headway CV', 'Waiting time', 'Trip time', 'Unfinished trips'])
    hb = 25
    box(100, 2, 169, 2 + hb, 'Holding rule', ['NC, FH or EH'])
    ym = (top + bot) / 2
    arrow((84, ym), (100, ym)); arrow((169, ym), (185, ym))
    arrow((122, bot), (122, 2 + hb)); arrow((147, 2 + hb), (147, bot))
    yl = (bot + 2 + hb) / 2
    ax.text(119, yl, 'gaps', ha='right', va='center', fontsize=FS)
    ax.text(150, yl, 'hold ≤ 2 min', ha='left', va='center', fontsize=FS)
    ax.text(1, 14.5, '30 seeds; every rule sees the', ha='left', va='baseline', fontsize=FS)
    ax.text(1, 14.5 - STEP, 'same riders and disturbances', ha='left', va='baseline', fontsize=FS)
    ax.text(268, 14.5, 'Paired Wilcoxon tests (Holm)', ha='right', va='baseline', fontsize=FS)
    ax.text(268, 14.5 - STEP, '95% intervals', ha='right', va='baseline', fontsize=FS)
    save(f, 'M_workflow')


# ------------------------------------------------------------------ Panel B: cut in CV against NC
def r_advantage(w=W, h=100):
    d = pd.read_csv(os.path.join(DATA, 'fig_b_advantage.csv')); cases = list(dict.fromkeys(d.case))
    XL = {'base': 'Ideal\nday', 'w250': '25%\nslowdown', 'B1': '1 bus\nremoved', 'B3': '3 buses\nremoved',
          'moderate': 'All three\nmoderate', 'severe': 'All three\nsevere'}
    f = fig(w, h); ax = f.add_axes([.12, 27 / h, .865, (h - 27 - 6) / h])
    PLOTTED['R_advantage'] = {}
    for c, dx in (('FH', -.14), ('EH', .14)):
        r = d[d.rule == c].set_index('case').loc[cases]
        PLOTTED['R_advantage'][c] = [round(v, 1) for v in r.cut_pct]
        st.point(ax, np.arange(len(cases)) + dx, r.cut_pct.tolist(), c, S, lo=r.lo.tolist(), hi=r.hi.tolist(), ls='none', label=c, zorder=3)
    ax.set_xticks(range(len(cases)), [XL[s] for s in cases], fontsize=S['tick'], linespacing=1.05)
    ax.set_xlim(-.5, len(cases) - .5); ax.set_ylim(0, 60); ax.set_yticks([0, 20, 40, 60])
    ax.set_ylabel('Cut in headway CV\nvs No Control (%)', fontsize=22)
    ax.legend(loc='upper right', ncol=2, fontsize=S['label'])
    save(f, 'R_advantage')


# ------------------------------------------------------------------ Panel C: surged runs only
def r_surge(w=W, h=100):
    d = pd.read_csv(os.path.join(DATA, 'fig_c_surge.csv')); x = np.arange(3)
    PLOTTED['R_surge'] = dict(cv_no_surge=[round(v, 3) for v in d.cv_no_surge], cv_surged=[round(v, 3) for v in d.cv_surged],
                              unfinished_surged=[round(v) for v in d.unfinished_surged])
    f = fig(w, h); a = f.add_axes([.125, 34 / h, .34, (h - 34 - 6) / h]); b = f.add_axes([.645, 34 / h, .34, (h - 34 - 6) / h])
    for i in x:
        a.plot([i, i], [d.cv_surged[i], d.cv_no_surge[i]], color=st.INK, lw=S['ref'], zorder=1)
    st.point(a, x, d.cv_no_surge.tolist(), 'NC', S, filled=False, ls='none', zorder=3)
    st.point(a, x, d.cv_surged.tolist(), 'NC', S, ls='none', zorder=3, colour=st.SURGE)
    a.set_ylim(0, .25); a.set_yticks([0, .1, .2]); a.set_ylabel('Headway CV', fontsize=22)
    # share of trips unfinished (pooled over the 15 surged runs), as the poster text and the paper's Fig. 3(b)
    R = pd.read_csv(os.path.join(HERE, '..', '00_input', 'runs', 'all_runs.csv')); R = R[(R.experiment == 'E3') & (R.controller == 'NC')]
    share = [100 * g.unfinished.sum() / g.n_riders.sum() for g in (R[(R.setting == f'global_sd{k}') & (R.surge_factor > 1)] for k in (1, 2, 3))]
    PLOTTED['R_surge']['share_surged'] = [round(v, 1) for v in share]
    st.point(b, x, share, 'NC', S, ls='-', lw=S['line'], zorder=3, colour=st.SURGE)
    b.set_ylim(0, 80); b.set_yticks([0, 20, 40, 60, 80])
    b.set_ylabel('Trips\nunfinished (%)', fontsize=22)
    for ax in (a, b):
        ax.set_xticks(x, [f'{SD} = {k}' for k in (1, 2, 3)]); ax.set_xlim(-.5, 2.5)
    h_ = [Line2D([], [], ls='none', marker='s', ms=S['ms'], mfc='white', mec=st.NC, mew=S['line'] * .8, label='Same seeds, no surge'),
          Line2D([], [], ls='none', marker='s', ms=S['ms'], color=st.SURGE, label='Surge applied')]
    f.legend(handles=h_, loc='lower center', ncol=2, fontsize=S['tick'], bbox_to_anchor=(.5, 0))
    save(f, 'R_surge')


# ------------------------------------------------------------------ Panel D: gap around the removed bus
def r_breakdown(w=W, h=100):
    d = pd.read_csv(os.path.join(DATA, 'fig_d_breakdown_gap.csv')); stop = d.stop_index + 1
    PLOTTED['R_breakdown'] = dict(NC_end=round(d.NC_gap_s.iloc[-1] / 60, 1), EH_end=round(d.EH_gap_s.iloc[-1] / 60, 1))
    f = fig(w, h); ax = f.add_axes([.105, 24 / h, .875, (h - 24 - 6) / h])
    st.point(ax, stop, (d.NC_gap_s / 60).tolist(), 'NC', S, ls='-', lw=S['line'], label='No Control (NC)', zorder=3)
    st.point(ax, stop, (d.EH_gap_s / 60).tolist(), 'EH', S, ls='-', lw=S['line'], label='Even Headway (EH)', zorder=4)
    st.ref_line(ax, 20, S, label='Planned gap, one bus missing')
    ax.set_xlim(5.5, 20.5); ax.set_ylim(18, 26.5); ax.set_xticks([6, 10, 15, 20]); ax.set_yticks([18, 20, 22, 24, 26])
    ax.set_xlabel('Stop (bus removed at stop 6)', fontsize=22); ax.set_ylabel('Gap around\nremoved bus (min)', fontsize=22)
    ax.legend(loc='upper left', fontsize=S['tick'])
    save(f, 'R_breakdown')


if __name__ == '__main__':
    for g in (m_workflow, r_advantage, r_surge, r_breakdown):
        g()
    json.dump(PLOTTED, open(os.path.join(OUT, 'plotted_values.json'), 'w'), indent=1)
    print(json.dumps(PLOTTED))
