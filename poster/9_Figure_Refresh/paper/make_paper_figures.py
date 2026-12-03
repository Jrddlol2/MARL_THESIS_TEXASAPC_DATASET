"""Conference paper Figs. 1-5 (restructured 3 Dec 2026, see README). Data: v3T all_runs.csv, the group's rerun_v3
tables, the poster's fig_b_advantage.csv and the breakdown time-space trace, all copied into ../00_input. Writes out/*.pdf and *.png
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
    # normal level drawn only where the local event lifts the dashed line off it (elsewhere the dashed line IS normal)
    ax.plot([t0, t1], [normal, normal], color=st.INK, lw=S['ref'], ls=(0, (1, 1.5)), label='Normal demand', zorder=1)
    ax.set_xlim(0, end); ax.set_xticks(range(0, 141, 20)); ax.set_xlabel('Time (min)')
    ax.set_ylim(0, 100); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_ylabel('Arrivals per stop\n(riders/10 min)')
    ax.legend(loc='upper left', handlelength=2.2, handletextpad=0.5, labelspacing=0.25)
    fig.subplots_adjust(left=0.15, right=0.975, top=0.97, bottom=0.21)
    st.save(fig, os.path.join(OUT, 'fig1_surge_shapes'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


# ------------------------------------------------------------------ Fig. 2: the headline -- holding's advantage by condition
def fig2():
    """Cut in headway CV against no control (FH, EH), 95% seed bootstrap; same numbers as poster Panel B."""
    import pandas as pd
    d = pd.read_csv(os.path.join(HERE, '..', '00_input', 'conference_data', 'fig_b_advantage.csv'))
    cases = list(dict.fromkeys(d.case))
    XL = {'base': 'Ideal\nday', 'w250': 'Weather\n25%', 'B1': '1 bus\nremoved', 'B3': '3 buses\nremoved',
          'moderate': 'All three\nmoderate', 'severe': 'All three\nsevere'}
    fig, ax = plt.subplots(figsize=(W, 1.95))
    PLOTTED['fig2'] = {}
    for c, dx in (('FH', -0.13), ('EH', 0.13)):
        r = d[d.rule == c].set_index('case').loc[cases]
        PLOTTED['fig2'][c] = [round(v, 1) for v in r.cut_pct]
        st.point(ax, np.arange(len(cases)) + dx, r.cut_pct.tolist(), c, S, lo=r.lo.tolist(), hi=r.hi.tolist(), ls='none',
                 label=st.NAME[c], zorder=3)
    ax.set_xticks(range(len(cases))); ax.set_xticklabels([XL[c] for c in cases]); ax.set_xlim(-0.5, len(cases) - 0.5)
    ax.set_ylim(0, 60); ax.set_yticks([0, 20, 40, 60]); ax.set_ylabel('Cut in headway CV\nvs no control (%)')
    ax.legend(loc='upper right')
    fig.subplots_adjust(left=0.16, right=0.985, top=0.97, bottom=0.20)
    st.save(fig, os.path.join(OUT, 'fig2_cv_cut'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


# ------------------------------------------------------------------ Fig. 3: surged runs only, paired with the same seeds
def surged_runs():
    """NC runs that actually received a corridor-wide surge (f > 1), with the same seeds on the undisturbed day."""
    import pandas as pd
    R = pd.read_csv(os.path.join(HERE, '..', '00_input', 'runs', 'all_runs.csv'))
    R = R[(R.experiment == 'E3') & (R.controller == 'NC')]
    base = R[R.setting == 'base'].set_index('seed')
    out = []
    for k in (1, 2, 3):
        x = R[(R.setting == f'global_sd{k}') & (R.surge_factor > 1)].set_index('seed').sort_index()
        out.append((x, base.loc[x.index]))
    return out


def fig3():
    """Per level, the same 15 seeds without (open) and with (filled) the surge, side by side as in Figs. 2 and 5; bars are 95% percentile bootstrap intervals over seeds (10,000 resamples, generator seed 0)."""
    runs = surged_runs()
    rng = np.random.default_rng(0)
    def ci(f, *cols):
        i = rng.integers(0, len(cols[0]), (10000, len(cols[0]))); return np.percentile(f(*(c[i] for c in cols)), [2.5, 97.5])
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.95))
    P = PLOTTED['fig3'] = dict(ideal=[], surged=[], below=[], share_surged=[], share_ideal=[])
    for i, (x, b0) in enumerate(runs):
        m0, m1 = b0.cv.mean(), x.cv.mean()
        lo0, hi0 = ci(lambda v: v.mean(1), b0.cv.values); lo1, hi1 = ci(lambda v: v.mean(1), x.cv.values)
        st.point(a, [i - 0.14], [m0], 'NC', S, lo=[lo0], hi=[hi0], filled=False, ls='none', zorder=3)
        st.point(a, [i + 0.14], [m1], 'NC', S, lo=[lo1], hi=[hi1], ls='none', zorder=3, colour=st.SURGE)
        sh = 100 * x.unfinished.sum() / x.n_riders.sum()
        slo, shi = ci(lambda u, n: 100 * u.sum(1) / n.sum(1), x.unfinished.values, x.n_riders.values)
        st.point(b, [i], [sh], 'NC', S, lo=[slo], hi=[shi], ls='none', zorder=3, colour=st.SURGE)
        P['ideal'].append(round(m0, 3)); P['surged'].append(round(m1, 3)); P['below'].append(int((x.cv < b0.cv).sum()))
        P['share_surged'].append(round(sh, 1)); P['share_ideal'].append(round(100 * b0.unfinished.sum() / b0.n_riders.sum(), 3))  # caption only, not drawn
    b.plot([0, 1, 2], P['share_surged'], color=st.SURGE, lw=S['line'], zorder=2)
    a.set_ylim(0, 0.25); a.set_yticks([0, 0.05, 0.10, 0.15, 0.20, 0.25]); a.set_ylabel('Headway CV\n(lower = more even)')
    b.set_ylim(0, 80); b.set_yticks([0, 20, 40, 60, 80]); b.set_ylabel('Incomplete trips (%)')
    for ax, k in ((a, 'a'), (b, 'b')):
        ax.set_xticks([0, 1, 2]); ax.set_xticklabels([f'{SD} = {v}' for v in (1, 2, 3)]); ax.set_xlim(-0.5, 2.5)
        ax.text(0.0, 1.02, f'({k})', transform=ax.transAxes, ha='left', va='bottom', fontsize=S['panel'])
    h = [Line2D([], [], ls='none', marker='s', ms=S['ms'], mfc='white', mec=st.NC, mew=S['line'] * 0.8, label='Same seeds, no surge'),
         Line2D([], [], ls='none', marker='s', ms=S['ms'], color=st.SURGE, label='Surge applied')]
    fig.legend(handles=h, loc='lower center', ncol=2, columnspacing=1.5, bbox_to_anchor=(0.55, 0))
    fig.subplots_adjust(left=0.15, right=0.985, top=0.90, bottom=0.24, wspace=0.45)
    st.save(fig, os.path.join(OUT, 'fig3_surge'), kinds=('pdf', 'png', 'svg')); plt.close(fig)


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


def surged_ratio(ctrl):
    """Waiting-time ratio at sigma_d = 3 over the 15 surged runs only, against the same seeds undisturbed;
    95% percentile bootstrap over seeds (10,000 resamples, generator seed 0), the method of degradation.csv."""
    import pandas as pd
    R = pd.read_csv(os.path.join(HERE, '..', '00_input', 'runs', 'all_runs.csv')); R = R[R.experiment == 'E3']
    seeds = R[(R.setting == 'global_sd3') & (R.controller == 'NC') & (R.surge_factor > 1)].seed
    get = lambda s: R[(R.setting == s) & (R.controller == ctrl) & R.seed.isin(seeds)].sort_values('seed').wait_s.values
    b0, w = get('base'), get('global_sd3')
    i = np.random.default_rng(0).integers(0, len(b0), (10000, len(b0)))
    lo, hi = np.percentile(w[i].mean(1) / b0[i].mean(1), [2.5, 97.5])
    return float(w.mean() / b0.mean()), float(lo), float(hi)


# ------------------------------------------------------------------ Fig. 5: waiting time vs undisturbed day
def fig5():
    settings = ['global_sd3', 'local_50', 'w250', 'B1', 'B3', 'severe']
    lab = [f'Surged runs\n{SD} = 3', 'Local\n$X$ = 50', 'Weather\n25%', '1 bus\nremoved', '3 buses\nremoved', 'All three\nsevere']
    x = np.arange(len(settings))
    fig, ax = plt.subplots(figsize=(W, 2.3))
    PLOTTED['fig5'] = {}
    for k, c in enumerate(st.ORDER):
        v = [surged_ratio(c) if s == 'global_sd3' else ratio(s, 'wait_s', c) for s in settings]
        PLOTTED['fig5'][c] = [tuple(round(t, 2) for t in r) for r in v]
        st.point(ax, x + (k - 1) * 0.22, [r[0] for r in v], c, S, lo=[r[1] for r in v], hi=[r[2] for r in v],
                 ls='none', label=c, zorder=3)
    st.ref_line(ax, 1.0, S, label='Undisturbed')
    ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=S['tick']); ax.set_xlim(-0.5, 5.5)
    ax.set_ylim(0, 8); ax.set_yticks(range(0, 9, 2)); ax.set_ylabel('Waiting time ratio\n(disturbed / undisturbed)')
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
