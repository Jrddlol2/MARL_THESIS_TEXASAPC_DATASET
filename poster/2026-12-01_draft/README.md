# Group B3 research poster (DRAFT, 1 December 2026)

**This is a draft. Please don't cite or submit it yet.**

- The results come from simulator build **v3**. It uses an outdated travel-time table, which sets when riders arrive.
  Results may change when the table is updated, especially at 25% slowdown.
- The results cover only two rule-based controllers: No Control (NC) and Forward Headway (FH).
  Even Headway (EH) was also tested. Its results are left out because it directly uses the outdated table.
  **No MARL results are shown, and there are no final ones yet.** The MARL drawing shows a planned design.
- All results come from tests on a synthetic corridor. Real routes may differ.

## Files

| Folder | Contents |
|---|---|
| `02_Poster_Content` | `poster_text.py`: the poster's words. It fills in the result numbers from the data file. |
| `03_Figure_Redesigns` | `poster_data.py` (calculates the numbers), `make_figures.py` (draws the figures), `data/` (chart data) and `exports/` (each figure as SVG, PDF and PNG). |
| `04_Poster_Design` | `build_poster.py` (builds the PowerPoint file), `export_pdf.ps1` (makes the PDF) and the logos. |
| `05_Final_Poster` | The A1 landscape poster as an editable `.pptx` and a `.pdf`. |

F3, F4 and F5 show simulation results. F1, F2 and F6 are drawings with no result data.
In PowerPoint, the poster text can be edited directly. To change the labels inside figures, edit `make_figures.py`.

## How to rebuild the poster

You need Windows with Arial, PowerPoint, and Python with numpy, pandas, matplotlib, Pillow, lxml and python-pptx.
Run these in PowerShell from this folder:

    python 03_Figure_Redesigns/make_figures.py
    python 04_Poster_Design/build_poster.py
    $d = "$PWD\05_Final_Poster\B3_Research_Poster_A1_DRAFT_v3"
    powershell -NoProfile -ExecutionPolicy Bypass -File 04_Poster_Design\export_pdf.ps1 "$d.pptx" "$d.pdf"

These steps use the saved files in `data/`, and replace the figures, `.pptx` and `.pdf`.
`poster_data.py` **can't run from this folder alone**. It also needs SUMO, the v3 simulator and its full results,
and a separate statistics file. Those simulator and statistics files are not included here.
