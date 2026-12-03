"""run_all.py -- every test-corridor case for this build, seeds 0-29, NC / FH / EH.

    python run_all.py              # all CPU cores but three
    python run_all.py --jobs 6

Writes results/all_runs.csv and results/run_info.json. A failed SUMO connection is retried
(same seed, so the result is the same). The script stops with an error if any run is missing.
Surge uses the MSA 3 method (one factor for the whole corridor), which is still under review.
"""
import contextlib, csv, hashlib, io, json, os, platform, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
if "SUMO_HOME" not in os.environ:
    sys.exit("SUMO_HOME is not set")
sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
sys.path[:0] = [HERE, os.path.join(HERE, "simulator")]
import run as R  # noqa: E402
from controllers import CONTROLLERS  # noqa: E402

CASES = {"base": {}, "w030": dict(weather_slowdown=.03), "w075": dict(weather_slowdown=.075),
         "w100": dict(weather_slowdown=.10), "w250": dict(weather_slowdown=.25),
         "B1": dict(breakdowns=1), "B3": dict(breakdowns=3),
         "global_sd1": dict(surge_sd=1.), "global_sd2": dict(surge_sd=2.), "global_sd3": dict(surge_sd=3.),
         "local_10": dict(local_surge=10), "local_20": dict(local_surge=20), "local_50": dict(local_surge=50),
         "moderate": dict(surge_sd=2., weather_slowdown=.10, breakdowns=1),
         "severe": dict(surge_sd=3., weather_slowdown=.25, breakdowns=3)}
COLS = ["experiment", "setting", "controller", "seed", "cv", "cv_stop_mean", "wait_s", "hold_total_s",
        "travel_s", "unfinished", "surge_factor", "surge_stops", "slowdown", "n_riders", "buses_removed",
        "riders_moved", "attempts"]


def one(task):
    exp, setting, ctrl, seed = task
    kw = dict(random_arrivals=False, noise=0.0) if exp == "E1" else dict(random_arrivals=True, noise=0.10, **CASES[setting])
    for attempt in range(1, 7):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                res = R.simulate(CONTROLLERS[ctrl], seed=seed, label=f"{setting}{ctrl}", **kw)
            return {"experiment": exp, "setting": setting, "controller": ctrl, "seed": seed, "attempts": attempt,
                    **{k: res[k] for k in COLS[4:-1]}}
        except (R.traci.exceptions.FatalTraCIError, OSError) as err:   # dropped connection to SUMO
            last = err
            with contextlib.suppress(Exception):
                R.traci.close()
            time.sleep(attempt)
    raise RuntimeError(f"{task} failed 6 times: {last!r}")


def main():
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else max(1, os.cpu_count() - 3)
    tasks = [("E1", "clean", c, 0) for c in CONTROLLERS] + [("E3", s, c, k) for s in CASES for c in CONTROLLERS for k in range(30)]
    out = os.path.join(HERE, "results"); os.makedirs(out, exist_ok=True)
    final, part = os.path.join(out, "all_runs.csv"), os.path.join(out, "all_runs.partial.csv")
    if os.path.exists(final):
        sys.exit(f"{final} already exists; move it first so nothing is overwritten")
    t0, n, retried = time.time(), 0, 0
    with Pool(jobs) as pool, open(part, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
        for row in pool.imap(one, tasks):          # fixed order, so the file is the same every time
            w.writerow(row); f.flush(); n += 1; retried += row["attempts"] > 1
    if n != len(tasks):
        sys.exit(f"only {n} of {len(tasks)} runs finished")
    os.replace(part, final)
    md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
    files = ["controllers.py", "run_all.py"] + ["simulator/" + x for x in ("run.py", "params.py", "passengers.py", "seeds.py")] + \
            ["simulator/net/" + x for x in ("corridor.net.xml", "busstops.add.xml", "vtype.add.xml", "tt.json")]
    json.dump(dict(finished=time.strftime("%Y-%m-%d %H:%M"), runs=n, runs_retried=retried, minutes=round((time.time() - t0) / 60, 1),
                   python=platform.python_version(), sumo=os.popen(f'"{R.checkBinary("sumo")}" --version').readline().strip(),
                   md5={k: md5(os.path.join(HERE, k)) for k in files}), open(os.path.join(out, "run_info.json"), "w"), indent=1)
    print(f"DONE {n} of {len(tasks)} runs, {retried} retried, {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
