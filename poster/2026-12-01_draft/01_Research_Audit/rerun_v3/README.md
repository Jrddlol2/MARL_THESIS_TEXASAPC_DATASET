# rerun_v3: build comparison used by the poster audit

Results from re-running the 20-stop synthetic corridor (not Route 801) in three simulator builds:

- **v2**: the MSA 3 build, which still has the dwell bug.
- **v3**: v2 with only the dwell bug fixed. It uses the old travel-time table. The poster uses this build.
- **v3T**: v3 with the re-measured travel-time table.

There are 30 matched seeds for each setting and rule.

| File | What it holds |
|---|---|
| `means.csv` | Average results for each build, setting and rule |
| `tests.csv` | Paired tests: % change with bootstrap 95% interval, Holm-corrected Wilcoxon p, and Friedman p |
| `degradation.csv` | Each rule's result in each stress case divided by its ideal-day result, with 95% interval |
| `surge_split.csv` | Global surge settings using only the 15 runs per level that actually got a surge |
| `checks.txt` | Run counts and checks that the builds match the earlier runs (all pass) |
| `show_output.txt` | Readable summary of `means.csv` and `tests.csv` |
| `extra_v3T_checks.txt`, `clean_probe_output.txt` | Extra checks: light rain, the EH-vs-FH gap, local surge, and surge and breakdown examples |

The scripts need the simulator folders (`shared_build_v2`, `shared_build_v3`, `shared_build_v3_table_candidate` and `disturbance_reference`) and `../evidence/`. Those are not in this repository. The CSV and TXT outputs are the results as they were run on 1 December 2026.

**EH caution:** in v3, Even Headway (EH) reads the outdated travel-time table directly. EH results from v3 should not be reported as findings.
