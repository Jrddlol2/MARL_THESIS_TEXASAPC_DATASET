"""Conference paper Figs. 1-5, restyled (look only; the data are the same as the group's make_paper_figures_v3T.py
and make_surge_map.py). Reads ../00_input/conference_paper_figures/{rerun_v3, simulator}. Writes out/*.pdf and *.png
at the printed size, 3.35 in wide (IEEE single column).

    python make_paper_figures.py
"""
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b3_figstyle as st

IN = os.path.join(HERE, '..', '00_input', 'conference_paper_figures')
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
BUILD = 'v3T'
S = st.use('paper')
W = st.PAPER_WIDTH_IN


def load(name):
    return [r for r in csv.DictReader(open(os.path.join(IN, 'rerun_v3', name))) if r['build'] == BUILD]


MEANS, DEGR, SPLIT = load('means.csv'), load('degradation.csv'), load('surge_split.csv')
assert MEANS and DEGR and SPLIT, 'no v3T rows'


def mean(setting, metric, ctrl='NC'):
    return next(float(r[ctrl]) for r in MEANS if r['setting'] == setting and r['metric'] == metric)


def ratio(setting, metric, ctrl):
    r = next(r for r in DEGR if r['setting'] == setting and r['metric'] == metric and r['controller'] == ctrl)
    return float(r['ratio']), float(r['lo']), float(r['hi'])


SD = r'$\sigma_d$'
PLOTTED = {}   # every plotted value, checked by check_figures.py against the old figures' numbers


