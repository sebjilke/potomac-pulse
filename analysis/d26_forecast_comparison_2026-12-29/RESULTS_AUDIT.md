# D26 results audit (third auditor, Opus; did not run the analysis), 2026-12-29

Scope: PLAN.md v2, PLAN_AUDIT.md, ANALYSIS_SPEC.md (with Amendment A1), data manifests, py/, r/, js/.
Nothing was modified except this file. Database: two read-only SELECTs (no cron tables). Scratch scripts are in
`/private/tmp/claude-503/s/905631070318/scratchpad/` (`cmp3.py`, `indep.py`, `fid.py`, `hand.py`, `live.py`,
`sens.py`, `r4.py`, `rise.py`). All Python was run with `python3 -I`.

## Overall verdict: CONFIRMED WITH CAVEATS (no blocker)

Every verdict-bearing number reproduces exactly from raw data in my own implementation, written without
reading py/ or r/ code. The frozen USGS pull matches live USGS exactly. The two caveats that matter are about
reading the results, not computing them. (1) Gate 2, the fidelity gate, FAILED as written, and the report must say so. (2) Rule 3's
NOT_RECOMMENDED is correct by the rule's text, but its harm guard uses truth clocks that are themselves biased.

## What I re-ran

| Check | Result |
|---|---|
| Code identity: py/f0_rows.csv and r/f0_rows.csv vs js/f0_js.csv | 764 rows, same keys, max diff 0 on ft and all 4 horizons. `round(js)` = f0_js_asposted.csv on all 3,056 values. |
| My own F0 from raw nws_fc and nws_fc_times rows, vs js | max diff 5e-7 (rounding to 6 decimals) on 3,056 values |
| Cross-language, orchestrator's normalization (R `main` -> '') | 8,640 common keys, max diff 0. I count 23,220 numbers including `n` and `skips`; the orchestrator's 21,240 uses another counting convention. |
| Cross-language, fuller normalization (py `Rset:`/`Rany:` prefixes -> R blocks; `a3p&no_rise_k` -> `a3p_no_rise_k`; age-band names) | 18,948 common keys, 45,588 numbers, max diff 0, no NA disagreements. This covers the R-set diffs and the a3p-without-rise robustness rows that the narrower join left out. |
| Independent recomputation of every verdict number (rules 1, 2, 3, 5: point estimate, b3 interval, R b5) | identical to 6 decimals |
| Live USGS truth (Little Falls 01646500, keyless OGC API, no headers) | 6/6 spot values match (Y1 and Y3 at 6, 12, 24, 48 h, including two during the floods). **Full re-pull:** lf 11,097 and por 11,088 rows, 0 changed, 0 missing, 0 new vs the frozen files. |
| F0 by hand from raw rows (6 rows x 4 h = 24 values: 2 A3p rows, 1 held-end, 2 flood rows, 1 low flow) | all 24 equal f0_js.csv (diff below 1e-6) |
| Rises (A1) | my reimplementation gives the same a_k, H(a_k), p_k, H(p_k) as both rises.csv |
| Rule 4 held minus backed (R only) | reproduced: 3.396 [−4.174, 11.939], 0 skips |

Hand-built F0 example (row 2026-12-25T10:01:10.834Z, A3p): ft 10:01:13.760, lfq 27,100, fin 32,520,
T_f = 6.5·4139·32520^−0.5963/25.8 = 2.1261 h. First point at +1.980 h (26,200 cfs), so offset = 27,100 − 26,200
= +900. At h = 24: read-ahead 26.126 h, between (25.98 h, 69,000) and (31.98 h, 71,000), raw 69,048.879, F0 =
69,948.879. The js value is 69,948.879321.

## Findings

### 1. MAJOR: the fidelity gate (PLAN 9.2) failed. The diagnosis holds, but the re-count is outcome-selected.

Evidence (my own rebuild, `fid.py`):
- As written: 59/72 page loads within 0.2% at every horizon = 81.9% (gate needs 90%). Matches both languages.
- **Large misses (4 loads, 9.7 to 20.8%): confirmed.** All 4 were made after NWS published a newer issue than the
  archived row holds. The issues are 28 Dec 14:40 (load 15:06, row 15:01), 29 Dec 02:12 (load 02:51), and
  29 Dec 07:41 (load 08:41). Rebuilt with the next archived row (which holds that issue), all 4 match within 0.08%.
