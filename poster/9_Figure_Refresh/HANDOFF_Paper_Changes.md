# Conference paper: figure swap and text changes (3 Dec 2026)

**For:** whoever edits the conference paper .docx ("An Evaluation of Multi-Agent Reinforcement Learning for Dynamic Bus Scheduling Under Non-Ideal Conditions", the version in `Latest_B3_Conference_Paper_1.pdf`).

**What this does:**
- Replaces all five figures with the restyled set: one look, Times New Roman, one color per rule.
- Fixes the paper text that still describes the old figures.

**What not to change:** every number not listed below. All plotted numbers were checked against the v3T run file (`all_runs.csv`, 1,350 runs), and `check_figures.py` passes 41/41.

---

## 1. Where to get the figures

GitHub repo **Jrddlol2/MARL_THESIS_TEXASAPC_DATASET**, branch **`poster-draft-2026-12-01`**, folder **`poster/9_Figure_Refresh/paper/out/`**:
https://github.com/Jrddlol2/MARL_THESIS_TEXASAPC_DATASET/tree/poster-draft-2026-12-01/poster/9_Figure_Refresh/paper/out

> ⚠️ The current version (black No Control, new Figs 2/3/5) is only on GitHub after Jared pushes it. Until then, GitHub has an older set (commit `4752b1d`) with different file names. Check that `fig2_cv_cut.png` exists on the branch before using anything.

To fetch with git (the repo may be private, so use `gh` or your own git login):

```bash
git clone --single-branch --branch poster-draft-2026-12-01 --depth 1 https://github.com/Jrddlol2/MARL_THESIS_TEXASAPC_DATASET.git
# figures are in MARL_THESIS_TEXASAPC_DATASET/poster/9_Figure_Refresh/paper/out/
```

Each figure comes in three formats:
- `.png`: 600 dpi;
- `.svg`: vector, best for Word 365 (Insert → Pictures keeps it sharp);
- `.pdf`: vector, for LaTeX.

**Insert every figure at 3.35 in (8.5 cm) wide**, one IEEE column, without stretching. At that width the text inside is 7–8 pt.

| Paper fig. | File (in `paper/out/`) | Goes in | Replaces |
|---|---|---|---|
| Fig. 1 | `fig1_surge_shapes.png` / `.svg` | Section IV-A | old Fig. 1 (shaded space–time) |
| Fig. 2 | `fig2_cv_cut.png` / `.svg` | **end of Section VI-A** (new position) | old Fig. 2 (surge aggregate): **delete** it |
| Fig. 3 | `fig3_surge.png` / `.svg` | Section VI-B | old Fig. 3 |
| Fig. 4 | `fig4_breakdown_trajectories.png` / `.svg` | Section VI-C | old Fig. 4 |
| Fig. 5 | `fig5_waiting_ratio.png` / `.svg` | Section VI-D | old Fig. 5 |

The rule colors are the same everywhere:
- **No Control:** black square.
- **Forward Headway:** blue circle.
- **Even Headway:** orange triangle.

---

## 2. Captions (replace each caption in full)

- **Fig. 1.** Rider arrivals per stop under the two demand-surge shapes. Corridor-wide surge: the arrival rate at every stop is multiplied by a factor *f* drawn once per run (seed 0 at σ_d = 3 shown: *f* = 3.8, 38 riders per 10 min). Local event: *X* = 50 extra riders per 10 min at three stops for one hour (60 per 10 min). Dotted: normal demand, 10 riders per 10 min.
- **Fig. 2.** Cut in headway CV against no control for forward-headway (FH) and even-headway (EH) holding, by condition. Bars: 95% bootstrap intervals over 30 paired runs. The cut falls from 46.7% (FH) and 44.6% (EH) on the ideal day to 3.3–9.2% with all three disturbances.
- **Fig. 3.** No control in the 15 runs per level that received a corridor-wide surge (filled), against the same seeds on the undisturbed day (open). (a) Mean headway CV with 95% bootstrap intervals; lower means more even spacing. (b) Share of trips left incomplete, pooled over the 15 surged runs: 31.6, 52.3 and 63.7% (the same seeds without the surge: 0.03%).
- **Fig. 4.** Bus trajectories in the clean breakdown run: (a) no control, (b) even headway. One bus is withdrawn at stop 6 (×). The shaded band is the gap between the buses on either side of it. Under no control it reaches 20.7 min at stop 7 and 24.9 min at the last stop; under even headway it ends at 22.2 min.
- **Fig. 5.** Mean waiting time in each condition over the same baseline's undisturbed mean; dashed line: no change. Bars: 95% bootstrap intervals over seeds. The corridor-wide surge uses the 15 surged runs against the same seeds undisturbed; all other conditions use all 30 runs.

---

## 3. Text changes, in order

### 3.1 Section VI-A: first mention of the new Fig. 2
Find:
> Both holding rules cut the headway coefficient of variation substantially relative to no control: forward-headway by 46.7 percent and even-headway by 44.6 percent, both with p < 0.001 after Holm correction.

