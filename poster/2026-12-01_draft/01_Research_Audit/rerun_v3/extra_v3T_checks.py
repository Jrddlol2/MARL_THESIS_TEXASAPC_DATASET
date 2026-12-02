"""Checks not in compare_builds.py, for all three builds:
 1 light rain (w030) vs ideal, per rule and metric: paired Wilcoxon, Holm over the 3 rules
 2 does EH's CV grow more than FH's at 25% slowdown? difference in ratios, seed bootstrap
 3 NC local surge CV vs ideal: paired Wilcoxon, Holm over the 3 levels
 4 riders unfinished as a share of demand by global surge level (NC)"""
import os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
H=os.path.dirname(os.path.abspath(__file__)); M3=os.path.join(H,'..','..','..','1_MSA3_current')
B={'v3':pd.read_csv(os.path.join(M3,'shared_build_v3','results','all_runs.csv')),'v3T':pd.read_csv(os.path.join(M3,'shared_build_v3_table_candidate','results','all_runs.csv'))}
import glob
B['v2']=pd.concat([pd.read_csv(os.path.join(H,'..','evidence','rerun_asis.csv'))]+[pd.read_csv(f) for f in glob.glob(os.path.join(M3,'disturbance_reference','results','reference_*.csv'))]).drop_duplicates(['setting','controller','seed'])
def holm(p):
    p=np.array(p); o=np.argsort(p); a=np.empty(len(p)); r=0
    for k,j in enumerate(o): r=max(r,min(1,p[j]*(len(p)-k))); a[j]=r
    return a
for n in ('v2','v3','v3T'):
    d=B[n]; g=lambda s,c,m:d[(d.setting==s)&(d.controller==c)].set_index('seed')[m].sort_index()
    print('=====',n)
    for m in ('wait_s','travel_s','cv'):
        p=[wilcoxon(g('w030',c,m),g('base',c,m)).pvalue for c in ('NC','FH','EH')]
        print('1 w030',m,[f"{c} x{g('w030',c,m).mean()/g('base',c,m).mean():.3f} p={q:.2g}" for c,q in zip(('NC','FH','EH'),holm(p))])
    rng=np.random.default_rng(0); ix=rng.integers(0,30,(10000,30)); f=lambda c:(g('w250',c,'cv').values[ix].mean(1)/g('base',c,'cv').values[ix].mean(1))
    r=lambda c:g('w250',c,'cv').mean()/g('base',c,'cv').mean(); dd=f('EH')-f('FH'); print('2 EH-FH ratio diff %.3f [%.3f, %.3f]'%(r('EH')-r('FH'),*np.percentile(dd,[2.5,97.5])))
    ls=('local_10','local_20','local_50'); p=holm([wilcoxon(g(s,'NC','cv'),g('base','NC','cv')).pvalue for s in ls])
    print('3 local',[f"{s} x{g(s,'NC','cv').mean()/g('base','NC','cv').mean():.2f} p={q:.2g}" for s,q in zip(ls,p)])
    if n=='v3': print(d.columns.tolist())
