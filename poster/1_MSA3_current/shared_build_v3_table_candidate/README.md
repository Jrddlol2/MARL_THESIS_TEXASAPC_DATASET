# Build v3T: v3 with a new travel-time table (1 Dec 2026)

**In use since 2 Dec 2026.** The thesis poster, the conference poster and the conference paper all use this build.
(The folder name still says `table_candidate` because the poster and audit scripts read it by that name.)

This uses the same simulator and controllers as `../shared_build_v3`. The simulator input that changed is
`simulator/net/tt.json`. The old table came with v2 and was already out of date. It says a bus reaches the
last stop in 1,758 s; the new one says 1,896 s. The old table is saved as `simulator/net/tt_old_v2.json`.

The table sets when riders start and stop arriving at each stop. EH also uses it to predict when the next
bus will arrive. The table comes from a clean NC run that also uses the table, so `settle_table.py` repeats
the measurement until it stops changing (by less than 0.05 s). Both v2 and v3 settle on the same last-stop time.

    python settle_table.py     # rebuilds the new table from the old one
    python run_all.py          # all 1,353 runs (about 23 min)

Needs SUMO (run on Eclipse SUMO 1.27.1, Python 3.12) with `SUMO_HOME` set. `results/run_info.json` records the
versions and the md5 of every input file used for the run in `results/all_runs.csv`.

## Columns in `results/all_runs.csv`

One row per run. `experiment` E1 = 3 clean check runs, E3 = 15 settings x 3 rules x 30 seeds = 1,350 runs.

| Column | Meaning |
|---|---|
| `cv` | Headway CV (the headline measure) |
| `wait_s`, `travel_s`, `hold_total_s` | Average waiting (finished trips only), average bus trip time, total holding |
| `unfinished` | Rider trips not finished when the run ends |
| `n_riders` | Riders generated in the run (the denominator for an unfinished-trip share) |
| `surge_factor` | Demand multiplier drawn for the run; `> 1` means the run actually got a surge |
| `slowdown`, `buses_removed`, `riders_moved` | Weather slowdown, breakdowns, and riders moved off a removed bus |

Dwell time per stop is computed during each run (`simulator/run.py`, boarding is capped at free seats) but is
not saved, so checking the full-bus explanation directly needs a re-run with dwell logging added.
