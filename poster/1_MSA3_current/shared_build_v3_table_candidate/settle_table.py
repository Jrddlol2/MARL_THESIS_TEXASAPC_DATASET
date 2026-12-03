"""settle_table.py -- CANDIDATE ONLY. Re-measure the typical travel times (net/tt.json).

tt.json sets when riders start to arrive at each stop and how EH predicts the bus behind.
It is measured in a clean NC run, and that run also uses the table. So we repeat the
measurement until the table stops changing (by less than 0.05 s)."""
import contextlib, io, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "simulator")]; sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
import run as R
NET = os.path.dirname(R.TT_FILE)
shutil.copy(os.path.join(NET, "tt_old_v2.json"), R.TT_FILE)           # always start from the old table
old = json.load(open(R.TT_FILE))
for i in range(1, 21):
    with contextlib.redirect_stdout(io.StringIO()):
        new = R.measure_tt(save=True)
    change = max(abs(a - b) for a, b in zip(new, old)); old = new
    print(f"round {i}: last stop {new[-1]:.1f} s, biggest change {change:.2f} s")
    if change < 0.05:
        print("settled"); break
else:
    sys.exit("the table did not settle in 20 rounds")
