"""b3_figstyle.py -- one look for every B3 figure (conference paper and conference poster).

Modelled on Wang & Sun (2023, IEEE T-ITS 24(4) and TR-C 155): full box frame, ticks pointing in, no grid,
no titles inside the figure, Times New Roman (the paper's body font), points with capped error bars, one fixed colour AND marker per rule.
Colours are muted and the markers differ, so the rules stay apart in grayscale and for colour-blind readers.

The master copy is 9_Figure_Refresh/b3_figstyle.py; paper/ and poster/ hold identical copies
(check_figures.py compares the hashes).
"""
import matplotlib as mpl

# ---- the only colours allowed in any figure -------------------------------------------
NC, FH, EH = '#000000', '#3B75AF', '#E1812C'     # one per rule
LIGHT = '#B5B5B5'                                # comparison / baseline condition
REF = '#000000'                                  # reference lines and their notes
SURGE = '#C44E52'                                # disturbance applied (Fig. 3 only; not a rule colour)
INK = '#000000'                                  # text, frame, error bars
WHITE = '#FFFFFF'
ALLOWED = {NC, FH, EH, LIGHT, REF, INK, WHITE, SURGE}

COL = dict(NC=NC, FH=FH, EH=EH)
MK = dict(NC='s', FH='o', EH='^')                # square, circle, triangle
NAME = dict(NC='No Control (NC)', FH='Forward Headway (FH)', EH='Even Headway (EH)')
ORDER = ('NC', 'FH', 'EH')                       # legend and dodge order, everywhere

# ---- sizes at the final printed size (never scale a figure after saving) ---------------
PAPER = dict(tick=7, label=8, panel=8, note=7, line=1.0, ms=3.5, err=0.6, cap=2.0, frame=0.6, ticklen=2.5, ref=0.6)
POSTER = dict(tick=20, label=24, panel=24, note=20, line=2.5, ms=9.0, err=1.5, cap=5.0, frame=1.2, ticklen=7.0, ref=1.5)
MIN_PT = dict(paper=7, poster=18)
PAPER_WIDTH_IN = 3.35                            # IEEE single column, as placed in the paper .docx


def use(medium):
    """Set matplotlib defaults for 'paper' or 'poster'; returns the size table."""
    S = PAPER if medium == 'paper' else POSTER
    mpl.rcParams.update({
        'font.family': 'Times New Roman', 'font.size': S['label'], 'mathtext.fontset': 'custom',
        'mathtext.rm': 'Times New Roman', 'mathtext.it': 'Times New Roman:italic', 'mathtext.bf': 'Times New Roman:bold',
        'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': INK, 'axes.linewidth': S['frame'],
        'axes.labelsize': S['label'], 'axes.titlesize': S['label'], 'axes.grid': False,
        'axes.spines.top': True, 'axes.spines.right': True, 'axes.facecolor': WHITE, 'figure.facecolor': WHITE,
        'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True,
        'xtick.labelsize': S['tick'], 'ytick.labelsize': S['tick'], 'xtick.color': INK, 'ytick.color': INK,
        'xtick.major.size': S['ticklen'], 'ytick.major.size': S['ticklen'],
        'xtick.major.width': S['frame'], 'ytick.major.width': S['frame'],
        'xtick.minor.visible': False, 'ytick.minor.visible': False,
        'legend.frameon': False, 'legend.fontsize': S['tick'], 'legend.handlelength': 1.6,
        'legend.borderaxespad': 0.3, 'legend.handletextpad': 0.4, 'legend.columnspacing': 1.0,
        'lines.linewidth': S['line'], 'lines.markersize': S['ms'],
        'errorbar.capsize': S['cap'], 'pdf.fonttype': 42, 'ps.fonttype': 42,
        'svg.fonttype': 'path', 'svg.hashsalt': 'b3', 'savefig.facecolor': WHITE,
    })
    return S


def point(ax, x, y, rule, S, lo=None, hi=None, filled=True, colour=None, **kw):
    """One rule's point(s), optional 95% interval bars, in that rule's colour (or `colour`) and marker."""
    c = colour or COL[rule]
    yerr = None if lo is None else [[a - b for a, b in zip(y, lo)], [b - a for a, b in zip(y, hi)]]
    return ax.errorbar(x, y, yerr=yerr, fmt=MK[rule], ms=S['ms'], color=c, mfc=c if filled else WHITE, mec=c,
                       mew=S['line'] * 0.8, ecolor=c, elinewidth=S['err'], capsize=S['cap'], capthick=S['err'], **kw)


def ref_line(ax, y, S, **kw):
    return ax.axhline(y, color=REF, lw=S['ref'], ls=(0, (4, 2.5)), zorder=1, **kw)


def panel(ax, letter, S, x=0.015, y=0.96):
    """(a), (b) ... inside the top-left corner of the frame (clear of tick labels)."""
    ax.text(x, y, f'({letter})', transform=ax.transAxes, fontsize=S['panel'], ha='left', va='top')


def save(fig, path_no_ext, kinds=('pdf', 'png'), dpi=600):
    for k in kinds:
        meta = {'pdf': {'CreationDate': None, 'Producer': None}, 'svg': {'Date': None}}.get(k, {})
        fig.savefig(f'{path_no_ext}.{k}', dpi=dpi, metadata=meta)
