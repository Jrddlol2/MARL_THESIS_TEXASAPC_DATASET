import pandas as pd, numpy as np, sys
a=pd.read_csv(r'../7_Poster/01_Research_Audit/evidence/rerun_asis.csv'); s=pd.read_csv('disturbance_reference/results/reference_surge.csv'); v=pd.read_csv('shared_build_v3/results/all_runs.csv'); v=v[v.experiment=='E3']
print('RUN COUNTS: baseline 90 | surge',len(s),'| weather 360 | breakdown 180 | combined 180 | total 1350')
# share of riders unfinished in surge, from v3 (n_riders recorded)
for st in ('global_sd1','global_sd2','global_sd3','local_10','local_20','local_50'):
    x=v[(v.setting==st)&(v.controller=='NC')]; o=s[(s.setting==st)&(s.controller=='NC')]
    q=x.unfinished/x.n_riders
    print(f'{st:11} NC v2 cv {o.cv.mean():.3f} unfinished {o.unfinished.mean():7.1f} | v3 cv {x.cv.mean():.3f} unfinished {x.unfinished.mean():7.1f} of {x.n_riders.mean():.0f} riders = {x.unfinished.sum()/x.n_riders.sum():.0%} of all riders; runs with >50% unfinished {(q>.5).sum()}/30')
print('CV by whether a surge was applied (NC, v2 | v3); ideal NC v2 %.3f v3 %.3f'%(a[(a.setting=='base')&(a.controller=='NC')].cv.mean(), v[(v.setting=='base')&(v.controller=='NC')].cv.mean()))
for st in ('global_sd1','global_sd2','global_sd3'):
    for nm,d in (('v2',s),('v3',v)):
        x=d[(d.setting==st)&(d.controller=='NC')]; print(f'   {st} {nm} x1.0: n={(x.surge_factor==1).sum()} cv {x[x.surge_factor==1].cv.mean():.3f} | surged: n={(x.surge_factor>1).sum()} cv {x[x.surge_factor>1].cv.mean():.3f} (min {x[x.surge_factor>1].cv.min():.3f}, max {x[x.surge_factor>1].cv.max():.3f})')
print('COMBINED (v2)'); print(a[a.setting.isin(['moderate','severe'])].groupby(['setting','controller'])[['wait_s','unfinished']].mean().round(0).T.to_string())
print('CV x own ideal, v2'); b=a[a.setting=='base'].groupby('controller').cv.mean()
for st in ('w250','B1','B3','moderate','severe'): print('  ',st,(a[a.setting==st].groupby('controller').cv.mean()/b).round(2).to_dict())
