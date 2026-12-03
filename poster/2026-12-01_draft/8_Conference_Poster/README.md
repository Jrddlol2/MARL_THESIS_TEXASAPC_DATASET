# Conference poster (A1 portrait, simulator build v3T)

This poster is separate from the thesis poster in `7_Poster/`, which has not been changed.

## Final files: `04_Final_Poster/`

- `B3_Conference_Poster_A1_Portrait_v3T.pdf` is for printing (594 × 841 mm, fonts embedded, charts kept as vectors).
- `B3_Conference_Poster_A1_Portrait_v3T.pptx` is the editable version: one slide, all text in Arial.

The charts and the method diagram are also in `02_Data_and_Figures/exports/` as SVG, PDF and PNG (200 dpi), so you can bring them into Canva.

## How the poster meets the event's minimum contents

| Requirement | Where it is on the poster |
|---|---|
| Research title and proponents' names, with the adviser | Header: the thesis title, a subtitle, the five names and the adviser |
| Abstract with keywords (at most 5) | Abstract panel: 123 words and 5 keywords |
| Introduction, with rationale and objectives stated clearly | Introduction column: the problem, the thesis objective, this stage's objective, and a boxed research question |
| Methodology (minimal, may be graphical) | Methodology column: a flow diagram plus one line on the run count and the measures |
| Data and Results (tables or graphs, brief analysis) | Panel A is a table; Panels B, C and D are charts; each has a 2–3 line analysis |
| Conclusion: findings and contribution, answering the introduction's question | Conclusion: "1. Only partly." and "2. No." answer the two parts of the research question; then the contribution and the next step |
| References: 3–5 entries, in a smaller font | 5 references at 18 pt (body text is 24 pt) |

## Where the numbers come from

1. `02_Data_and_Figures/conference_data.py` works out every number again from the v3T runs (`1_MSA3_current/shared_build_v3_table_candidate/results/all_runs.csv`). On the GitHub poster branch that folder is `poster/1_MSA3_current/` and the audit files are `poster/2026-12-01_draft/01_Research_Audit/`; the script finds either layout.
2. It stops if any number disagrees with the audit files in `7_Poster/01_Research_Audit/` or with the values printed in the conference paper.
3. It writes `data/conference_numbers.json` and the chart data in `data/*.csv`.
4. The wording in `01_Content/conference_text.py` takes its numbers from that JSON, and its asserts stop the build if a claim stops being true.

## Rebuild (run from this folder)

```powershell
python 02_Data_and_Figures/conference_data.py
```

```powershell
python 02_Data_and_Figures/make_conference_figures.py
```

```powershell
python 03_Design/build_conference_poster.py
```

```powershell
powershell -ExecutionPolicy Bypass -File 03_Design/export_pdf.ps1 "$PWD\04_Final_Poster\B3_Conference_Poster_A1_Portrait_v3T.pptx" "$PWD\04_Final_Poster\B3_Conference_Poster_A1_Portrait_v3T.pdf"
```

```powershell
python 05_Quality_Assurance/qa_conference.py
```

The last step checks:

- the page size and margins;
- that every font is embedded and the text is Arial;
- that the only pictures are the two logos;
- that the smallest text is at least 18 pt;
- that every required section, name and the adviser are present;
- that there are 5 keywords or fewer;
- that the 3–5 references are smaller than the body text and every reference is cited;
- that every printed number matches the JSON;
- that no text overlaps.

The result is saved in `05_Quality_Assurance/qa_report.txt` (currently 33/33 pass).

## Points that differ from the conference paper draft (tell the group)

- **Unfinished trips during a surge.** The paper puts the CV of the surged runs only next to 2,453 unfinished trips. But 2,453 is the average over all 30 runs, and half of those runs had no surge. In the surged runs alone it is about 4,904 per run (32–64% of rider trips across the three levels). The poster uses the surged-only figures for both measures. The 32–64% is pooled: total unfinished trips ÷ total riders generated (`n_riders`) over the 15 surged No Control runs per level (31.6% / 52.3% / 63.7%). Averaging each run's own share instead gives 27% / 44% / 54%; say which one if the paper quotes a share. The paper's Conclusion still pairs the surged runs with 2,453, while its Abstract says 4,904.
- **Keywords.** The paper lists 6 keywords, but the event allows at most 5. The poster drops "service reliability".
- **"Order of magnitude".** The Discussion says holding's advantage shrinks "by roughly an order of magnitude". The CV cut falls from 46.7% / 44.6% (FH / EH) on an ideal day to 7.1% / 9.2% with all three disturbances at the moderate level and to 4.8% / 3.3% at the severe level. That is a drop of about 5× to 14×, so "five to fourteen times" is accurate and "an order of magnitude" is not.
- **Adviser.** The paper's author list leaves out the adviser, but the event requires the adviser's name.

## Limits stated on the poster

- The corridor is synthetic and straight.
- The disturbance levels are stress tests, not observed events.
- Panel C, which splits the runs into surged and not surged, is exploratory.
- Panel D shows one clean example run.
