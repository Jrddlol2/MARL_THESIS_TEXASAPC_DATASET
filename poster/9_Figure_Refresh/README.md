# Figure refresh (3 Dec 2026): one look for the paper and the poster

**Look only.** Every figure plots the same numbers as before; `check_figures.py` checks this against the source files.
The style is modelled on Wang & Sun (2023, IEEE T-ITS and TR-C 155):
- a full box frame with ticks pointing in, and no gridlines;
- no titles inside the figures;
- points with capped 95% interval bars;
- one muted color **and** one marker shape per rule.

| Rule | Color | Marker |
|---|---|---|
| No Control (NC) | dark gray `#555555` | square |
| Forward Headway (FH) | muted blue `#3B75AF` | circle |
| Even Headway (EH) | muted orange `#E1812C` | triangle |
| Comparison condition (for example "same seeds, no surge") | open marker or light gray `#B5B5B5` | |
| Reference lines | gray `#8C8C8C`, dashed | |

Times New Roman everywhere (the paper's body font; changed from Arial on 3 Dec).
- **Paper:** 3.35 in wide (IEEE column), 7 pt ticks and 8 pt labels.
- **Poster:** drawn at the placed A1 size, text at least 20 pt.

The subscript *d* in σ_d is set at 70% of its label, as in normal typesetting.

## Simplified (3 Dec, second pass)

- Panel letters are plain, not bold; legends use the tick size.
- No numbers printed inside the plots: values go in the caption or the poster text. Reference lines are named in the legend.
- Fig. 1 is one panel with three lines instead of two panels. Fig. 2 has no divider line.
- Poster: the 47%/45%, 4,904 and 24.9/22.2 labels were removed; the poster text already gives them.
- Fig. 4 (trajectories, from `00_input/timespace/timespace_clean_probe_v3T.csv`) added in the same style; the waiting-time chart is now Fig. 5, as in the paper.
- Method diagram redrawn as a plain block diagram (square boxes, black lines, one font).

## Files

- `paper/out/`: `fig1_surge_shapes`, `fig2_surge_nc`, `fig3_surged_runs`, `fig4_breakdown_trajectories`, `fig5_waiting_ratio` (numbered as in the paper). Each comes as a PDF (vector), a 600 dpi PNG (for Word) and an SVG.
- `poster/out/`: `M_workflow`, `R_advantage`, `R_surge`, `R_breakdown`, with the same names and sizes as `8_Conference_Poster/02_Data_and_Figures/exports/`. To use them on the poster, copy them over and rebuild.
- `checks/`: `contact_sheet.png`, plus grayscale and deuteranopia versions, and `check_report.txt` (40/40 pass).

## Rebuild

```powershell
python paper/make_paper_figures.py
```

```powershell
python poster/make_poster_figures.py
```

```powershell
python check_figures.py
```

`b3_figstyle.py` is the one style file. Copy it into `paper/` and `poster/` after any change; the checker confirms the three copies match.

## Suggested captions (stats belong here, not in the image)

- **Fig. 1.** Rider arrivals per stop under the two demand-surge shapes. Corridor-wide surge: the arrival rate at every stop is multiplied by a factor *f* drawn once per run (seed 0 at σ_d = 3 shown: *f* = 3.8, 38 riders per 10 min). Local event: *X* = 50 extra riders per 10 min at three stops for one hour (60 per 10 min). Gray: normal demand, 10 riders per 10 min.
- **Fig. 2.** No-control results under demand surges, averaged over 30 runs per level: (a) headway CV (dashed: undisturbed day, 0.185); (b) incomplete passenger trips per run.
- **Fig. 3.** Headway CV in the 15 runs per level that received a corridor-wide surge (filled), against the same seeds without a surge (open), under no control. The surged run had the lower CV in 14, 14 and 13 of 15 pairs (Holm-adjusted *p* = .003, .001, .010).
- **Fig. 4.** Bus trajectories in the clean breakdown run: (a) no control, (b) even headway. Bus 5 is withdrawn at stop 6 (×); the shaded band is the gap between the buses either side of it, which reaches 20.7 min at stop 7 and 24.9 min at the last stop under no control, against 22.2 min under even headway.
- **Fig. 5.** Average waiting time in each disturbance relative to the undisturbed day, by controller. Bars: 95% bootstrap intervals over 30 runs. Dashed line: no change.

## Still open (data, not looks)

- **Fig. 2(b)** still shows the average over all 30 runs (604 / 1,510 / 2,453). Fig. 3 and the poster use surged runs only (1,207 / 3,019 / 4,904). The group needs to pick one; the caption above matches what is plotted now.
- **Nothing has been swapped into the paper .docx or the poster PPTX yet.**
