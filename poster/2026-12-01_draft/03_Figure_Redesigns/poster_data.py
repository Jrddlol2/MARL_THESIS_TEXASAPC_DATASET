"""Every number on the poster comes from here. Change BUILD to 'v3' to redo the charts with the other build
(the poster text must then be reviewed, because the v3 EH results should not be shown).
Writes data/poster_numbers.json, data/fig3_paired_runs.csv, data/fig4_cv_cut.csv and data/fig5_example_run.csv.
Stops if a number does not match ../01_Research_Audit/rerun_v3/tests.csv (made by a separate script)."""
import os, sys, json, io, contextlib
import numpy as np, pandas as pd
BUILD = 'v3T'
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(HERE, 'data')
DIR = os.path.join(ROOT, '1_MSA3_current', {'v3T': 'shared_build_v3_table_candidate', 'v3': 'shared_build_v3'}[BUILD])
R3 = ['NC', 'FH', 'EH']
D = pd.read_csv(os.path.join(DIR, 'results', 'all_runs.csv')); D = D[D.experiment == 'E3']
T = pd.read_csv(os.path.join(ROOT, '7_Poster', '01_Research_Audit', 'rerun_v3', 'tests.csv')).query('build == @BUILD').set_index(['setting', 'metric', 'pair'])
IX = np.random.default_rng(0).integers(0, 30, (10000, 30))
def W(s, m): w = D[D.setting == s].pivot(index='seed', columns='controller', values=m)[R3]; assert w.shape == (30, 3) and not w.isna().any().any(); return w
def ci(x): return [float(v) for v in np.percentile(x, [2.5, 97.5])]
def change(s, m, c):
    w = W(s, m); a, b = w.NC.values, w[c].values; v = (b.mean()/a.mean() - 1)*100
    lo, hi = ci((b[IX].mean(1)/a[IX].mean(1) - 1)*100); t = T.loc[(s, m, f'{c} vs NC')]
    assert np.allclose([v, lo, hi], [t.change_pct, t.lo, t.hi], atol=.02), (s, m, c, v, lo, hi, t)
    return dict(change=v, lo=lo, hi=hi, p=float(t.p_holm))
N = dict(build=BUILD, cv_mean={}, change={}, cv_mean_ci={}, unfinished={})
for s in ('base', 'w250', 'B1'):
    N['cv_mean'][s] = W(s, 'cv').mean().to_dict(); N['unfinished'][s] = W(s, 'unfinished').mean().to_dict()
    N['change'][s] = {m: {c: change(s, m, c) for c in ('FH', 'EH')} for m in ('cv', 'wait_s', 'travel_s')}
w = W('base', 'cv'); N['cv_mean_ci']['base'] = {c: ci(w[c].values[IX].mean(1)) for c in R3}
N['lower_cv_than_NC_in'] = {c: int((w[c] < w.NC).sum()) for c in ('FH', 'EH')}
N['EH_vs_FH'] = {s: {k: float(T.loc[(s, 'cv', 'EH vs FH'), k]) for k in ('change_pct', 'lo', 'hi', 'p_holm')} for s in ('base', 'w250', 'B1')}
def cut(s, c): w = W(s, 'cv'); return (1 - w[c].values[IX].mean(1)/w.NC.values[IX].mean(1))*100
pt = lambda s, c: -N['change'][s]['cv'][c]['change']
N['cut_difference_points'] = {f'{c}: ideal minus {s}': dict(diff=pt('base', c) - pt(s, c), ci=ci(cut('base', c) - cut(s, c))) for c in ('FH', 'EH') for s in ('w250', 'B1')}
w.to_csv(os.path.join(OUT, 'fig3_paired_runs.csv'))
pd.DataFrame([dict(case=s, rule=c, cut_pct=pt(s, c), lo=-N['change'][s]['cv'][c]['hi'], hi=-N['change'][s]['cv'][c]['lo'], nc_cv=N['cv_mean'][s]['NC'], rule_cv=N['cv_mean'][s][c]) for s in ('base', 'w250', 'B1') for c in ('FH', 'EH')]).to_csv(os.path.join(OUT, 'fig4_cv_cut.csv'), index=False)
# one example run: No Control, no random arrivals, no travel noise, bus b4 removed at stop index 5 (the 6th stop)
sys.path[:0] = [DIR, os.path.join(DIR, 'simulator')]; sys.path.append(os.path.join(os.environ['SUMO_HOME'], 'tools'))
import run as R
from controllers import CONTROLLERS as C
with contextlib.redirect_stdout(io.StringIO()):
    r = R.simulate(C['NC'], seed=0, random_arrivals=False, noise=0., label='poster', force_breakdown=(4, 5))
x = pd.DataFrame(r['records']); x.to_csv(os.path.join(OUT, 'fig5_example_run.csv'), index=False)
a = x.pivot(index='stop', columns='bus', values='arrive_s'); g = a.b5 - a.b3
N['example_gap_s'] = {str(k): float(g[k]) for k in (4, 5, 6, 19)}
json.dump(N, open(os.path.join(OUT, 'poster_numbers.json'), 'w', encoding='utf8'), indent=1)
print(json.dumps(N, indent=1))