Replace with:
> Both holding rules cut the headway coefficient of variation substantially relative to no control: forward-headway by 46.7 percent and even-headway by 44.6 percent, both with p < 0.001 after Holm correction (Fig. 2, first column).

Place **Fig. 2** at the end of Section VI-A.

### 3.2 Section VI-B: rewrite the first two paragraphs
The old first paragraph describes the old Fig. 2 (all-30 averages 0.138/0.138/0.146 and 2,453), which is no longer plotted. Half of those 30 runs got no surge, so those averages describe no real run.

Find the text from
> Fig. 2 shows the aggregate across all surge runs under no control. …

through
> … 31.6, 52.3 and 63.7 percent of all trips generated at each level, pooling trips across the 15 runs.

(including the old Fig. 2 image and caption between them). Replace all of it with:

> Under no control, every surge setting, corridor-wide and local alike, produces a headway coefficient of variation below the undisturbed value of 0.185. Because roughly half of the runs at each corridor-wide level draw a factor of one and receive no surge, averages over all 30 runs understate the effect, so Fig. 3 isolates the 15 runs per level that actually receive a surge and compares them with the same seeds undisturbed. The coefficient of variation falls from 0.183 to 0.090, 0.090 and 0.106, it is lower in 14, 14 and 13 of the 15 runs, and the difference is significant at every level after Holm correction across all nine tests (p = 0.003, 0.001 and 0.010). This split was added after inspecting the results and should be read as exploratory. On those same runs incomplete trips average 1,207, 3,019 and 4,904, against about one on an undisturbed day — 31.6, 52.3 and 63.7 percent of all trips generated at each level, pooling trips across the 15 runs.

Then put **Fig. 3** with the new caption. The paragraph after it ("A likely explanation is vehicle capacity. …") stays as it is.

> Note: **1,208 / 3,020 → 1,207 / 3,019**. These are the no-control means of the surged runs (1,207.1 and 3,019.3).

### 3.3 Section VI-C: weather sentence
Find:
> … but at a 25 percent slowdown even-headway runs 25.3 percent above forward-headway (p < 0.001).

Replace with:
> … but at a 25 percent slowdown even-headway runs 25.3 percent above forward-headway (p < 0.001; Fig. 2).

### 3.4 Section VI-D: combined disturbances
Find:
> The advantage of holding on regularity falls from 44.6 to 46.7 percent under ideal conditions to between 3.3 and 9.2 percent.

Replace with:
> The advantage of holding on regularity falls from 44.6 to 46.7 percent under ideal conditions to between 3.3 and 9.2 percent (Fig. 2).

### 3.5 Table III, surge row, and the note under it
Fig. 5 now shows the **surged runs only** for the corridor-wide surge (5.87–5.96×). Table III still gives the all-30 average (3.42–3.49×, ≈ 2,452), so the figure and the table disagree.

**Recommended:** change the row to match Fig. 5.

| Condition | Waiting time | Incomplete trips |
|---|---|---|
| Corridor-wide surge, σ_d = 3 (15 surged runs) | 5.87–5.96× | ≈ 4,904 |

Then change the last sentence of that paragraph from
> Both columns average over all 30 runs of a setting.

to
> Except for the corridor-wide surge row, which uses the 15 runs that received a surge, both columns average over all 30 runs of a setting.

(If the group prefers to keep 3.42–3.49×, label the row "all 30 runs" and say in the Fig. 5 caption that the two differ.)

### 3.6 Figure numbering check
After the swap, the text should mention the figures in this order:
- Fig. 1 (IV-A);
- Fig. 2 (VI-A);
- Fig. 3 (VI-B);
- Fig. 4 (VI-C);
- Fig. 5 (VI-D).

Search the .docx for "Fig." and confirm that no sentence still says "Fig. 2 shows the aggregate".

### 3.7 Title (decide as a group)
The paper has two titles:
- the first page says "An Evaluation of Multi-Agent Reinforcement Learning for Dynamic Bus Scheduling Under Non-Ideal Conditions";
- the approval page says "When Regularity Misleads: Evaluating Bus Holding Control Under Non-Ideal Operating Conditions".

Use one title in both places.

---

## 4. Poster (Canva): for reference only, do not rebuild yet

Poster: https://www.canva.com/design/DAHckdWimmI/fKz1NloqpJL3DD73Er158g/edit (page 1, "revised")

- **Known text error:** in the Methodology diagram, the **Breakdown** box says "Balance both sides [2]", copied from the EH box. It should say **"1 or 3 buses removed"**.
- The plan is for the poster to reuse the paper figures. Jared is reviewing a local mockup first, so leave the Canva charts alone until that is agreed.

---

## 5. Quick self-check before sending the paper back
- [ ] Five figures, each 3.35 in wide, colors as listed in Section 1.
- [ ] No caption still mentions "shading" (Fig. 1) or "Thirty seeds each" for the surge figure.
- [ ] 1,207 / 3,019 / 4,904 in Section VI-B.
- [ ] Table III surge row matches Fig. 5 (or is labelled "all 30 runs").
- [ ] One title throughout.
