"""Writes timespace_clean_probe_v3T.csv: the clean breakdown run behind the poster's F5 and clean_probe_output.txt,
for No Control (NC) and Even Headway (EH), all buses and stops. Build v3T. One run each: seed 0, no random rider
arrivals, no travel-time noise, bus b4 removed at stop index 5 (the 6th stop). Same call as poster_data.py."""
import os, sys, io, contextlib
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P7 = os.path.abspath(os.path.join(H, '..', '..'))
DIR = os.path.join(P7, '..', '1_MSA3_current', 'shared_build_v3_table_candidate')
sys.path[:0] = [DIR, os.path.join(DIR, 'simulator')]; sys.path.append(os.path.join(os.environ['SUMO_HOME'], 'tools'))
import run as R
from controllers import CONTROLLERS as C
out = []
for c in ('NC', 'EH'):
    with contextlib.redirect_stdout(io.StringIO()):
        r = R.simulate(C[c], seed=0, random_arrivals=False, noise=0., label='timespace' + c, force_breakdown=(4, 5))
    x = pd.DataFrame(r['records']).rename(columns={'bus': 'bus_id', 'stop': 'stop_index', 'arrive_s': 'arrival_s', 'depart_s': 'departure_s'})
    x.insert(0, 'controller', c); out.append(x)
d = pd.concat(out)[['controller', 'bus_id', 'stop_index', 'arrival_s', 'departure_s', 'hold_s']].sort_values(['controller', 'bus_id', 'stop_index'])
# checks: NC is the poster's F5 run, and the b3-to-b5 gaps are the ones in clean_probe_output.txt
f5 = pd.read_csv(os.path.join(P7, '03_Figure_Redesigns', 'data', 'fig5_example_run.csv'))
nc = d[d.controller == 'NC']; assert len(nc) == len(f5) and (nc.sort_values(['bus_id', 'stop_index']).arrival_s.values == f5.sort_values(['bus', 'stop']).arrive_s.values).all(), 'NC run differs from poster F5'
gap = lambda c, s: d[(d.controller == c) & (d.bus_id == 'b5') & (d.stop_index == s)].arrival_s.iloc[0] - d[(d.controller == c) & (d.bus_id == 'b3') & (d.stop_index == s)].arrival_s.iloc[0]
G = {c: [round(gap(c, s)) for s in (5, 6, 10, 15, 19)] for c in ('NC', 'EH')}
assert G == {'NC': [1202, 1243, 1329, 1421, 1494], 'EH': [1202, 1243, 1329, 1412, 1330]}, G
d.to_csv(os.path.join(H, 'timespace_clean_probe_v3T.csv'), index=False)
print('rows', len(d), {c: len(d[d.controller == c]) for c in ('NC', 'EH')}, 'gaps b3->b5 at stops 5,6,10,15,19:', G)
