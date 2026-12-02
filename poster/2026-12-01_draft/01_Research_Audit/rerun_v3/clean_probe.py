import sys, os, io, contextlib
D=sys.argv[1]; sys.path[:0]=[D, os.path.join(D,'simulator')]; sys.path.append(os.path.join(os.environ['SUMO_HOME'],'tools'))
import run as R
from controllers import CONTROLLERS as C
def go(c,**k):
    with contextlib.redirect_stdout(io.StringIO()): return R.simulate(C[c],seed=0,random_arrivals=False,noise=0.,label='cl'+c,**k)
print('##',os.path.basename(D))
for nm,k in (('no surge',{}),('surge sd3',dict(surge_sd=3.))):
    r=go('NC',**k); print(f"  NC clean {nm}: f={r['surge_factor']:.2f} cv {r['cv']:.3f} wait {r['wait_s']:.0f} unfinished {r['unfinished']} of {r['n_riders']} = {r['unfinished']/r['n_riders']:.0%}")
A={}
for c in ('NC','EH'):
    r=go(c,force_breakdown=(4,5)); A[c]={(x['bus'],x['stop']):x for x in r['records']}
g=lambda c,st: A[c][('b5',st)]['arrive_s']-A[c][('b3',st)]['arrive_s']
print('  b4 removed at s5: gap b3->b5 at stops 5,6,10,15,19  NC',[round(g('NC',s)) for s in (5,6,10,15,19)],' EH',[round(g('EH',s)) for s in (5,6,10,15,19)])
print('  EH smaller than NC by',[round(g('NC',s)-g('EH',s)) for s in range(6,20)],'(stops 6-19)')
for b in ('b3','b5'): print('  EH holds',b,'at control stops 0,5,10,15:',[round(A['EH'][(b,s)]['hold_s'],1) for s in (0,5,10,15)], '| b3 arrives at s5/s10/s15:' if b=='b3' else '', [round(A['EH'][(b,s)]['arrive_s']) for s in (5,10,15)] if b=='b3' else '')
