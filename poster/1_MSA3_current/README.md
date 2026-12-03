# Simulator builds used by the posters and the conference paper

Pushed on 3 Dec 2026 so that anyone can re-run or re-check the numbers, not only Jared.

- `shared_build_v3_table_candidate/` is build **v3T**, the one in use: full simulator code, network files and
  `results/all_runs.csv` (1,353 runs). See its README for how to run it (needs SUMO) and what each column means.
- `shared_build_v3/results/` holds only the **v3** runs (`all_runs.csv`, same columns) for the build comparison.
  The v3 simulator differs from v3T only in `simulator/net/tt.json` (v3 uses `tt_old_v2.json`).

The folder sits here, outside `2026-12-01_draft/`, because the audit scripts in
`2026-12-01_draft/01_Research_Audit/rerun_v3/` and the conference poster's `conference_data.py` look for it at
`../1_MSA3_current/` relative to the draft folder, as on Jared's computer.
