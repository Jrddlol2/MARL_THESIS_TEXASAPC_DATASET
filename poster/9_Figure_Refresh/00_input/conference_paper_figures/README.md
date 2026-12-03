# Conference paper figures

Everything needed to regenerate the four figures in
*When Regularity Misleads: Evaluating Bus Holding Control Under Non-Ideal
Operating Conditions*. Self-contained: no files outside this folder are read.

Build **v3T** (dwell fix plus the re-measured travel-time table), chosen by
the group on 2 December 2026.

## Figures

| Paper | File | Produced by |
|-------|------|-------------|
| Fig. 1 | `results/paper_v3T/fig_surge_shapes.png` | `make_surge_map.py` → written as `results/slides/fig_surge_map.png`, then copied |
| Fig. 2 | `results/paper_v3T/fig_surge_v3T.png` | `make_paper_figures_v3T.py`, `fig_surge()` |
| Fig. 3 | `results/paper_v3T/fig_surge_split_v3T.png` | `make_paper_figures_v3T.py`, `fig_split()` |
| Fig. 4 | `results/paper_v3T/fig_degradation_v3T.png` | `make_paper_figures_v3T.py`, `fig_degradation()` |

## To regenerate

    py make_surge_map.py
    py make_paper_figures_v3T.py
    copy results\slides\fig_surge_map.png results\paper_v3T\fig_surge_shapes.png

Needs only `numpy` and `matplotlib`. SUMO is **not** required — no simulation
is re-run here; Figs. 2–4 read result CSVs and Fig. 1 is a methodology
diagram. Output is deterministic: all four reproduce byte-identical to the
images embedded in the paper.

## What is here

    make_surge_map.py           Fig. 1 -- the two demand-surge shapes
    make_paper_figures_v3T.py   Figs. 2-4 -- results, read from rerun_v3/
    make_figures.py             shared palette (INK, GREY, ACCENT, C_NC, C_FH)

    simulator/params.py         ARRIVALS_PER_MIN, N_BUSES, bus_depart()
    simulator/passengers.py     LOCAL_T0/T1, LOCAL_BLOCK, local_surge_stops()
    simulator/seeds.py          stream() -- the per-run RNG streams

    rerun_v3/means.csv          per-setting means, all three builds
    rerun_v3/degradation.csv    ratios vs undisturbed, with bootstrap CIs
    rerun_v3/surge_split.csv    surged runs only, vs the same seeds undisturbed

The CSVs carry all three audited builds; both scripts filter to `build ==
"v3T"`.

## Note for the defence

Fig. 1 does not hard-code its surge factor. `make_surge_map.py` calls
`seeds.stream(0, "surge")` and draws f from the same stream the run set uses,
at sigma_d = 3, giving **f = 3.826**. If a panellist asks where 3.8 came from,
the answer is `simulator/seeds.py`, not the figure script. The local-event
stops `[7, 8, 11]` come the same way, from `local_surge_stops(0)`.