# ------------------------------------------------------------------ Fig. 1: the two surge shapes (method)
def fig1():
    sys.path.insert(0, os.path.join(IN, 'simulator'))
    import params as P
    from passengers import LOCAL_T0, LOCAL_T1, LOCAL_BLOCK
    from seeds import stream
    f = min(max(stream(0, 'surge').normal(1, 3), 1.0), 10.0)          # seed 0, sigma_d = 3 (as make_surge_map.py)
    normal = P.ARRIVALS_PER_MIN * LOCAL_BLOCK / 60.0
    wide, local = normal * f, normal + 50
    end, t0, t1 = (P.bus_depart(P.N_BUSES - 1) + 2400.0) / 60.0, LOCAL_T0 / 60.0, LOCAL_T1 / 60.0
    PLOTTED['fig1'] = dict(f=round(f, 3), normal=normal, wide=round(wide, 1), local=local, t0=t0, t1=t1, end=end)

    # one panel, three lines: simpler than two panels; the values go in the caption
    fig, ax = plt.subplots(figsize=(W, 1.75))
    ax.plot([0, end], [wide, wide], color=st.NC, lw=S['line'], label='Corridor-wide surge')
    ax.plot([0, t0, t0, t1, t1, end], [normal, normal, local, local, normal, normal], color=st.NC, lw=S['line'],
            ls=(0, (4, 2)), label='Local event (3 stops)')
    ax.plot([0, end], [normal, normal], color=st.LIGHT, lw=S['line'] * 1.6, label='Normal demand', zorder=1)
    ax.set_xlim(0, end); ax.set_xticks(range(0, 141, 20)); ax.set_xlabel('Time (min)')
    ax.set_ylim(0, 100); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_ylabel('Arrivals per stop\n(riders/10 min)')
    ax.legend(loc='upper left', handlelength=2.2, handletextpad=0.5, labelspacing=0.25)
    fig.subplots_adjust(left=0.15, right=0.975, top=0.97, bottom=0.21)
    st.save(fig, os.path.join(OUT, 'fig1_surge_shapes'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


# ------------------------------------------------------------------ Fig. 2: NC under surge levels
def fig2():
    fam = (('global_sd1', 'global_sd2', 'global_sd3'), ('local_10', 'local_20', 'local_50'))
    xs = ((0, 1, 2), (3.6, 4.6, 5.6))
    lab = [f'{SD} = 1', f'{SD} = 2', f'{SD} = 3', '$X$ = 10', '$X$ = 20', '$X$ = 50']
    base = mean('base', 'cv')
    cv = [[mean(s, 'cv') for s in g] for g in fam]
    unf = [[mean(s, 'unfinished') for s in g] for g in fam]          # mean over all 30 runs, as in the current paper
    PLOTTED['fig2'] = dict(base_cv=round(base, 3), cv=[round(v, 3) for g in cv for v in g], unfinished=[round(v) for g in unf for v in g])

    fig, (a, b) = plt.subplots(2, 1, figsize=(W, 2.75), sharex=True)
    for x, y in zip(xs, cv):
        st.point(a, x, y, 'NC', S, ls='-', lw=S['line'], zorder=3)
    st.ref_line(a, base, S, label='Undisturbed')
    a.legend(loc='lower right', handlelength=2.2)
    a.set_ylim(0, 0.24); a.set_yticks([0, 0.05, 0.10, 0.15, 0.20]); a.set_ylabel('Headway CV')
    for x, y in zip(xs, unf):
        st.point(b, x, y, 'NC', S, ls='-', lw=S['line'], zorder=3)
    b.set_ylim(0, 3000); b.set_yticks([0, 1000, 2000, 3000]); b.set_yticklabels(['0', '1,000', '2,000', '3,000'])
    b.set_ylabel('Incomplete trips\nper run')
    b.set_xticks([v for g in xs for v in g]); b.set_xticklabels(lab); b.set_xlim(-0.5, 6.1)
    b.text(1, -0.19, 'Corridor-wide surge', transform=b.get_xaxis_transform(), ha='center', va='top', fontsize=S['label'])
    b.text(4.6, -0.19, 'Local event', transform=b.get_xaxis_transform(), ha='center', va='top', fontsize=S['label'])
    st.panel(a, 'a', S); st.panel(b, 'b', S)
    fig.align_ylabels((a, b))
    fig.subplots_adjust(left=0.19, right=0.985, top=0.98, bottom=0.15, hspace=0.10)
    st.save(fig, os.path.join(OUT, 'fig2_surge_nc'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


# ------------------------------------------------------------------ Fig. 3: surged runs vs same seeds
def fig3():
    rows = sorted(SPLIT, key=lambda r: r['setting'])
    ideal = [float(r['ideal_same_seeds']) for r in rows]
    surged = [float(r['surged_cv']) for r in rows]
    PLOTTED['fig3'] = dict(ideal=[round(v, 3) for v in ideal], surged=[round(v, 3) for v in surged],
                           below=[int(r['below_ideal']) for r in rows], p_holm=[round(float(r['p_holm']), 3) for r in rows])
    x = np.arange(3)
    fig, ax = plt.subplots(figsize=(W, 1.85))
    for i in x:
        ax.plot([i, i], [surged[i], ideal[i]], color=st.LIGHT, lw=S['line'], zorder=1)
    st.point(ax, x, ideal, 'NC', S, filled=False, ls='none', zorder=3)
    st.point(ax, x, surged, 'NC', S, ls='none', zorder=3)
    ax.set_xticks(x); ax.set_xticklabels([f'{SD} = {k}' for k in (1, 2, 3)]); ax.set_xlim(-0.5, 2.5)
    ax.set_xlabel('Corridor-wide surge level'); ax.set_ylabel('Headway CV')
    ax.set_ylim(0, 0.25); ax.set_yticks([0, 0.05, 0.10, 0.15, 0.20, 0.25])
    h = [Line2D([], [], ls='none', marker='s', ms=S['ms'], mfc='white', mec=st.NC, mew=S['line'] * 0.8, label='Same seeds, no surge'),
         Line2D([], [], ls='none', marker='s', ms=S['ms'], color=st.NC, label='Surge applied')]
    ax.legend(handles=h, loc='lower center', ncol=2, fontsize=S['tick'])
    fig.subplots_adjust(left=0.17, right=0.985, top=0.96, bottom=0.22)
    st.save(fig, os.path.join(OUT, 'fig3_surged_runs'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


# ------------------------------------------------------------------ Fig. 4: trajectories of the clean breakdown run
def fig4():
    """Time-space diagram (as the paper's Fig. 4): bus b4 is withdrawn at stop 6; b3 (ahead) and b5 (behind) bracket the gap."""
    import pandas as pd
    T = pd.read_csv(os.path.join(HERE, '..', '00_input', 'timespace', 'timespace_clean_probe_v3T.csv'))
    gone, ahead, behind = 'b4', 'b3', 'b5'
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.35), sharey=True)
    PLOTTED['fig4'] = {}
    for ax, ctrl, k, name in ((axes[0], 'NC', 'a', 'No control'), (axes[1], 'EH', 'b', 'Even headway')):
        R = T[T.controller == ctrl]

        def path(bus):
            b = R[R.bus_id == bus].sort_values('stop_index')
            t, y = [], []
            for _, r in b.iterrows():
                t.append(r.arrival_s / 60); y.append(r.stop_index + 1)
                if r.departure_s == r.departure_s:            # not NaN: the bus left the stop
                    t.append(r.departure_s / 60); y.append(r.stop_index + 1)
            return np.array(t), np.array(y)
        for bus in sorted(R.bus_id.unique()):
            if bus not in (gone, ahead, behind):
                t, y = path(bus); ax.plot(t, y, color=st.LIGHT, lw=S['line'] * 0.7, zorder=1)
        ta, ya = path(ahead); tb, yb = path(behind)
        c = st.COL[ctrl]                                      # the rule's colour, as in every other figure
        ax.fill_betweenx(ya, ta, np.interp(ya, yb, tb), color=c, alpha=0.15, lw=0, zorder=0)
        ax.plot(ta, ya, color=c, lw=S['line'] * 1.2, zorder=3)
        ax.plot(tb, yb, color=c, lw=S['line'] * 1.2, zorder=3)
        tg, yg = path(gone)
        ax.plot(tg, yg, color=st.INK, lw=S['line'], ls=(0, (2, 1.5)), zorder=3)
        ax.plot(tg[-1], yg[-1], 'x', color=st.INK, ms=S['ms'] * 1.3, mew=S['line'], zorder=4)
        g = R[R.bus_id == behind].set_index('stop_index').arrival_s - R[R.bus_id == ahead].set_index('stop_index').arrival_s
        PLOTTED['fig4'][ctrl] = dict(gap_after=round(float(g.loc[6])), gap_end=round(float(g.loc[19])))
        ax.set_xlim(0, 145); ax.set_xticks([0, 50, 100]); ax.set_ylim(0.5, 21.5); ax.set_yticks([1, 5, 10, 15, 20])
        ax.set_xlabel('Time (min)')
        ax.text(0.0, 1.02, f'({k}) {name}', transform=ax.transAxes, ha='left', va='bottom', fontsize=S['panel'])
    axes[0].set_ylabel('Stop')
    h = [Line2D([], [], color=st.NC, lw=S['line'] * 1.2, label='Gap, No Control (NC)'),
         Line2D([], [], color=st.EH, lw=S['line'] * 1.2, label='Gap, Even Headway (EH)'),
         Line2D([], [], color=st.INK, lw=S['line'], ls=(0, (2, 1.5)), marker='x', ms=S['ms'] * 1.3, mew=S['line'], markevery=[1],
                label='Withdrawn bus'),
         Line2D([], [], color=st.LIGHT, lw=S['line'] * 0.7, label='Other buses')]
    fig.legend(handles=h, loc='lower center', ncol=2, handlelength=1.8, columnspacing=1.5, labelspacing=0.3,
               bbox_to_anchor=(0.54, 0))
    fig.subplots_adjust(left=0.11, right=0.985, top=0.91, bottom=0.31, wspace=0.08)
    st.save(fig, os.path.join(OUT, 'fig4_breakdown_trajectories'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


# ------------------------------------------------------------------ Fig. 5: waiting time vs undisturbed day
def fig5():
    settings = ['global_sd3', 'local_50', 'w250', 'B1', 'B3', 'severe']
    lab = [f'Surge\n{SD} = 3', 'Local\n$X$ = 50', 'Weather\n25%', '1 bus\nremoved', '3 buses\nremoved', 'All three\nsevere']
    x = np.arange(len(settings))
    fig, ax = plt.subplots(figsize=(W, 2.3))
    PLOTTED['fig5'] = {}
    for k, c in enumerate(st.ORDER):
        v = [ratio(s, 'wait_s', c) for s in settings]
        PLOTTED['fig5'][c] = [tuple(round(t, 2) for t in r) for r in v]
        st.point(ax, x + (k - 1) * 0.22, [r[0] for r in v], c, S, lo=[r[1] for r in v], hi=[r[2] for r in v],
                 ls='none', label=c, zorder=3)
    st.ref_line(ax, 1.0, S, label='Undisturbed')
    ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=S['tick']); ax.set_xlim(-0.5, 5.5)
    ax.set_ylim(0, 6); ax.set_yticks(range(7)); ax.set_ylabel('Waiting time ratio\n(disturbed / undisturbed)')
    hd, lb = ax.get_legend_handles_labels()
    ax.legend(hd[1:] + hd[:1], lb[1:] + lb[:1], loc='upper center', ncol=4, fontsize=S['tick'], bbox_to_anchor=(0.5, 1.0))
    fig.subplots_adjust(left=0.17, right=0.985, top=0.97, bottom=0.16)
    st.save(fig, os.path.join(OUT, 'fig5_waiting_ratio'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


if __name__ == '__main__':
    for g in (fig1, fig2, fig3, fig4, fig5):
        g()
    import json
    json.dump(PLOTTED, open(os.path.join(OUT, 'plotted_values.json'), 'w'), indent=1)
    print(json.dumps(PLOTTED, indent=1))