- **But the exclusion is not rule-based as applied.** 8 loads had a newer issue (`iss ≤ createdAt`) than their
  archived row. In 4 of those the page still showed the OLD issue and matches the old row. Examples: 27 Dec 15:28 vs
  issue 15:10; 28 Dec 19:38 and 19:43 vs 19:28; 29 Dec 02:31 vs 02:12. Publication lag means the page had not
  yet picked the new issue up. The orchestrator's 59/68 = 86.8% drops only the 4 that missed. An exclusion by the
  plan's rule (issue newer than the row at `createdAt`) drops all 8: **55/64 = 85.9%**. The gate fails either way.
- **Small misses (9 loads, −0.21 to −0.25%, 24 h only): consistent with the travel diagnosis.** All 9 come from one
  22-minute window (28 Dec 18:32 to 18:54) and one archived row (18:01). The 48 h horizon of the same loads is
  within 0.08%. A single read-ahead T_f ≈ 2.10 to 2.12 h reproduces both horizons of each load to within 3 cfs.
  The row's in.fin gives 1.962 h. That implies a page estimate of about 32.9k against in.fin 37.2k (the next tick's fin is
  33.8k), so the page's own falling estimate is a plausible cause. This is strong support, not proof. The page
  estimate is not stored.
- Scope: all 72 loads are 27 to 29 Dec, after the scored window, and all at 36.6k to 56.5k. The 9 small misses
  are one episode, so counting them per page load overstates how many independent failures there are. The spec
  dropped the plan's "report the travel term separately".

Does it undermine the verdicts? **No.** Gate 1 shows the Python, R and app code compute the same F0 from
the same inputs, exactly, on all 764 rows. Gate 2 tests something else: whether the hourly archive at `ft` is
what a visitor saw at `createdAt`. Both failure modes are about visitor time. One is an issue published between
`ft` and the page load. The other is the page's estimate differing from the tick's. Scoring happens at `ft` with
the issue and estimate current at `ft`, which is what a page opened at `ft` would show. So the results describe
"today's forecast rule applied at the hourly tick", not "the numbers visitors saw" to 0.2%. A 0.25% input
difference is two orders of magnitude below the rule 1 gaps (3 to 19 points). It is common to F0 and its variants in
rules 2 and 3.

Recommendation: the report states "fidelity gate FAILED as written (59/72, 81.9%)". It then gives the
diagnosis as exploratory, with the rule-based 55/64 rather than 59/68, and says what this limits: the claim
"F0 is what visitors saw". Do not re-label the gate as passed.

### 2. MAJOR: rule 3's NOT_RECOMMENDED is correct by text, but the harm guard's yardsticks are biased

Evidence: upper bounds of D(F0-t, F0) under Y2 are 0.921 / 0.868 / 0.245 / 0.345. Under Y3 they are 1.064 / 1.012 /
1.067 / 0.844, at 6 / 12 / 24 / 48 h. The rule trips at > 0.5, so NOT_RECOMMENDED is the literal result, and it
holds when the 12 Point of Rocks failure rows are excluded (finding 5). However:
- Y2 reads truth at F0's own travel T_f. It is the mirror of the Y1 circularity that PLAN 5 flags for F0-t, so it
  favours F0 by construction.
- Y3 (Little Falls at `s`, no travel) favours whichever arm reads less far ahead. gf2lf − T_f has median −0.03
  h, but a mean of +0.44 h and a maximum of +9.8 h. F0-t reads further ahead on the rows where the two differ most.
- Point estimates are small: +0.37 / +0.42 / −0.06 / +0.10 (Y2) and +0.52 / +0.46 / +0.38 / +0.41 (Y3). Even
  under Y1, which favours F0-t, they are −0.16 / +0.01 / −0.39 / +0.13. So F0-t changes the score by under half
  a point whichever clock is used. A harm of up to about 1 point at 6 to 12 h is not excluded.

Recommendation: report NOT_RECOMMENDED as the pre-registered result and say why the guard tripped. Forbid "F0-t
makes the forecast worse". The honest line: "the harm guard was not cleared, and under the yardsticks used it
cannot separate a small harm from the yardstick choice". Item 24's consistency argument stays the owner's call.
Do not override the verdict.

### 3. MINOR: rule 5 CLOSE has a reading choice that could flip UNCLEAR to CLOSE

