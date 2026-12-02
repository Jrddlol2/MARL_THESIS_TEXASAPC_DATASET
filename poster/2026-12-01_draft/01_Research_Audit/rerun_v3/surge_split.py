"""NC headway CV in surge runs: runs with no surge (factor = 1) vs runs with a surge, against the ideal day.
Paired test: each surged run vs the same seed's ideal-day run (15 pairs per level). Holm over the 9 tests."""
import os, numpy as np, pandas as pd
from scipy.stats import wilcoxon
H=os.path.dirname(os.path.abspath(__file__)); M3=os.path.join(H,'..','..','..','1_MSA3_current')
B={n:pd.read_csv(os.path.join(M3,d,'results','all_runs.csv')) for n,d in (('v3','shared_build_v3'),('v3T','shared_build_v3_table_candidate'))}
B['v2']=pd.concat([pd.read_csv(os.path.join(H,'..','evidence','rerun_asis.csv')),pd.read_csv(os.path.join(M3,'disturbance_reference','results','reference_surge.csv'))])
rows=[]
for n in ('v2','v3','v3T'):
    d=B[n]; d=d[d.controller=='NC']; b=d[d.setting=='base'].set_index('seed').cv
    for s in ('global_sd1','global_sd2','global_sd3'):
        x=d[d.setting==s].set_index('seed'); hit=x[x.surge_factor>1]
        rows.append(dict(build=n,setting=s,ideal_same_seeds=b[hit.index].mean(),surged_cv=hit.cv.mean(),n=len(hit),below_ideal=int((hit.cv<b[hit.index]).sum()),no_surge_runs_cv=x[x.surge_factor==1].cv.mean(),all_runs_cv=x.cv.mean(),p=wilcoxon(hit.cv,b[hit.index]).pvalue))
R=pd.DataFrame(rows); o=np.argsort(R.p.values); adj=np.empty(len(R)); run=0
for k,j in enumerate(o): run=max(run,min(1,R.p.values[j]*(len(R)-k))); adj[j]=run
R['p_holm']=adj; R.to_csv(os.path.join(H,'surge_split.csv'),index=False); print(R.round(4).to_string())
