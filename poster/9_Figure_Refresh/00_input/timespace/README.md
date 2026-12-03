# Time-space data for the conference paper (build v3T)

`timespace_clean_probe_v3T.csv` holds every bus's arrival and departure at every stop for one clean breakdown run, under No Control (NC) and Even Headway (EH).
Khalil asked for it on 2 December 2026.

**The run:** simulator build v3T (`shared_build_v3_table_candidate`), seed 0, no random rider arrivals and no travel-time noise.
Bus b4 is removed at stop index 5, which is stop 6 on the poster. This is the same call as `poster_data.py` and `rerun_v3/clean_probe.py`.

**Columns:**

| Column | Meaning |
|---|---|
| `controller` | NC or EH |
| `bus_id` | b0 to b9 |
| `stop_index` | 0 to 19. Add 1 for the poster's stop number. |
| `arrival_s` | Simulation seconds |
| `departure_s` | Simulation seconds |
| `hold_s` | Holding time at that stop, in seconds |

Each controller has 186 rows: 9 buses × 20 stops, plus 6 rows for b4.
b4 is removed at stop index 5, so it has no departure there. Those are the only 2 empty cells.

**Checks the script runs before writing the file:**
- The NC run is identical to the poster's F5 data (`03_Figure_Redesigns/data/fig5_example_run.csv`).
- The gaps from b3 to b5 at stop indexes 5, 6, 10, 15 and 19 match `rerun_v3/clean_probe_output.txt`:

  | Controller | Gaps (s) |
  |---|---|
  | NC | 1202, 1243, 1329, 1421, 1494 |
  | EH | 1202, 1243, 1329, 1412, 1330 |

- The simulator files were unchanged after the run.

To make it again, run `python make_timespace_csv.py`. It needs SUMO and the v3T simulator folder, which aren't in the GitHub repo.
