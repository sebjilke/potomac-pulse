# D26: forecasts compared on the same hours (report, 2026-12-29)

Plan `PLAN.md` (version 2, after `PLAN_AUDIT.md`), spec `ANALYSIS_SPEC.md` (with Amendment A1), Python `py/`, R
`r/`, the app's own code `js/`, results audit `RESULTS_AUDIT.md` (CONFIRMED WITH CAVEATS, no blocker). Owner,
2026-12-29: "do D26", then "ok. go ahead".

## Answer

Keep today's forecast as it is. Nothing tested here beats it. No code change follows from this study.

| Question (plan section 7) | Verdict | Numbers (MAE difference in points, 95% interval; negative = better than today's forecast) |
|---|---|---|
| 1. Replace today's forecast at 6, 12, 24 h by "Little Falls held" | KEEP | +6.0 [3.1, 9.4], +10.7 [6.1, 15.8], +18.6 [11.7, 26.0] |
| 1. ... by "estimate held" | KEEP | +3.3 [1.0, 6.4], +7.3 [3.3, 11.8], +15.2 [8.2, 22.4] |
| 2. A3p fix (offset 0 when every point is in the future), 139 hours | UNCLEAR: no change, stays parked | −0.35 [−1.55, 0.99], −0.21 [−1.66, 1.14], −0.61 [−2.00, 0.66], 48 h −1.38 [−2.17, −0.48] |
| 3. Item 24 (forecast travel time from the shared helper) | NOT RECOMMENDED by the rule | upper bounds +0.92 and +0.87 at 6 and 12 h on the forecast's own clock, +0.84 to +1.07 on the clock with no travel; no gain on any clock |
| 4. A3r (48 h card holds the last value) | reported | held hours 19.5% MAE (179), reached hours 16.1% (585) |
| 5. Stage 2 (more upstream gauges) | UNCLEAR, left parked; worse at 12 h | measured water +2.4 [−0.6, 6.6] at 6 h (703), +7.6 [1.6, 15.0] at 12 h (390) |

All verdicts are the same on the two other truth clocks (rule 6: no flips).

Today's forecast scored 6.5% MAE at 6 h on the 764 hours (primary truth). These numbers are NOT comparable with
the stored running totals shown in the app (different truth time, different hours; plan section 1).

## What the verdicts mean, and what they do not

- **Rule 1.** The Weather Service's forecast, shifted and matched to the latest Little Falls reading, beats both
  "hold the current value" forecasts at every horizon, and on rising water by more (holding reads too low on a
  rise: mean signed error −13 to −36%). That is the first test of the forecast against the archive, and it
  passed.
- **Rule 2 (A3p).** Not proven either way at 6 to 24 h. The 48 h improvement is one horizon inside an UNCLEAR
  verdict and is not a finding.
- **Rule 3 (item 24).** By the rule's text the fix is not recommended. Caveat from the results audit: the two
  truth clocks it was judged on are not neutral (one is the forecast's own clock, the other favours a shorter
  read-ahead), and the effect is under 0.5 point on every clock. Plain reading: the fix buys no accuracy, and
  may cost a little. Do not describe it as "harmful". The consistency issue (two GF to LF travel times on one
  card) remains; whether to fix it for consistency alone is the owner's call.
- **Rule 4 (A3r).** Held hours are 3.4 points worse at 48 h; the interval (R only, −4.2 to +11.9) crosses zero.
  Holding and issue age cannot be separated in this sample: nearly all held hours are 12 to 24 h after issue.
  The within-row measure (held 48 h against the furthest reached step of the same row, +3.0 [−1.1, 8.5], R
  only) mixes in the shorter horizon. No recommendation; the fallback in A3r stays on the shelf.
- **Rule 5 (Stage 2).** Point of Rocks water adds nothing over today's forecast at 6 h and is clearly worse at
  12 h. This covers Point of Rocks water inside its lead only, not gauges further up.

## Weak points

1. **The visitor fidelity gate failed as written: 59 of 72 page loads (81.9%) within 0.2%, against 90%.**
   - The rebuilt forecast equals the app's own code exactly on every one of the 764 hours (code-identity gate,
     max difference 0 cfs), so the rule is right.
   - What failed is the match of inputs between the hourly archive and a visitor's page. 8 page loads came
     after a newer Weather Service issue than the archived row; 4 of them miss by 16 to 21% (the newer issue
     matches within 0.08%). Excluding all 8 by rule still fails (55 of 64, 85.9%). The 9 small misses (0.21 to
     0.25%) are one 22-minute episode at 24 h, explained by the page's own estimate setting a shorter travel
     time.
   - Consequence: the verdicts are about the forecast as the archive saw it each hour. They are not a measure
     of exactly what each visitor saw.
2. **Small sample.** 33 days, four rises, one season. No claim for other seasons or for low flow (55 hours below
   6,000 cfs, nearly all 25 to 27 Nov). The 24 to 27 Dec flood is 10% of the hours and 8 to 13% of the error,
   so it does not drive the overall numbers; the rise subset is 52% of the hours.
3. **Provisional USGS data** for the whole window (re-pulled by the auditor: unchanged).
4. **Changes made along the way, all before any score:** the rise rule of the spec found 45 degenerate rises
   and was replaced by fixed search spans (Amendment A1; file times cannot prove the order, but no verdict
   depended on the robustness checks the rises feed).
5. **Plan items the spec dropped** (listed by the auditor): the exclusion of page loads after a newer issue;
   the Point of Rocks forecast filter (12 usable rows had a failed Point of Rocks request; excluding them
   changes no verdict); the `hist.cfs` check (10 spot checks in the database match); the rule 4 interval and
   within-row measure in Python (those numbers are R only; the auditor reproduced the held-minus-backed
   interval, not the within-row measure).

## Items parked under D26 that are not measurements (plan section 10; owner's calls)

- **A3o:** remove the dead Edwards Ferry branch in a clean-up release (it never runs; numbers cannot move).
- **Item 26 and A3q:** the two scorer safety fixes, as one server release under the code-change protocol.
- **Doc error (plan audit finding 6):** the project CLAUDE.md "Forecast (48h)" paragraph and Tech Appendix line
  770 say the Point of Rocks fallback runs when the Little Falls forecast is missing; the code gates the whole
  forecast path on the Point of Rocks forecast. Not changed here.

## Files

`data/` frozen inputs with checksums (`MANIFEST.md`, `EXPORT_MANIFEST.md`; the two bootstrap index files are
not committed and are rebuilt exactly by `tools/make_boot_idx.py`, hashes in `MANIFEST.md`); `tools/` pull and
export scripts; `py/`, `r/` analyses and outputs; `js/` the code-identity harness.
