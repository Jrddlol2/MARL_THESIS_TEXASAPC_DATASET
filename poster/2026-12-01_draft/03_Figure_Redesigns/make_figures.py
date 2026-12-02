"""Draws the six poster figures at their final size on the poster (in mm). Each is saved as SVG, PDF and PNG in exports/.
Result figures (F3 to F5) read data/*.csv and data/poster_numbers.json only. F1, F2 and F6 are drawings with no data."""
import os, json
import numpy as np, pandas as pd, matplotlib as mpl
mpl.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, 'data'); EX = os.path.join(HERE, 'exports')
N = json.load(open(os.path.join(DATA, 'poster_numbers.json'), encoding='utf8'))
COL = dict(NC='#7A7F87', FH='#0B63C5', EH='#E0670F', MARL='#A0308C'); NAVY, INK, MUTE, GRID, PALE = '#1F3B63', '#1F2933', '#555B64', '#D5DAE1', '#EAF0F8'
NAME = dict(NC='No Control\n(NC)', FH='Forward\nHeadway (FH)', EH='Even\nHeadway (EH)'); MK = dict(NC='s', FH='o', EH='D')
mpl.rcParams.update({'font.family': 'Arial', 'font.size': 24, 'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK, 'axes.edgecolor': '#9AA3AF',
    'axes.linewidth': 1.5, 'svg.fonttype': 'path', 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'xtick.major.size': 0, 'ytick.major.size': 0, 'svg.hashsalt': 'b3'})
S = 24
def fig(w, h): return plt.figure(figsize=(w/25.4, h/25.4))
def canvas(w, h):
    f = fig(w, h); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis('off'); return f, ax
def save(f, name):
    for e, k in (('svg', {'metadata': {'Date': None}}), ('pdf', {'metadata': {'CreationDate': None}}), ('png', {'dpi': 200})): f.savefig(os.path.join(EX, f'{name}.{e}'), **k)
    plt.close(f)
def box(ax, x, y, w, h, fc=PALE, ec='none', lw=0, ls='-'): ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=3', fc=fc, ec=ec, lw=lw, ls=ls))
def arrow(ax, a, b, col=NAVY, lw=3, st='-|>'): ax.add_patch(FancyArrowPatch(a, b, arrowstyle=st, mutation_scale=24, lw=lw, color=col, shrinkA=0, shrinkB=0))
def bus(ax, x, y, col, w=21, h=9.5):
    box(ax, x, y, w, h, fc=col)
    for i in range(3): ax.add_patch(Rectangle((x + 3 + i*5.6, y + 4.4), 4.2, 3.1, fc='white', lw=0))
    for dx in (5, w - 5): ax.add_patch(Circle((x + dx, y), 2, fc=INK, ec='white', lw=1.5))

def f1(w=218, h=56):
    f, ax = canvas(w, h)
    for y, t, xs, cols in ((34, 'Even gaps', (40, 107, 174), [COL['NC']]*3), (6, 'Bunched', (40, 150, 174), [COL['NC'], COL['NC'], COL['NC']])):
        ax.plot([38, w - 2], [y - 2.2]*2, color='#9AA3AF', lw=3, solid_capstyle='round', zorder=0)
        for x, k in zip(xs, cols): bus(ax, x, y, NAVY)
        ax.text(0, y + 4.5, t.replace(' ', '\n'), ha='left', va='center', fontsize=S, fontweight='bold', color=NAVY, linespacing=1.05)
        for a, b in zip(xs, xs[1:]):
            if b - a > 30: arrow(ax, (a + 22.5, y + 4.5), (b - 1.5, y + 4.5), COL['EH'] if y < 20 else MUTE, 2.5, '<|-|>')
    ax.text(105, 13.5, 'long gap', ha='center', va='bottom', fontsize=22, color=INK)
    save(f, 'F1_bunching')

def f2(w=218, h=131):
    f, ax = canvas(w, h)
    def step(y, hh, head, sub):
        box(ax, 0, y, w, hh); ax.text(6, y + hh/2, head, va='center', ha='left', fontsize=24, fontweight='bold', color=NAVY, linespacing=1.1); ax.text(62, y + hh/2, sub, va='center', ha='left', fontsize=22, linespacing=1.15)
    step(107, 24, 'Same start', 'Every rule gets the same riders,\ntraffic and disturbances.')
    step(75, 24, 'Simulate', 'SUMO [3]: 20 stops, 10 buses, 10-min\nplanned gap, 2-min hold limit at 4 stops')
    for k, (c, t) in enumerate((('NC', 'Never\nholds'), ('FH', 'Uses the\ngap ahead [1]'), ('EH', 'Balances gaps on\nboth sides [2]'))):
        ww = (56, 70, 82)[k]; x = (1, 61, 135)[k]
        box(ax, x, 32, ww, 35, fc='white', ec=COL[c], lw=3); ax.plot(x + 7, 60.5, MK[c], color=COL[c], ms=15)
        ax.text(x + 13, 60.5, {'NC': 'No Control', 'FH': 'Forward (FH)', 'EH': 'Even (EH)'}[c], va='center', ha='left', fontsize=22, fontweight='bold'); ax.text(x + ww/2, 44, t, ha='center', va='center', fontsize=22, linespacing=1.1)
    step(0, 24, 'Compare', '30 runs per rule and case; paired\nWilcoxon tests, Holm-corrected')
    arrow(ax, (w/2, 107), (w/2, 99.3))
    for x in (29, 96, 176): arrow(ax, (x, 75), (x, 67.8)); arrow(ax, (x, 31.4), (x, 24.3))
    save(f, 'F2_workflow')