Both languages read CLOSE as "at both 6 and 12 h, (−0.5 ≤ lo and hi ≤ 0.5) or lo > 0". At 12 h, lo = 1.552 > 0
(R is worse); at 6 h the interval is [−0.599, 6.614]. Under the other reading ("or lo > 0 at either h") the
verdict would be CLOSE. PLAN 7.5's text ("at 6 and 12 h ... whole interval ... above 0") supports the "both"
reading. The action is the same either way: no Stage 2. Recommendation: keep UNCLEAR, and report the substance.
At 12 h, measured Point of Rocks water is worse than F0 (+7.6 points, interval [1.6, 15.0]). At 6 h, a gain larger than
0.6 point is excluded. Do not write "unclear whether it helps" without those two facts.

### 4. MINOR: rule 4 numbers exist in R only, and the within-row measure is confounded by horizon

The spec says "REPORTED (numbers only)", so Python left out the held-minus-backed interval and the within-row
measure that PLAN 7.4 asks for. R computed both, so they have no twin. I reproduced R's held-minus-backed
result exactly: 3.396 [−4.174, 11.939]. I did not reproduce the within-row measure. By construction it compares
the 48 h error with the error at the furthest backed 6 h step, and on the 179 held rows that step is 42 h (139),
36 h (35) or 30 h (5). The difference therefore mixes forecast horizon with the cost of holding. The issue-age split cannot
separate age from holding either. Backed rows exist only at age < 24 h, held rows mostly at 12 to 24 h, and only the
12 to 24 h band has both (2.0 [−3.8, 10.0]). Recommendation: label R's rule 4 extras as single-implementation and
state the horizon confound. The `held_age0_12` value (n = 3, MAE 44.5) must not be quoted.

### 5. MINOR: the spec dropped the plan's Point of Rocks forecast filter; dropping the rows changes no verdict

PLAN 4 drops rows without a good Point of Rocks forecast. The spec could not apply that filter (the PORM2 series
was not exported) and calls those rows "not identifiable". They are identifiable in the database: 12 scored-window
rows have a PORM2 failure while the Little Falls forecast was good (`data->'g'->'PORM2'->>'why'`). All 12 are among
the 764. I recomputed without them. Rule 1 still has every lower bound above 0. Rule 2 is unchanged (no A3p row affected).
Rule 3 under Y2 has upper bounds 0.856 / 0.853 / 0.240 / 0.347 and under Y3 1.039 / 1.038 / 1.081 / 0.788, so it still trips. Rule 5 is
h6 [−0.596, 6.278] and h12 [1.541, 14.719]. All verdicts are identical. Recommendation: report the 12 rows and the
sensitivity.

### 6. MINOR: the spec dropped the plan's hist.cfs check; spot-checked here

PLAN 4 (R arm) asks for Point of Rocks at `hist.ts` to equal `hist.cfs`. The spec dropped it because the field
was not exported. I read `hist.ts` and `hist.cfs` from the database (read-only) for 10 rows across the window,
11.8k to 57.6k. All 10 equal `reading(por.json, hist.ts)` exactly, and every `hist.ts` sits on a 5-minute USGS
timestamp. Exported `histts` equals the database `hist.ts` on the 3 rows compared. That is a sample, not the full
check. Recommendation: note it as spot-checked.

### 7. MINOR: the timing of Amendment A1 cannot be confirmed from the files, but it cannot move a verdict

File creation times in the folder cluster between 09:22 and 09:40 local, consistent with a copy. For example,
r/analysis.R was created at 09:39:07 and ANALYSIS_SPEC.md was last modified at 09:39:16. So the file system can
neither confirm nor refute "A1 before any score". It does not matter for the verdicts. Rises enter only through the
robustness gate for a PROPOSE and through descriptive subsets. No base PROPOSE condition was met anywhere: rule 1's
upper bounds are ≥ +6.4 against a −1.0 threshold, rule 2's are ≥ −0.48 at 6 and 12 h, and rule 5's are ≥ 6.6. So no
rise definition could have changed any verdict. A1's spans come from flow ranges, not scores, and its rises reproduce exactly.
Recommendation: say so in the report, and add that A1 was written after a stop and is attested by the orchestrator.

### 8. MINOR: per-rise bootstrap intervals are near-degenerate

Each rise covers 3 to 4 issue days, and the blocks are 3 days long, so the per-rise intervals rest on a handful of distinct
resample patterns. Example: rise_3, F0-p0, 48 h has hi = 0.000000 exactly. Recommendation: per-rise subsets are
point estimates only. Do not quote their intervals.

### 9. MINOR: look-ahead, bootstrap and data integrity are clean

