import sys, os, io, contextlib, re, xml.etree.ElementTree as ET
D=sys.argv[1]; sys.path[:0]=[D, os.path.join(D,'simulator')]; sys.path.append(os.path.join(os.environ['SUMO_HOME'],'tools'))
import run as R
from controllers import CONTROLLERS as C
keep={}
orig=R._measure
def m(arrive,depart,hold_at,hold_total,tripinfo):
    root=ET.parse(tripinfo).getroot(); keep['p']=[(p.get('id'),[(r.get('arrival'),r.get('waitingTime'),r.get('vehicle')) for r in p.iter('ride')]) for p in root.iter('personinfo')]
    return orig(arrive,depart,hold_at,hold_total,tripinfo)
R._measure=m
moved_in=[]
orig2=R._remove_broken_bus
def rb(b,st):
    ids=list(R.traci.vehicle.getPersonIDList(b)); ds=[R.traci.person.getStage(p).destStop for p in ids]; moved_in.append((b,st,ids,ds)); return orig2(b,st)
R._remove_broken_bus=rb
for name,kw in (('clean b4 s5',dict(random_arrivals=False,noise=0.,force_breakdown=(4,5))),('random seed 1, 1 bus',dict(random_arrivals=True,noise=.1,breakdowns=1)),('random seed 1, 3 buses',dict(random_arrivals=True,noise=.1,breakdowns=3))):
    moved_in.clear(); seed=0 if 'clean' in name else 1
    with contextlib.redirect_stdout(io.StringIO()): r=R.simulate(C['NC'],seed=seed,label='bd',**kw)
    P=dict(keep['p']); on=[(i,d,f's{st}') for b,st,ids,ds in moved_in for i,d in zip(ids,ds)]
    here=[i for i,d,s in on if d==s]; trans=[i for i,d,s in on if d!=s]
    f=lambda i:P.get(i)
    print(f"{name}: riders in scenario {r['n_riders']}, personinfo records {len(P)} | on broken bus {len(on)} (getting off there {len(here)}, transferred {len(trans)}) | riders_moved {r['riders_moved']} | unfinished {r['unfinished']}")
    print('   originals of transferred riders, (arrival) values:',sorted({str([x[0] for x in (f(i) or [])]) for i in trans})[:4],'in records:',sum(i in P for i in trans))
    mv=[P.get('moved_'+i) for i in trans]; print('   new moved_ records found:',sum(x is not None for x in mv),'finished:',sum(bool(x) and float(x[0][0])>=0 for x in mv),'| their new wait (s), first 4:',[x[0][1] for x in mv if x][:4])
    print('   riders whose stop it was, in records:',sum(i in P for i in here),[f(i) for i in here][:2])
