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

- `paper/out/`: `fig1_surge_shapes`, `fig2_cv_cut`, `fig3_surge`, `fig4_breakdown_trajectories`, `fig5_waiting_ratio`. Each comes as a PDF (vector), a 600 dpi PNG (for Word) and an SVG.
- `poster/out/`: `M_workflow`, `R_advantage`, `R_surge`, `R_breakdown`, with the same names and sizes as `8_Conference_Poster/02_Data_and_Figures/exports/`. To use them on the poster, copy them over and rebuild.
- `checks/`: `contact_sheet.png`, plus grayscale and deuteranopia versions, and `check_report.txt` (41/41 pass).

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

- **Fig. 1.** Rider arrivals per stop under the two demand-surge shapes. Corridor-wide surge: the arrival rate at every stop is multiplied by a factor *f* drawn once per run (seed 0 at σ_d = 3 shown: *f* = 3.8, 38 riders per 10 min). Local event: *X* = 50 extra riders per 10 min at three stops for one hour (60 per 10 min). Dotted: normal demand, 10 riders per 10 min.
- **Fig. 2.** Cut in headway CV against no control for forward-headway (FH) and even-headway (EH) holding, by condition. Bars: 95% bootstrap intervals over 30 paired runs. The cut falls from 46.7% (FH) and 44.6% (EH) on the ideal day to 3.3-9.2% with all three disturbances.
- **Fig. 3.** No control in the 15 runs per level that received a corridor-wide surge (filled), against the same seeds on the undisturbed day (open). (a) Mean headway CV with 95% bootstrap intervals; lower means more even spacing. The surged run had the lower CV in 14, 14 and 13 of 15 pairs (Holm-adjusted *p* = .003, .001, .010). (b) Share of trips left incomplete, pooled over the 15 surged runs: 31.6, 52.3 and 63.7% (the same seeds without the surge: 0.03%). The buses look more even only because they fill up and stop serving riders.
- **Fig. 4.** Bus trajectories in the clean breakdown run: (a) no control, (b) even headway. One bus is withdrawn at stop 6 (×); the shaded band is the gap between the buses either side of it, which reaches 20.7 min at stop 7 and 24.9 min at the last stop under no control, against 22.2 min under even headway.
- **Fig. 5.** Mean waiting time in each condition over the same baseline's undisturbed mean; dashed line: no change. Bars: 95% bootstrap intervals over seeds. The corridor-wide surge uses the 15 surged runs against the same seeds undisturbed; all other conditions use all 30 runs.

## Restructured 3 Dec (why)

Checked against all_runs.csv, the old set had three problems:
1. **The headline result had no figure.** The abstract's main finding (CV cut 45-47% on an ideal day, 3-9% with all three disturbances) was only on the poster. It is now **Fig. 2** (same numbers as poster Panel B).
2. **Corridor-wide surge averages mixed two kinds of run.** Half the 30 runs at each level draw *f* = 1 and get no surge, so the all-30 means describe no real run (waiting ratio 3.42 = surged 5.87 mixed with unsurged 1.01; incomplete trips 51% vs 63.7% in surged runs). The local event has no such split, so old Fig. 2's two halves were not comparable. **Fig. 3** and the surge bar of **Fig. 5** now use the surged runs only.
3. **Old Fig. 3 hid its own evidence** (14/14/13 of 15 pairs). Fig. 3(a) now shows both means side by side with intervals; the 14/14/13 count goes in the caption. Fig. 3(b) gives incomplete trips as a percentage, matching the abstract's "up to 64%" and the poster.

## Paper text that must change with these figures

- **Fig. 1 caption:** "Shading is the arrival rate…" no longer fits (no shading). Use the caption above.
- **Section VI-B, first paragraph** ("Fig. 2 shows the aggregate across all surge runs…", 0.138/0.138/0.146, 2,453): the all-30 averages are no longer plotted. Point it to Fig. 3 and lead with the surged runs; keep the all-30 numbers in Table III only if they are labelled "all 30 runs".
- **Section VI-B:** "1,208, 3,020" should read **1,207, 3,019** (or give the percentages 31.6/52.3/63.7).
- **Section VI-D** ("falls from 44.6 to 46.7 percent … to between 3.3 and 9.2 percent"): add "(Fig. 2)".
- **Section VI-C/D:** "Fig. 5 summarises…" stays, but note the surge bar is surged runs only (5.87-5.96x), while Table III gives the all-30 value (3.42-3.49x). Either relabel Table III's row "all 30 runs" or switch it to the surged runs.
- Figure numbering in the text: old Fig. 2 and Fig. 3 references both become Fig. 3; new Fig. 2 is the CV cut.

## Still open (data, not looks)

- The group should agree to the restructure (section above) before the figures go into the paper, because the text changes with them.
- **Nothing has been swapped into the paper .docx or the poster PPTX yet.**
