"""Checks for the v3 dwell fix.   python check_fix.py <path to a COPY of the v2 simulator build>
1. The boarding rule on its own (full, empty, people getting off, already boarded).
2. With light demand no bus fills, so v3 must give exactly the v2 result.
3. On the ideal day buses do fill, so v3 must differ from v2."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = r'''
import sys, os, io, json, contextlib
D = sys.argv[1]; sys.path[:0] = [D, os.path.join(D, "simulator")]; sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import run as R
from controllers import CONTROLLERS as C
out = {}
for name, rate in (("light", 0.5), ("ideal", 1.0)):
    for c in ("NC", "FH", "EH"):
        for s in range(3):
            with contextlib.redirect_stdout(io.StringIO()):
                r = R.simulate(C[c], seed=s, random_arrivals=True, noise=0.10, arrivals_per_min=rate, label=f"chk{name}{c}")
            out[f"{name} {c} {s}"] = [r[k] for k in ("cv", "wait_s", "hold_total_s", "travel_s", "unfinished")]
print("RESULT" + json.dumps(out))
'''
def results(path):
    p = subprocess.run([sys.executable, "-c", CODE, path], capture_output=True, text=True)
    if "RESULT" not in p.stdout:
        sys.exit(f"could not run {path}:\n{p.stderr[-1500:]}")
    return json.loads(p.stdout.split("RESULT")[1])

if __name__ == "__main__":
    sys.path[:0] = [HERE, os.path.join(HERE, "simulator")]; sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
    from run import riders_boarding as rb
    #        waiting, already, onboard, to get off, seats -> expected
    cases = [((10, 0, 20, 0, 55), 10), ((10, 0, 55, 0, 55), 0), ((10, 0, 50, 0, 55), 5), ((10, 0, 55, 4, 55), 4),
             ((10, 3, 53, 0, 55), 5), ((0, 2, 30, 1, 55), 2), ((5, 0, 57, 0, 55), 0)]
    for args, want in cases:
        assert rb(*args) == want, (args, want, rb(*args))
    print(f"1. boarding rule: {len(cases)} of {len(cases)} cases pass")
    new, old = results(HERE), results(sys.argv[1])
    light, ideal = [k for k in new if k.startswith("light")], [k for k in new if k.startswith("ideal")]
    same = sum(new[k] == old[k] for k in light); diff = sum(new[k] != old[k] for k in ideal)
    print(f"2. light demand: {same} of {len(light)} runs identical to v2")
    print(f"3. ideal day: {diff} of {len(ideal)} runs differ from v2 (buses fill)")
    assert same == len(light) and diff > 0, "CHECK FAILED"
    print("ALL CHECKS PASS")