def f3(w=335, h=145):
    d = pd.read_csv(os.path.join(DATA, 'fig3_paired_runs.csv')).set_index('seed'); R = ['NC', 'FH', 'EH']
    f = fig(w, h); ax = f.add_axes([.082, .15, .48, .75]); xs = np.arange(3)
    for _, r in d.iterrows(): ax.plot(xs, r[R], color='#B4BBC5', lw=1.1, alpha=.75, zorder=1)
    for i, c in enumerate(R):
        ax.scatter([i]*30, d[c], s=34, color=COL[c], alpha=.45, lw=0, zorder=2); m = N['cv_mean']['base'][c]; lo, hi = N['cv_mean_ci']['base'][c]
        ax.plot([i + .13]*2, [lo, hi], color=INK, lw=4, zorder=3, solid_capstyle='butt'); ax.plot(i + .13, m, MK[c], color=COL[c], ms=19, mec='white', mew=2, zorder=4)
        for z, fx in ((5, dict(path_effects=[pe.Stroke(linewidth=4, foreground='white')])), (6, {})):   # white outline, then real text on top
            ax.text(i + .22, m, f'{m:.3f}', va='center', ha='left', fontsize=26, fontweight='bold', zorder=z, **fx)
    ax.set_xlim(-.42, 2.62); ax.set_ylim(0, np.ceil(d[R].values.max()*20)/20); ax.set_xticks(xs, [NAME[c] for c in R], fontsize=22, linespacing=1.05); ax.tick_params(axis='y', labelsize=22, pad=6); ax.tick_params(axis='x', pad=8)
    ax.yaxis.set_major_locator(mpl.ticker.MultipleLocator(.1)); ax.grid(axis='y', color=GRID, lw=1.2); ax.set_axisbelow(True); ax.set_title('Headway CV (lower = more even)', loc='left', fontsize=S, fontweight='bold', color=NAVY, pad=12)
    b = f.add_axes([.69, .15, .295, .75]); b.set_title('Change against No Control', loc='left', x=-.36, fontsize=S, fontweight='bold', color=NAVY, pad=12)
    rows = [('wait_s', 'FH', 4.0), ('wait_s', 'EH', 3.1), ('travel_s', 'FH', 1.4), ('travel_s', 'EH', .5)]
    b.axvline(0, color=INK, lw=2)
    for m, c, y in rows:
        q = N['change']['base'][m][c]; b.plot([q['lo'], q['hi']], [y]*2, color=INK, lw=4, solid_capstyle='butt'); b.plot(q['change'], y, MK[c], color=COL[c], ms=14, mec='white', mew=1.5)
        b.text(-4.0, y, c, va='center', ha='left', fontsize=S, clip_on=False); b.text(q['change'] + (1.3 if c == 'FH' and m == 'wait_s' else 0), y + .22, f"{q['change']:+.1f}%".replace('-', '−'), ha='center', va='bottom', fontsize=22, fontweight='bold')
    for y, t in ((4.95, 'Average waiting'), (2.35, 'Bus trip time')): b.text(-4.0, y, t, ha='left', va='center', fontsize=S, clip_on=False, zorder=6, bbox=dict(fc='white', ec='none', pad=2))
    b.set_ylim(0, 5.4); b.set_xlim(-3, 5.2); b.set_yticks([]); b.spines['left'].set_visible(False); b.set_xticks([-2, 0, 2, 4], ['−2%', '0', '+2%', '+4%'], fontsize=22); b.grid(axis='x', color=GRID, lw=1.2); b.set_axisbelow(True); b.tick_params(axis='x', pad=8)
    save(f, 'F3_main_result')

