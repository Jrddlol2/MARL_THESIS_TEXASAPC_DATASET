# Reply to the figure-swap report (3 Dec 2026)

Thanks, the swap looks right. Good catch on the denominator for 5.87×: the same seeds' base runs are the right pairing.
Point by point:

---

## 1. Fig. 3 caption: please change 0.08% back to **0.03%**

The caption says "the same seeds without the surge". That means the **undisturbed (`base`) runs of the 15 seeds that got the surge**, which are the open squares in Fig. 3(a). The numerator and denominator come from the same 15 runs:

```
base runs of the surged seeds   8 unfinished / 28,519 riders = 0.028%  (0.53 per run)
```

Your 0.0805% is also computed correctly, but it covers the **other 15 seeds**, the ones that drew f = 1 at that level:

```
f = 1 runs (other seeds)       23 unfinished / 28,556 riders = 0.0805% (1.53 per run)
```

- The same 15 seeds get the surge at every σ_d: 0, 1, 2, 6, 7, 8, 9, 10, 11, 14, 15, 16, 17, 22, 27.
- So the "unsurged" runs are always the other 15 seeds, and the two sets don't overlap.
- Both numbers are "no surge", but only 0.028% is paired with the filled squares.
- The reconstruction in your report ("unsurged unfinished ÷ surged riders" = 0.029%) landing on 0.03 is a coincidence. It isn't how the figure was computed.

**Please put 0.03% back in the caption.** If the group would rather quote the unpaired 0.08%, the caption has to stop saying "the same seeds".

**On `plotted_values.json`:**
- `share_ideal` is **not drawn**. Fig. 3(b) plots only the surged runs, so nothing in the artwork changes.
- It showed `[0.0, 0.0, 0.0]` because it was rounded to one decimal.
- It is now stored at three decimals: `[0.028, 0.028, 0.028]`.

**Your check suggestion is in.** `check_figures.py` now recomputes both Fig. 3 shares from `all_runs.csv`. It asserts that each numerator and denominator come from the same runs and the same seed list. Result: 42/42 pass.

**Optional, same sentence in VI-B.** "against about one on an undisturbed day" uses the all-30 base mean (1.03 per run). For the same 15 seeds it is 0.53 per run. A wording that is exact for the pairing:

> … against fewer than one on the same days without the surge (0.03 percent of trips) …

---

## 2. Which file is canonical

Agreed: **the build generated from `paper_body.py` is canonical.** Anything edited in Word gets folded back into it or discarded.

That also settles the title. Your build has "When Regularity Misleads…" on page 1, so §3.7 of my handoff is resolved on your side. The two-title issue was in the older PDF I had (`Latest_B3_Conference_Paper_1.pdf`). Please send the current build PDF so we check against the same copy from now on.

---

## 3. Can `all_runs.csv` test the capacity explanation?

**Only indirectly.** It has no dwell, bus-load or left-behind columns. All it has per run is CV, waiting, trip time, unfinished trips, riders and the surge factor *f*.

Here is the indirect evidence. These are the 45 surged No Control runs, grouped by the drawn *f*:

| *f* | runs | mean CV | unfinished trips |
|---|---|---|---|
| 1.0–1.25 | 5 | 0.148 | 0.5% |
| 1.25–1.5 | 3 | 0.097 | 7.5% |
| 1.5–2 | 5 | 0.088 | 24.7% |
| 2–3 | 13 | 0.087 | 39.8% |
| > 3 | 19 | 0.089 | 64.3% |

(Same seeds undisturbed: CV 0.183.)

- CV drops to about 0.09 at the point where buses start leaving riders behind.
- After that it stays flat while unfinished trips climb from 7% to 64%.
- That fits the saturation story, but it isn't a measurement. The groups are small, and even the mildest surge (*f* ≈ 1.1, almost nothing unfinished) already lowers CV to 0.148, which capacity alone doesn't explain.
- Keep "a likely explanation" as written for now.

**A re-run is cheap.**
- The full set took 22.7 min for 1,353 runs (about 1 s per run).
- The test needs only No Control on the 15 surged seeds × 3 levels, plus the same 15 seeds undisturbed: 60 runs, about 1–2 min.
- The work is mostly adding logging to `simulator/run.py`:
  - dwell time per stop visit;
  - load at departure;
  - riders left behind per stop visit.
- The test compares the spread of dwell times across stop visits (surged vs undisturbed) and the share of visits where the bus leaves full.
- If dwell spread is clearly lower in the surged runs and most visits leave riders behind, the hedge becomes a measured result.

Whether to run it before submission is a group call. It wouldn't change any number already in the paper.

---

## 4. Poster

No change: the Breakdown box fix ("1 or 3 buses removed") and the poster reusing the paper figures are on me, after the mockup is agreed.