- Look-ahead: on all 764 usable rows, `lfT`, `lfqT`, `porqT`, `histts` and `iss` are ≤ `ft` (asserted). R's
  `uStar ≤ porqT ≤ ft` and `uLF ≤ hist`. F0-p uses only the previous row. Truth uses later readings only, which is correct.
- Bootstrap: multiplicity is honoured (a day drawn twice counts twice) and quantiles are type 7. My implementation
  reproduces both languages' intervals to 6 decimals. b3 = 11 blocks × 3 = 33 days; b5 = 7 × 5 = 35, truncated to 33,
  as documented in `tools/make_boot_idx.py`. The circular wrap joins 27 Dec (a part day) to 25 Nov, which is
  negligible. 0 skips, and 0 usable days missing from the index.
- Counts: 830 rows, 773 in the window, 9 `why = timeout`, 764 usable, 139 A3p rows. 0 truths missing or below 500.
  The R set has 703 / 390 / 61 rows (the plan audit's 706 / 393 / 61 less 3 rows with R missing, from Point of Rocks
  data gaps up to 65 min).
- `in.lfq` check: equals `reading(lf, lfT)` on all 773 rows (0 differences), and `lfT` is always an exact USGS
  timestamp. tick and nws `lfq`/`fin` agree on every row. `porq` vs USGS: 3 rows differ by at most 0.35%.
  `lfq` is 11 to 131 min old at `ft`. That is the app's real input, and it is what makes arm P a "held stale reading".

### 10. MINOR: wording to forbid or require in REPORT.md

- Forbid: "F0 is the best forecast" or any season-general claim. Allowed: "on 33 days (25 Nov to 27 Dec 2026, one
  season, 4 rises), F0 beat P and E at 6, 12, 24 h. Every interval lies above 0, and this holds with each rise left out
  and with 5-day blocks."
- Forbid: "the 25 to 26 Dec flood drives the results" for the all-hours comparisons. The rows issued 24 to 27 Dec are 78/764
  (10%), and they carry 13% / 10% / 8% of F0's absolute error at 6 / 12 / 24 h. The rise subset is 401/764 rows
  (52%), so "rise" is half the sample. R's 12 h deficit is driven by both rise 1 (+20.2) and rise 4 (+17.7). Say
  which rise drives what, from the leave-one-out numbers, if it matters.
- Forbid: "the A3p fix improves 48 h forecasts". F0-p0 at 48 h on A3p rows, −1.38 [−2.17, −0.48], is a single
  horizon inside an UNCLEAR verdict. It may be reported, labelled descriptive.
- Forbid: "F0-t harms" (finding 2), and "the fidelity gate passed after exclusions" (finding 1).
- Forbid: comparing any number with the stored live-scorer totals (PLAN 1, finding 9 of the plan audit).
- Require: "UNCLEAR means no change", and the dropped plan items: the Point of Rocks forecast filter, `hist.cfs`,
  the travel term in the fidelity gate, the newer-issue rule, and the rule 4 extras in Python.

## Verdict per rule

| Rule | Verdict (both languages) | Audit |
|---|---|---|
| 1 Keep or change F0 (P, E at 6, 12, 24 h) | KEEP ×6 | **CONFIRMED.** Every D has its lower bound > 0 (F0 better); robust to b5, each rise out, and the 12-row exclusion. The py and R robustness variants differ (py re-tests the rising-trend point conditions per no_rise_k) but cannot matter because the base condition fails. |
| 2 A3p (F0-p0 on A3p rows) | UNCLEAR | **CONFIRMED.** No hi ≤ −1 at 6 or 12 h; intervals cross ±0.5, so not CLOSE. |
| 3 Item 24 (F0-t) | NOT_RECOMMENDED | **CONFIRMED WITH CAVEATS.** Literal rule result; the guard's yardsticks are biased and the effect is under 0.5 point (finding 2). |
| 4 A3r | REPORTED | **CONFIRMED WITH CAVEATS.** Backed/held MAE agree across languages; interval and within-row are R-only, and within-row is confounded by horizon (finding 4). |
| 5 Stage 2 (R inside the lead) | UNCLEAR | **CONFIRMED WITH CAVEATS.** Correct under the "both h" reading; the other reading gives CLOSE, with the same action (finding 3). |
| 6 Flips under Y2, Y3 | no flips | **CONFIRMED.** |
| Gate 1 code identity | pass | **CONFIRMED.** Exact. |
| Gate 2 fidelity | FAILED | **CONFIRMED FAILED.** It does not undermine the verdicts, but limits the claim to the tick-time rule (finding 1). |
