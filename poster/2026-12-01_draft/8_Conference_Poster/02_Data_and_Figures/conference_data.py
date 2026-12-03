"""Every number on the conference poster comes from here (simulator build v3T, 30 matched seeds per setting).
Reads the v3T runs, works the numbers out again, and stops if any of them disagrees with the separate audit files in
7_Poster/01_Research_Audit (rerun_v3/tests.csv, surge_split.csv, timespace_for_paper/) or with the conference paper.
Writes data/conference_numbers.json and the chart data files."""
import os, json
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..')); OUT = os.path.join(H, 'data')
# first path: Jared's thesis folder; second: the GitHub poster branch (8_Conference_Poster sits inside poster/2026-12-01_draft/)
AUD = next(p for p in (os.path.join(ROOT, '7_Poster', '01_Research_Audit'), os.path.join(ROOT, '01_Research_Audit')) if os.path.isdir(p))
SIM = next(p for p in (os.path.join(ROOT, '1_MSA3_current'), os.path.join(ROOT, '..', '1_MSA3_current')) if os.path.isdir(p))
D = pd.read_csv(os.path.join(SIM, 'shared_build_v3_table_candidate', 'results', 'all_runs.csv')); D = D[D.experiment == 'E3']
T = pd.read_csv(os.path.join(AUD, 'rerun_v3', 'tests.csv')).query("build == 'v3T'").set_index(['setting', 'metric', 'pair'])
SS = pd.read_csv(os.path.join(AUD, 'rerun_v3', 'surge_split.csv')).query("build == 'v3T'").set_index('setting')
TS = pd.read_csv(os.path.join(AUD, 'timespace_for_paper', 'timespace_clean_probe_v3T.csv'))
R = ['NC', 'FH', 'EH']; IX = np.random.default_rng(0).integers(0, 30, (10000, 30))
assert len(D) == 15*3*30 and D.groupby(['setting', 'controller']).seed.nunique().eq(30).all()
def W(s, m): w = D[D.setting == s].pivot(index='seed', columns='controller', values=m)[R]; assert w.shape == (30, 3); return w
def ci(x): return [float(v) for v in np.percentile(x, [2.5, 97.5])]
N = {'build': 'v3T', 'runs': len(D)}
# ---- A. ideal day (paper Table II) ----
A = {}
for m in ('cv', 'wait_s', 'travel_s'):
    w = W('base', m); A[m] = {'mean': w.mean().to_dict()}
    for c in ('FH', 'EH'):
        t = T.loc[('base', m, f'{c} vs NC')]; v = (w[c].mean()/w.NC.mean() - 1)*100
        assert abs(v - t.change_pct) < .02; A[m][c] = dict(change=float(v), p=float(t.p_holm))
t = T.loc[('base', 'cv', 'EH vs FH')]; A['EH_vs_FH_cv'] = dict(change=float(t.change_pct), p=float(t.p_holm))
N['ideal'] = A
# paper Table II and Section VI-A, as printed
assert [round(A['cv']['mean'][c], 3) for c in R] == [.185, .099, .102] and [round(A['wait_s']['mean'][c], 1) for c in R] == [334.7, 333.8, 328.8]
assert [round(A['travel_s']['mean'][c]) for c in R] == [1954, 2034, 1996]
assert [round(-A['cv'][c]['change'], 1) for c in ('FH', 'EH')] == [46.7, 44.6] and round(A['EH_vs_FH_cv']['change'], 1) == 3.9 and round(A['EH_vs_FH_cv']['p'], 3) == .105
assert [round(A['wait_s'][c]['change'], 1) for c in ('FH', 'EH')] == [-.3, -1.8] and [round(A['travel_s'][c]['change'], 1) for c in ('FH', 'EH')] == [4.1, 2.2]
# ---- B. holding's advantage under each condition: cut in CV against NC, with 95% bootstrap interval ----
CASES = [('base', 'Ideal day'), ('w250', '25% slowdown'), ('B1', '1 bus removed'), ('B3', '3 buses removed'), ('moderate', 'All three,\nmoderate'), ('severe', 'All three,\nsevere')]
rows = []
for s, lab in CASES:
    w = W(s, 'cv')
    for c in ('FH', 'EH'):
        cut = 100*(1 - w[c].mean()/w.NC.mean()); lo, hi = ci(100*(1 - w[c].values[IX].mean(1)/w.NC.values[IX].mean(1))); t = T.loc[(s, 'cv', f'{c} vs NC')]
        assert np.allclose([-cut, -hi, -lo], [t.change_pct, t.lo, t.hi], atol=.02), (s, c)
        rows.append(dict(case=s, label=lab, rule=c, cut_pct=cut, lo=lo, hi=hi, p_holm=float(t.p_holm), nc_cv=float(w.NC.mean()), rule_cv=float(w[c].mean())))
