Pull branch `poster-draft-2026-12-01` of Jrddlol2/MARL_THESIS_TEXASAPC_DATASET and read `poster/9_Figure_Refresh/REPLY_Figure_Swap_Report.md` (Jared's reply to your figure-swap report, commit 85cd1c1 or later). Then do the following in the paper build generated from `paper_body.py`, which is now the canonical version:

1. **Fig. 3 caption:** change "0.08 percent" back to **"0.03%"**. The caption says "the same seeds without the surge", which means the undisturbed (`base`) runs of the 15 seeds that received the surge (seeds 0, 1, 2, 6, 7, 8, 9, 10, 11, 14, 15, 16, 17, 22, 27): 8 unfinished / 28,519 riders = 0.028%. The 0.0805% is the other 15 seeds (those that drew f = 1), a different set of days. Verify it yourself from `poster/9_Figure_Refresh/00_input/runs/all_runs.csv` (experiment E3, controller NC) before changing it.

2. **Section VI-B, optional wording fix:** replace "against about one on an undisturbed day" with "against fewer than one on the same days without the surge (0.03 percent of trips)". The same 15 seeds average 0.53 unfinished trips per run; "about one" is the all-30 mean.

3. **Do not change any other number.** Rebuild the paper and confirm it is still 6 pages.

4. **Send back:** the rebuilt PDF, plus a short note listing exactly what changed (old text → new text). Jared will check against that PDF from now on.

Skip the capacity test described in section 3 of the reply. It is not being done for the conference paper: leave "a likely explanation is vehicle capacity" as written and do not touch the simulator.

Do not edit the Canva poster.
