"""Draws the conference poster figures at their final size (mm), in the same style and colours as the thesis poster.
Saved as SVG, PDF and PNG in exports/. Result figures read data/*.csv and data/conference_numbers.json only."""
import os, json
import numpy as np, pandas as pd, matplotlib as mpl
mpl.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, 'data'); EX = os.path.join(HERE, 'exports')
N = json.load(open(os.path.join(DATA, 'conference_numbers.json'), encoding='utf8'))
COL = dict(NC='#7A7F87', FH='#0B63C5', EH='#E0670F', MARL='#A0308C'); NAVY, INK, MUTE, GRID, PALE, RED = '#1F3B63', '#1F2933', '#555B64', '#D5DAE1', '#EAF0F8', '#B3261E'
MK = dict(NC='s', FH='o', EH='D'); S, T = 24, 22
mpl.rcParams.update({'font.family': 'Arial', 'font.size': S, 'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK, 'axes.edgecolor': '#9AA3AF',
    'axes.linewidth': 1.5, 'svg.fonttype': 'path', 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'xtick.major.size': 0, 'ytick.major.size': 0, 'svg.hashsalt': 'b3c'})
W = 269
def fig(w, h): return plt.figure(figsize=(w/25.4, h/25.4))
def canvas(w, h):
    f = fig(w, h); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis('off'); return f, ax
def save(f, name):
    for e, k in (('svg', {'metadata': {'Date': None}}), ('pdf', {'metadata': {'CreationDate': None}}), ('png', {'dpi': 200})): f.savefig(os.path.join(EX, f'{name}.{e}'), **k)
    plt.close(f)
def box(ax, x, y, w, h, fc=PALE, ec='none', lw=0): ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=3', fc=fc, ec=ec, lw=lw))
def arrow(ax, a, b, col=NAVY, lw=3, st='-|>'): ax.add_patch(FancyArrowPatch(a, b, arrowstyle=st, mutation_scale=24, lw=lw, color=col, shrinkA=0, shrinkB=0))

def m_workflow(w=W, h=138):
    f, ax = canvas(w, h)
    def step(y, hh, head, sub):
        box(ax, 0, y, w, hh); ax.text(5, y + hh/2, head, va='center', ha='left', fontsize=S, fontweight='bold', color=NAVY, linespacing=1.1); ax.text(66, y + hh/2, sub, va='center', ha='left', fontsize=T, linespacing=1.15)
    step(120, 18, 'Same start', 'Every rule gets the same riders, traffic\nand disturbances (30 seeds).')
    step(96, 18, 'Simulate', 'SUMO [3]: 20 stops, 10 buses, 10-min gap,\n55 seats; 2-min hold cap at 4 stops')
    for k, (c, nm, t) in enumerate((('NC', 'No Control', 'Never holds'), ('FH', 'Forward (FH)', 'Uses the gap\nahead [1]'), ('EH', 'Even (EH)', 'Balances both\nsides [2]'))):
        ww = (w - 12)/3; x = k*(ww + 6)
        box(ax, x, 61, ww, 29, fc='white', ec=COL[c], lw=3); ax.plot(x + 6, 83.5, MK[c], color=COL[c], ms=14)
        ax.text(x + 11, 83.5, nm, va='center', ha='left', fontsize=T, fontweight='bold'); ax.text(x + ww/2, 71, t, ha='center', va='center', fontsize=20, linespacing=1.1)
    for k, (nm, t) in enumerate((('Demand surge', 'whole corridor\nor 3 stops [4]'), ('Weather', '3 to 25%\nslower'), ('Breakdown', '1 or 3 buses\nremoved'))):
        ww = (w - 12)/3; x = k*(ww + 6)
        box(ax, x, 25, ww, 30, fc='#FFF4EC', ec=RED, lw=2); ax.text(x + ww/2, 47.5, nm, ha='center', va='center', fontsize=T, fontweight='bold', color=RED); ax.text(x + ww/2, 35, t, ha='center', va='center', fontsize=20, linespacing=1.1)
    ax.text(w/2, 19.5, 'Each alone and all three together (moderate, severe), plus an ideal day', ha='center', va='center', fontsize=20, color=MUTE)
    step(0, 14, 'Compare', 'paired Wilcoxon tests (Holm); 95% intervals')
    arrow(ax, (w/2, 120), (w/2, 114.5)); arrow(ax, (w/2, 96), (w/2, 90.5)); arrow(ax, (w/2, 61), (w/2, 55.5))
    save(f, 'M_workflow')

def r_advantage(w=W, h=100):
    d = pd.read_csv(os.path.join(DATA, 'fig_b_advantage.csv')); cases = list(dict.fromkeys(d.case)); lab = dict(zip(d.case, d.label))
    f = fig(w, h); ax = f.add_axes([.115, 30/h, .875, (h - 30 - 21)/h])
    for i, s in enumerate(cases):
        for c, dx in (('FH', -.2), ('EH', .2)):
            r = d[(d.case == s) & (d.rule == c)].iloc[0]; ax.plot([i + dx]*2, [r.lo, r.hi], color=INK, lw=3.5, solid_capstyle='butt'); ax.plot(i + dx, r.cut_pct, MK[c], color=COL[c], ms=13, mec='white', mew=1.5, zorder=3)
            ax.text(i + dx, r.hi + 1.5, f'{r.cut_pct:.0f}', ha='center', va='bottom', fontsize=20, fontweight='bold')
    ax.axvspan(-.5, .5, color=PALE, zorder=0)
    XL = {'base': 'Ideal\nday', 'w250': '25%\nslowdown', 'B1': '1 bus\nremoved', 'B3': '3 buses\nremoved', 'moderate': 'All three\nmoderate', 'severe': 'All three\nsevere'}
    ax.set_xticks(range(len(cases)), [XL[s] for s in cases], fontsize=20, linespacing=1.05)
    ax.set_xlim(-.5, len(cases) - .5); ax.set_ylim(0, 62); ax.set_yticks([0, 20, 40, 60], ['0%', '20%', '40%', '60%'], fontsize=T); ax.grid(axis='y', color=GRID, lw=1.2); ax.set_axisbelow(True); ax.tick_params(axis='both', pad=6)
    ax.set_title('Cut in headway CV against No Control', loc='left', fontsize=S, fontweight='bold', color=NAVY, pad=24, x=-.1)
    for x, c in ((3.55, 'FH'), (4.45, 'EH')): ax.plot(x, 53, MK[c], color=COL[c], ms=14, mec='white', mew=1.5); ax.text(x + .15, 53, c, va='center', fontsize=T)
    save(f, 'R_advantage')