B = pd.DataFrame(rows); B.to_csv(os.path.join(OUT, 'fig_b_advantage.csv'), index=False)
comb = B[B.case.isin(['moderate', 'severe'])].cut_pct; assert (round(comb.min(), 1), round(comb.max(), 1)) == (3.3, 9.2)   # paper: 3.3 to 9.2 percent
N['advantage'] = {f"{r.case} {r.rule}": dict(cut=r.cut_pct, lo=r.lo, hi=r.hi, p=r.p_holm) for r in B.itertuples()}
t = T.loc[('w250', 'cv', 'EH vs FH')]; N['w250_EH_vs_FH_cv'] = dict(change=float(t.change_pct), p=float(t.p_holm)); assert round(t.change_pct, 1) == 25.3
# ---- C. corridor-wide surge: runs that actually got a surge (factor > 1), against the same seeds with no surge ----
base = W('base', 'cv').NC; baseu = W('base', 'unfinished').NC; rows = []
for k, s in enumerate(('global_sd1', 'global_sd2', 'global_sd3'), 1):
    x = D[(D.setting == s) & (D.controller == 'NC')].set_index('seed'); sv = x[x.surge_factor > 1]; z = SS.loc[s]
    assert len(sv) == 15 and abs(sv.cv.mean() - z.surged_cv) < 1e-9 and abs(base[sv.index].mean() - z.ideal_same_seeds) < 1e-9 and int((sv.cv < base[sv.index]).sum()) == z.below_ideal
    rows.append(dict(level=f'σd = {k}', setting=s, cv_no_surge=float(base[sv.index].mean()), cv_surged=float(sv.cv.mean()), lower=int(z.below_ideal), n=15, p_holm=float(z.p_holm),
                     unfinished_surged=float(sv.unfinished.mean()), unfinished_no_surge=float(baseu[sv.index].mean()), unfinished_all30=float(x.unfinished.mean()), factor_mean=float(sv.surge_factor.mean()),
                     riders_surged=float(sv.n_riders.mean()), share_unfinished=float(sv.unfinished.sum()/sv.n_riders.sum())))
C = pd.DataFrame(rows); C.to_csv(os.path.join(OUT, 'fig_c_surge.csv'), index=False)
assert [round(v, 3) for v in C.cv_surged] == [.090, .090, .106] and round(C.cv_no_surge.iloc[0], 3) == .183 and list(C.lower) == [14, 14, 13]
assert [round(v, 3) for v in C.p_holm] == [.003, .001, .010] and [round(v) for v in C.unfinished_all30] == [604, 1510, 2453]   # paper Fig. 2b
N['surge'] = C.to_dict('records')
# ---- D. breakdown example: gap between the buses on either side of the removed bus (b3 and b5), NC and EH ----
g = {c: (TS[(TS.controller == c) & (TS.bus_id == 'b5')].set_index('stop_index').arrival_s - TS[(TS.controller == c) & (TS.bus_id == 'b3')].set_index('stop_index').arrival_s) for c in ('NC', 'EH')}
G = pd.DataFrame({'stop_index': range(5, 20), 'NC_gap_s': g['NC'].loc[5:19].values, 'EH_gap_s': g['EH'].loc[5:19].values}); G.to_csv(os.path.join(OUT, 'fig_d_breakdown_gap.csv'), index=False)
assert [round(v) for v in G.set_index('stop_index').loc[[6, 19]].NC_gap_s] == [1243, 1494] and round(G.EH_gap_s.iloc[-1]) == 1330
hold = TS[(TS.controller == 'EH') & (TS.bus_id == 'b3') & (TS.hold_s > 0)][['stop_index', 'hold_s']]
N['breakdown'] = dict(nc_first=float(G.NC_gap_s.iloc[1]), nc_last=float(G.NC_gap_s.iloc[-1]), eh_last=float(G.EH_gap_s.iloc[-1]), eh_holds_b3={int(a): float(b) for a, b in hold.values})
assert N['breakdown']['eh_holds_b3'] == {10: 6.6, 15: 120.0} or {k: round(v, 1) for k, v in N['breakdown']['eh_holds_b3'].items()} == {10: 6.6, 15: 120.0}
# ---- degradation (paper Table III), waiting ratio range over the three rules ----
deg = {}
for s in ('w250', 'B1', 'B3', 'moderate', 'severe', 'global_sd3'):
    r = [W(s, 'wait_s')[c].mean()/W('base', 'wait_s')[c].mean() for c in R]; deg[s] = [float(min(r)), float(max(r))]
N['waiting_ratio'] = deg
assert [round(v, 2) for v in deg['moderate']] == [3.33, 3.42] and [round(v, 2) for v in deg['severe']] == [4.43, 4.53]
json.dump(N, open(os.path.join(OUT, 'conference_numbers.json'), 'w', encoding='utf8'), indent=1, default=float)
print('all numbers match the audit files and the paper'); print(B.round(1).to_string()); print(C.round(3).to_string())
