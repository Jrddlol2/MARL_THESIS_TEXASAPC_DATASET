"""Compare three test-corridor builds: v2 (MSA 3), v3 (dwell fix) and v3T (dwell fix + settled
travel-time table, candidate only). Stops if the runs do not match earlier checks.
Writes checks.txt, means.csv, tests.csv and degradation.csv beside this file.

Tests as in the study: Friedman, paired Wilcoxon, Holm over the 3 pairs; effects are changes in
the mean, with percentile bootstrap 95% intervals (10,000 resamples of whole seeds, seed 0)."""
import os, numpy as np, pandas as pd
from scipy.stats import friedmanchisquare, wilcoxon
HERE = os.path.dirname(os.path.abspath(__file__)); EV = os.path.join(HERE, '..', 'evidence')
M3 = os.path.join(HERE, '..', '..', '..', '1_MSA3_current')
K, RULES, PAIRS = ['setting', 'controller', 'seed'], ['NC', 'FH', 'EH'], [('NC', 'FH'), ('NC', 'EH'), ('FH', 'EH')]
MET = ['cv', 'cv_stop_mean', 'wait_s', 'hold_total_s', 'travel_s', 'unfinished']
log = open(os.path.join(HERE, 'checks.txt'), 'w', encoding='utf8')
def say(*x): print(*x); print(*x, file=log)
def need(ok, msg): say(('PASS  ' if ok else 'FAIL  ') + msg); log.flush(); assert ok, msg
def exact(a, b, msg):
    j = a.merge(b, on=K, suffixes=('', '_o')); cols = [m for m in MET if m + '_o' in j]
    worst = max(np.abs(j[m].astype(float) - j[m + '_o'].astype(float)).max() for m in cols)
    need(len(j) == len(b) and worst < 1e-6, f'{msg}: {len(j)} of {len(b)} runs match, biggest difference {worst:.1e}')
v2 = pd.read_csv(os.path.join(EV, 'rerun_asis.csv'))
sg = pd.read_csv(os.path.join(M3, 'disturbance_reference', 'results', 'reference_surge.csv'))
v2 = pd.concat([v2, sg], ignore_index=True)[K + MET + ['surge_factor']]
B = {'v2': v2}
for n, d in (('v3', 'shared_build_v3'), ('v3T', 'shared_build_v3_table_candidate')):
    x = pd.read_csv(os.path.join(M3, d, 'results', 'all_runs.csv'))
    need(len(x) == 1353 and not x[MET[:1] + MET[2:]].isna().any().any(), f'{n}: {len(x)} of 1353 runs, no missing values, {int((x.attempts > 1).sum())} retried')
    B[n] = x[x.experiment == 'E3']
for n, x in B.items():
    c = x.groupby(K[:2]).seed.agg(['size', 'nunique']); need((c == 30).all().all() and len(c) == 45, f'{n}: {len(c)} of 45 setting-by-rule groups have exactly 30 seeds')
base2 = pd.read_csv(os.path.join(M3, 'shared_build_v2', 'results', 'baseline_v2_runs.csv')); base2 = base2[base2.experiment == 'E3'].assign(setting='base')
exact(v2, base2, 'v2 re-run = original MSA 3 baseline')
exact(B['v3'], pd.read_csv(os.path.join(EV, 'rerun_capped.csv')), 'v3 = scratch dwell-fix run')
exact(B['v3T'], pd.read_csv(os.path.join(EV, 'rerun_settled_table_probe.csv')), 'v3T = scratch settled-table run')
for s in ('global_sd1', 'global_sd2', 'global_sd3'):
    f = [B[n][(B[n].setting == s) & (B[n].controller == 'NC')].sort_values('seed').surge_factor.values for n in B]
    need(np.allclose(f[0], f[1]) and np.allclose(f[0], f[2]), f'{s}: the same surge draws in all three builds')

def W(n, s, m): return B[n][B[n].setting == s].pivot(index='seed', columns='controller', values=m)[RULES]
def boot(x, y, f):
    i = np.random.default_rng(0).integers(0, len(x), (10000, len(x))); return np.percentile(f(x[i].mean(1), y[i].mean(1)), [2.5, 97.5])
def holm(ps):
    out, run = np.empty(len(ps)), 0
    for r, j in enumerate(np.argsort(ps)): run = max(run, min(1, ps[j]*(len(ps) - r))); out[j] = run
    return out
means, tests, deg = [], [], []
for n in B:
    for s in B[n].setting.unique():
        for m in MET[:1] + MET[2:]:
            w = W(n, s, m); means.append(dict(build=n, setting=s, metric=m, **w.mean().to_dict()))
            if m == 'unfinished': continue
            fp = friedmanchisquare(*[w[c] for c in RULES]).pvalue
            ps = holm([1.0 if (w[a] == w[b]).all() else wilcoxon(w[b], w[a]).pvalue for a, b in PAIRS])
            for (a, b), p in zip(PAIRS, ps):
                x, y = w[a].values, w[b].values; ok = x.mean() != 0
                lo, hi = boot(x, y, lambda p_, q: (q/p_ - 1)*100) if ok else (np.nan, np.nan)
                tests.append(dict(build=n, setting=s, metric=m, pair=f'{b} vs {a}', change_pct=(y.mean()/x.mean() - 1)*100 if ok else np.nan, lo=lo, hi=hi, diff=y.mean() - x.mean(), p_holm=p, friedman_p=fp, lower_in=int((y < x).sum())))
        if s != 'base':
            for m in ('cv', 'wait_s', 'travel_s'):
                b0, w = W(n, 'base', m), W(n, s, m)
                for c in RULES:
                    lo, hi = boot(b0[c].values, w[c].values, lambda p_, q: q/p_); deg.append(dict(build=n, setting=s, metric=m, controller=c, ratio=w[c].mean()/b0[c].mean(), lo=lo, hi=hi))
means, tests, deg = map(pd.DataFrame, (means, tests, deg))
for d, f in ((means, 'means.csv'), (tests, 'tests.csv'), (deg, 'degradation.csv')): d.to_csv(os.path.join(HERE, f), index=False, float_format='%.6g')
say('ALL CHECKS PASS'); log.close()
