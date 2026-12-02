import pandas as pd, numpy as np
M=pd.read_csv('means.csv'); T=pd.read_csv('tests.csv'); D=pd.read_csv('degradation.csv')
t=lambda b,s,m,p:T[(T.build==b)&(T.setting==s)&(T.metric==m)&(T.pair==p)].iloc[0]
f=lambda r:f"{r.change_pct:+.1f}% [{r.lo:+.1f},{r.hi:+.1f}] p={r.p_holm:.2g}"
for m in ('cv','wait_s','travel_s','hold_total_s'):
    print('\n##',m)
    for s in ('base','w030','w250','B1','B3','moderate','severe'):
        for b in ('v2','v3','v3T'):
            x=M[(M.build==b)&(M.setting==s)&(M.metric==m)].iloc[0]
            print(f"{s:9}{b:4}{x.NC:8.3f}{x.FH:9.3f}{x.EH:9.3f} | FH/NC {f(t(b,s,m,'FH vs NC')):36} EH/NC {f(t(b,s,m,'EH vs NC')):36} EH/FH {f(t(b,s,m,'EH vs FH'))}" if m!='hold_total_s' else f"{s:9}{b:4} FH {x.FH:.0f} EH {x.EH:.0f}  EH/FH {f(t(b,s,m,'EH vs FH'))}")
print('\n## surge NC/FH/EH cv and NC unfinished')
for s in ('global_sd1','global_sd2','global_sd3','local_10','local_20','local_50'):
    for b in ('v2','v3','v3T'):
        x=M[(M.build==b)&(M.setting==s)].set_index('metric'); w=D[(D.build==b)&(D.setting==s)&(D.metric=='wait_s')]
        print(f"{s:11}{b:4} cv {x.loc['cv','NC']:.3f} {x.loc['cv','FH']:.3f} {x.loc['cv','EH']:.3f} | wait x{w.ratio.min():.2f}-{w.ratio.max():.2f} | unfinished {[round(x.loc['unfinished',c],1) for c in ('NC','FH','EH')]}")
print('\n## degradation wait / cv (NC,FH,EH)')
for s in ('w030','w250','B1','B3','moderate','severe'):
    for b in ('v2','v3','v3T'):
        g=lambda m:[round(D[(D.build==b)&(D.setting==s)&(D.metric==m)&(D.controller==c)].ratio.iloc[0],3) for c in ('NC','FH','EH')]
        u=M[(M.build==b)&(M.setting==s)&(M.metric=='unfinished')].iloc[0]
        print(f"{s:9}{b:4} wait {g('wait_s')} cv {g('cv')} unfinished {[round(u[c],1) for c in ('NC','FH','EH')]}")