def f4(w=160, h=108):
    d = pd.read_csv(os.path.join(DATA, 'fig4_cv_cut.csv')); f = fig(w, h); ax = f.add_axes([.135, .30, .85, .57])
    for i, s in enumerate(('base', 'w250', 'B1')):
        for c, dx in (('FH', -.23), ('EH', .23)):
            r = d[(d.case == s) & (d.rule == c)].iloc[0]; ax.plot([i + dx]*2, [r.lo, r.hi], color=INK, lw=4, solid_capstyle='butt'); ax.plot(i + dx, r.cut_pct, MK[c], color=COL[c], ms=13, mec='white', mew=1.5)
            ax.text(i + dx, r.hi + 1.2, f'{r.cut_pct:.0f}%', ha='center', va='bottom', fontsize=22, fontweight='bold')
    nc = d.drop_duplicates('case').set_index('case').nc_cv
    ax.set_xticks(range(3), [f'{t}\nNC: {nc[s]:.3f}' for s, t in (('base', 'Ideal\nday'), ('w250', '25%\nslowdown'), ('B1', 'One bus\nremoved'))], fontsize=22, linespacing=1.1)
    ax.set_xlim(-.5, 2.5); ax.set_ylim(0, 60); ax.set_yticks([0, 20, 40, 60], ['0%', '20%', '40%', '60%'], fontsize=22); ax.grid(axis='y', color=GRID, lw=1.2); ax.set_axisbelow(True); ax.tick_params(axis='both', pad=6)
    ax.set_title('Cut in headway CV', loc='left', fontsize=S, fontweight='bold', color=NAVY, pad=10)
    for x, c in ((1.5, 'FH'), (2.05, 'EH')): ax.plot(x, 52, MK[c], color=COL[c], ms=15, mec='white', mew=1.5); ax.text(x + .12, 52, c, va='center', fontsize=S)
    save(f, 'F4_stress_tests')

def f5(w=160, h=108):
    d = pd.read_csv(os.path.join(DATA, 'fig5_example_run.csv')); f = fig(w, h); ax = f.add_axes([.135, .2, .85, .67]); t0 = d[(d.bus == 'b3') & (d.stop == 0)].arrive_s.iloc[0]
    for k in d.bus.unique():
        x = d[d.bus == k].sort_values('stop'); hi = k in ('b3', 'b4', 'b5')
        ax.plot((x.arrive_s - t0)/60, x.stop + 1, color={'b4': '#C62828'}.get(k, NAVY if hi else '#C3C9D2'), lw=5 if hi else 2.5, zorder=3 if hi else 1, solid_capstyle='round')
    b4 = d[d.bus == 'b4'].sort_values('stop').iloc[-1]; xb = (b4.arrive_s - t0)/60; ax.plot(xb, b4.stop + 1, 'X', color='#C62828', ms=22, mec='white', mew=2, zorder=5)
    a = d.pivot(index='stop', columns='bus', values='arrive_s')
    for st in (6, 19):
        x0, x1 = (a.b3[st] - t0)/60, (a.b5[st] - t0)/60; assert abs((x1 - x0)*60 - N['example_gap_s'][str(st)]) < .5
        ax.annotate('', (x1, st + 1), (x0, st + 1), arrowprops=dict(arrowstyle='<|-|>', color=COL['EH'], lw=3.5, mutation_scale=22, shrinkA=2, shrinkB=2), zorder=6)
        ax.text((x0 + x1)/2 + (2.9 if st == 6 else 0), st + 1.55, f'{x1 - x0:.1f} min', ha='center', va='bottom', fontsize=22, fontweight='bold', zorder=7)
    ax.annotate('Bus removed', (xb + .9, b4.stop + .6), (33, 2.6), color='#C62828', fontsize=22, fontweight='bold', va='center', ha='left', zorder=4, arrowprops=dict(arrowstyle='-', color='#C62828', lw=1.5, shrinkA=4), path_effects=[pe.withStroke(linewidth=5, foreground='white')])
    ax.set_ylim(.5, 23); ax.set_xlim(-3, 63); ax.set_yticks([1, 5, 10, 15, 20]); ax.set_xticks([0, 20, 40, 60]); ax.tick_params(labelsize=22, pad=6); ax.set_xlabel('Minutes', fontsize=22, labelpad=4); ax.set_title('Stop number', loc='left', fontsize=S, fontweight='bold', color=NAVY, pad=10, x=-.12)
    save(f, 'F5_breakdown_example')

def f6(w=218, h=78):
    f, ax = canvas(w, h); M = COL['MARL']
    ax.add_patch(FancyBboxPatch((1, 1), w - 2, h - 2, boxstyle='round,pad=0,rounding_size=4', fc='white', ec=M, lw=3, ls=(0, (5, 3))))
    ax.text(7, h - 10.5, 'Planned design (no final results yet)', fontsize=S, fontweight='bold', color=M, va='center')
    for x, ww, hd, t in ((6, 64, 'Each bus sees', 'gaps, riders,\nlocation, rain,\nbreakdown'), (77, 64, 'One network', '(DDQN) trained\nand shared by\nall buses'), (148, 64, 'It chooses', 'how long to\nhold, whether\nto skip a stop')):
        box(ax, x, 6, ww, 52, fc='#F7ECF5'); ax.text(x + ww/2, 50, hd, ha='center', va='center', fontsize=22, fontweight='bold'); ax.text(x + ww/2, 26.5, t, ha='center', va='center', fontsize=22, linespacing=1.15)
    for x in (70, 141): arrow(ax, (x, 32), (x + 7.3, 32), M)
    save(f, 'F6_marl_design')
if __name__ == '__main__':
    for g in (f1, f2, f3, f4, f5, f6): g()
    print(sorted(os.listdir(EX)))