def r_surge(w=W, h=100):
    d = pd.read_csv(os.path.join(DATA, 'fig_c_surge.csv')); x = np.arange(3); lv = ['σd = 1', 'σd = 2', 'σd = 3']
    f = fig(w, h); a = f.add_axes([.12, 29.5/h, .36, (h - 47)/h]); b = f.add_axes([.63, 29.5/h, .36, (h - 47)/h])
    a.bar(x - .2, d.cv_no_surge, .38, color='#C3C9D2', label='same seeds, no surge'); a.bar(x + .2, d.cv_surged, .38, color=NAVY, label='surge applied')
    for i, r in d.iterrows(): a.text(i + .2, r.cv_surged + .006, f'{r.cv_surged:.3f}'.replace('0.', '.'), ha='center', va='bottom', fontsize=19, fontweight='bold')
    a.text(-.2, d.cv_no_surge[0] + .006, f'{d.cv_no_surge[0]:.3f}'.replace('0.', '.'), ha='center', va='bottom', fontsize=19, color=MUTE)
    a.set_ylim(0, .25); a.set_yticks([0, .1, .2], ['0', '.1', '.2'], fontsize=T); a.set_xticks(x, lv, fontsize=20); a.grid(axis='y', color=GRID, lw=1.2); a.set_axisbelow(True)
    a.set_title('Headway CV (lower = more even)', loc='left', fontsize=T, fontweight='bold', color=NAVY, pad=8, x=-.28)
    b.bar(x, d.unfinished_surged, .55, color=RED)
    for i, r in d.iterrows(): b.text(i, r.unfinished_surged + 120, f'{r.unfinished_surged:,.0f}', ha='center', va='bottom', fontsize=19, fontweight='bold')
    b.set_ylim(0, 5800); b.set_yticks([0, 2000, 4000], ['0', '2k', '4k'], fontsize=T); b.set_xticks(x, lv, fontsize=20); b.grid(axis='y', color=GRID, lw=1.2); b.set_axisbelow(True)
    b.set_title('Unfinished trips per run', loc='left', fontsize=T, fontweight='bold', color=NAVY, pad=8, x=-.24)
    for xx, col, t in ((.12, '#C3C9D2', 'no surge (same seeds)'), (.55, NAVY, 'surge applied')):
        f.patches.append(mpl.patches.Rectangle((xx, 5.3/h), .025, 6.5/h, transform=f.transFigure, fc=col, figure=f)); f.text(xx + .035, 8.5/h, t, va='center', fontsize=20)
    save(f, 'R_surge')

def r_breakdown(w=W, h=100):
    d = pd.read_csv(os.path.join(DATA, 'fig_d_breakdown_gap.csv')); st = d.stop_index + 1
    f = fig(w, h); ax = f.add_axes([.11, 23.6/h, .86, (h - 41.3)/h])
    ax.plot(st, d.EH_gap_s/60, '-', color=COL['EH'], lw=7, marker=MK['EH'], ms=13, mec='white', mew=1.2, zorder=3)
    ax.plot(st, d.NC_gap_s/60, '-', color=COL['NC'], lw=3, marker=MK['NC'], ms=8, mec='white', mew=1, zorder=4)
    ax.axhline(20, color=MUTE, lw=2, ls=(0, (5, 3))); ax.text(6.2, 19.6, 'planned gap with one bus missing: 20 min', fontsize=19, color=MUTE, va='top')
    for c, y, dy in (('NC', d.NC_gap_s.iloc[-1]/60, .5), ('EH', d.EH_gap_s.iloc[-1]/60, -.5)):
        ax.text(20.35, y + dy, f'{y:.1f}', va='center', ha='left', fontsize=20, fontweight='bold', color=INK); ax.text(17.1, y + (1.5 if c == 'NC' else -1.6), {'NC': 'No Control', 'EH': 'Even (EH)'}[c], fontsize=20, color=COL[c], fontweight='bold', ha='center', va='center')
    ax.set_xlim(5.6, 21.6); ax.set_ylim(18, 26.5); ax.set_xticks([6, 10, 15, 20]); ax.set_yticks([18, 20, 22, 24, 26]); ax.tick_params(labelsize=T, pad=6)
    ax.set_xlabel('Stop (bus removed at stop 6)', fontsize=20, labelpad=4); ax.grid(axis='y', color=GRID, lw=1.2); ax.set_axisbelow(True)
    ax.set_title('Gap around the removed bus (min)', loc='left', fontsize=S, fontweight='bold', color=NAVY, pad=10, x=-.08)
    save(f, 'R_breakdown')
if __name__ == '__main__':
    os.makedirs(EX, exist_ok=True)
    for g in (m_workflow, r_advantage, r_surge, r_breakdown): g()
    print(sorted(os.listdir(EX)))
