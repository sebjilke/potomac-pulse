# Third audit of the results

Independent audit by a fresh agent (Opus) on 2026-12-01. It wrote its own program from the plan before it opened the specification, the analysts' code or their files (`audit/`). It could not write a report file; its text is saved here as returned, followed by the orchestrator's rulings.

---

## 1. Verdict
**PASS WITH NOTES.** I wrote my own program from the plan before opening the specification or the analysts' files. It reproduces every quantity, count and label the analysts report, with no difference that changes anything. The data checks also pass: the MD5 matches, the pull equals the raw answers, 42 readings fetched afresh agree with the pull, and stopping checks 2 to 4 pass. The notes are about how much the result can carry, not about errors.

My program and tables are in `/Users/sebjilke/Desktop/PotomacPulse/analysis/sealed_rise_2026-11-30/audit/`:
- `audit.py`: the program, written from PLAN sections 1 to 9 and 12, the study spec 3.5 to 3.9 and 4.2 to 4.5, and the creek look spec 2.4.
- `compare.py`: the Part B comparison.
- `check_raw.py`: the check of the pull against the raw answers.
- Tables: `runs_main.csv`, `runs_creek.csv`, `labels.csv`, `split.csv`, `classes.csv`, `above_cap.csv`, `counts15.csv`, `report.txt`.

## 2. Part B: my numbers against `py/`
`r/` is byte-identical to `py/` (cmp on all 9 csv files).

| Compared | Values | Differences | Largest |
|---|---|---|---|
| Per run, both windows (80 runs): P, N, cap, capped, L3, rising, Y0, Y1, lag, S1, S2, k, rho, YE, CEF, C125, F0, c0, age, LF at the three clocks | 22 × 80 = 1,760 | 0 | 0 |
| Per cell (480 run-cells): y1, D, y2, seen, in_set | 2,400 | 0 | 0 |
| Errors e_P to e_F0 (480 × 8) | 3,840 | 2 | 1e-6 (last printed decimal) |
| nearer, and at_or_below_cap, on capped run-cells | 210 + 210 | 0 | 0 |
| excess_pct | 91 | 0 | 0 |
| labels (12 rows) | 12 | 0 | - |
| counts_a, set and split (all, below, above, rising) | all rows | 0 | - |
| counts_class at 15% (all, seen, not_seen) | 18 rows | 0 | - |
| counts_b, main and creek | 36 rows | 0 | - |
| counts_c, set "all" at 15%, 8 numbers | 96 rows | 0 | - |
| Run counts (49/3/31/3), duplicates (none), left out (none) | - | 0 | - |

The two differences in the errors:
- e_YE, creek 2026-11-27T02, y2_short: mine 52.054588, theirs 52.054587.
- e_CEF, creek 2026-11-27T12, y1_short: mine 45.248993, theirs 45.248994.

Both come from a different order of operations: I computed the error from values already printed with six decimals. They are not errors and change no count.

I did not compare `counts_c` at the 10% and 25% lines or its seen and not_seen sets row by row. Every input to those rows (all errors, and the seen and in_set marks) matched exactly.

## 3. Labels, main window, capped runs (mine = theirs)
| Cell | Not seen before: n, A, B, ties, label | All: n, A, B, ties, label |
|---|---|---|
| y1 central | 9, 9, 0, 0, helped | 15, 15, 0, 0, helped |
| y1 long | 10, 10, 0, 0, helped | 15, 15, 0, 0, helped |
| y1 short | 7, 7, 0, 0, helped | 15, 15, 0, 0, helped |
| y2 central | 9, 9, 0, 0, helped | 15, 15, 0, 0, helped |
| y2 long | 10, 10, 0, 0, helped | 15, 15, 0, 0, helped |
| y2 short | 7, 7, 0, 0, helped | 15, 15, 0, 0, helped |

The seen-before sets are central 6, long 5 and short 8, with A = n in every cell.

**Split of 6 (a)** (capped runs: at or below the cap / above the cap, with A and B among those above):

| Clock | y1 | y2 |
|---|---|---|
| Central | 9 / 6, A 6, B 0 | same as y1 |
| Long | 8 / 7, A 7, B 0 | same as y1 |
| Short | 15 / 0 | same as y1 |

The rising subset is identical, because all 15 capped runs had L > L3.

**Classes at 15%, all capped runs:**

| Cell | Both within | Rescued | Spoiled | Both off |
|---|---|---|---|---|
| y1 central | 1 | 14 | 0 | 0 |
| y1 long | 3 | 12 | 0 | 0 |
| y1 short | 0 | 8 | 0 | 7 |
| y2 long | 2 | 13 | 0 | 0 |
| y2 short | 0 | 7 | 0 | 8 |

Every miss by N is high. Every miss by P is high, and those occur only at the short clock.

**Counts of 6 (b), main window, n = 49 in every cell:**

| Cell | Above the cap (not seen) | ≥5% / ≥10% / ≥15% | Largest excess |
|---|---|---|---|
| y1 central | 6 (6) | 4 / 0 / 0 | 8.602582%, run 2026-11-29T02 |
| y1 long | 7 (7) | 5 / 4 / 2 | 15.351023%, run 2026-11-29T01 |
| y1 short | 0 | - | - |
| y2 central | 6 | 4 / 0 / 0 | 8.418239%, run 02 |
| y2 long | 7 | 5 / 4 / 1 | 15.142410%, run 01 |

All runs above the cap were capped runs. None reaches the 17.6% at which the card becomes badly low.

**Creek-fed window, y1 central:** 18 of 31 runs above the cap, largest excess 63.19% at 2026-11-26T16 (an uncapped run).

**Whole-rise clause, central clock, y1 and y2:** n = 15, k = 9 at or below the cap, j = 6 of those already known.

## 4. Part C, the data
1. **MD5:** `md5 -q data/tick_log_rise.csv` prints 071ce797e01a272bb3fe8f629c6564b5, equal to `tick_log_rise.result.txt`. 86 rows, 34 fields on every line.
2. **Pull against the raw answers:** every value and time of all three series agrees.
   - Little Falls 1,979, Difficult Run 658 and Edwards Ferry 660 readings; 0 differences in time, value, value_raw or qualifier.
   - One timeSeries and one value block per file. No duplicate times, no gap over 15 minutes, no absent values, all qualifiers P. The service was the old one.
   - The fetch was at 2026-12-01 21:16 UTC, after the plan's earliest time of 2026-11-30 20:00.
   - The script's parse matches the plan. One edge case: `float("inf")` would pass as a number, but nothing like it occurs.
3. **Fresh USGS readings:** fetched about 21:39 UTC on 2026-12-01 from `waterservices.usgs.gov/nwis/iv` with only site, parameter, startDT, endDT and format. 42 readings compared, 0 differences. The ones that matter:

| Site | Time UTC | Pull | Now | Used for |
|---|---|---|---|---|
| 01646500 LF | 11-29 02:15 / 02:20 | 17300 / 17400 | 17300 / 17400 | y1 central, run 11-29T00 (not seen) |
| 01646500 LF | 11-29 03:15 / 03:20 | 19400 / 19600 | 19400 / 19600 | y1 central, run 01 |
| 01646500 LF | 11-29 03:45 / 03:50 | 20600 / 20700 | 20600 / 20700 | y1 long, run 01 (largest excess) |
| 01646500 LF | 11-29 04:10 / 04:15 | 21500 / 21800 | 21500 / 21800 | y1 central, run 02 (largest excess) |
| 01644148 EF | 11-29 18:30 / 18:45 | 9.51 / 9.48 | 9.51 / 9.48 | the logged-stage difference |
| 01646000 DR | 11-29 00:30 / 00:45 | 38.1 / 38.1 | 38.1 / 38.1 | y2, runs of 11-28 |

4. **Edwards Ferry difference, run 2026-11-29T19:** the log has `ef_h` 9.51 at `ef_hT` 18:45 UTC. Both the pull and USGS today have 9.48 at 18:45 and 9.51 at 18:30. So the app held the 18:30 value under the 18:45 stamp, or USGS revised it within minutes. This changes nothing:
   - No rule of the plan reads the logged `ef_h`. Rho reads stages from the pull at t − 0.64·lag and at lf_qT − lag, both hours earlier.
   - The run is not capped and lies in no label set. Only the app's own N for that run could have moved, and only by a trifle.
   - It is the only stage difference out of 86. Little Falls at `lf_qT` equals the log on all 86 rows, and `ef_type` agrees on all of them.
5. **Stopping checks, recomputed from the log:**
   - **Check 2:** passes. rnd(raw) 20541, rnd(corr.c) 4062, corr.unc 16479.3, in.lf.q 12400, ceil.lim 14880, final 14880, bound true.
   - **Check 3:** passes. All 34 creek-window and lead-in rows, 32 shared columns each, equal `creek_look_2026-11-27/data/tick_log_event.csv`: 1,088 cells, 0 differences.
   - **Check 4:** passes. `ceil_bound` equals `corr_unc > ceil_lim` on all 86 rows (no near ties). `ceil_lim` is within 0.05 of 1.2·L on every row. Final is within 1 of rnd(lim) on all 35 capped rows.
   - **Also:** the five Little Falls values written down on 28 November equal the pull. Little Falls peaked at 33,000 (12:45 to 14:05 UTC on 11-29), before 11-30 00:00, so the falling side is covered.

## 5. Part D, method
- **A1 (major, for wording).** All 15 capped runs are one unbroken stretch (11-28T18 to 11-29T08), all on rising water. The 9 not-seen runs at the central clock are 11-29T00 to 08. "15 of 15" and "9 of 9" are hourly runs of one episode, not independent evidence. The plan says this (section 0); the report must too.
- **A2 (major, for wording).** On three of the nine not-seen runs, "helped" was guaranteed no matter what the clock was. For runs 06, 07 and 08 the midpoint of P and N (33,601, 34,838, 35,818) lies above the crest of the rise (33,000), so Little Falls never reached it. The other six were decided by how far N (about 27,000 to 34,400) overshot.
- **A3 (minor, robustness: helps the reading).** The not-seen label "helped" survives a slower clock up to about 1.75× central. Little Falls first reached each run's midpoint at these multiples of the central clock: 00 at 1.84, 01 at 1.78, 02 at 1.54, 03 at 1.49, 04 at 1.58, 05 at 2.12.
   - Around 1.6×, three runs flip and A = 6 of 9: still "helped".
   - Around 1.8×, four or five flip and A ≤ 5: "no clear difference".
   - The long clock is 1.23×. The 2.0-hour hold above 20,000 cfs makes the yardstick late on rising water, which favours the model, so it cannot have produced "helped".
- **A4 (minor).** As the plan foresaw, the short clock is nearly forced: the yardstick was at or below the cap on 15 of 15 capped runs. It is not evidence for the cap.
- **A5 (minor).** Runs 11-29T00 and 01 count as "not seen before", but section 7 calls them partly foreseeable from what was seen at 01:50 UTC, and an official forecast of 21,000 cfs was known. Both lie above the cap at the central clock: 4.20% and 8.58%. That qualifier belongs next to the headline.
- **A6 (minor).** I found no departure in `ANALYSIS_SPEC.md` v1.1 from the plan that could change a count or label. Its stated readings all match how I read the plan independently:
   - `t` is the tick; `S2` is read at lf_qT − lag; DR at tq − (7.3/9.1)·c.
   - Range ends are included; a 60-minute gap is bridged.
   - The seen mark is per clock, by the Little Falls time; the creek window is all seen.
   - Ties go into n; the 0.1 tolerance is compared in tenths.

   No tie, no gap, no out-of-range value, no missing row and no lead-in problem occurs, so none of these choices is ever exercised.
- **A7 (minor, housekeeping).**
   - An unexplained file `data/0` (86 lines of "4" or "5", 39 and 47) sits in the read-only data folder. It is probably a stray shell redirect. It feeds nothing but has no generating script.
   - `py/__pycache__/` is a leftover.

   I touched neither.
- **A8 (minor).** The readings are provisional. They agreed with USGS at 21:39 UTC on 2026-12-01; a later revision could move every number.

**Three capped runs checked by hand (main window):**
1. **Run 2026-11-28T20** (tick 20:01:00.825, seen before).
   - L = 12,400, so c0 = 98.2·12400^−0.3935 = 2.406302 h (2:24:22.7). Yardstick time 22:25:23.5.
   - Little Falls 22:25 = 13,000 and 22:30 = 13,100, so T1 = 13,000 + 100·(23.5/300) = 13,007.84.
   - P = 14,880, N = 16,479. |P−T| = 1,872, |N−T| = 3,471, so P is nearer. T is below the cap.
2. **Run 2026-11-29T02** (tick 02:01:01.652, not seen, central).
   - L = 16,500, so c0 = 2.150461 h (2:09:01.7). Yardstick time 04:10:03.3.
   - Little Falls 04:10 = 21,500 and 04:15 = 21,800, so T1 = 21,500 + 300·(3.3/300) = 21,503.31.
   - P = 19,800, N = 28,663. |P−T| = 1,703, |N−T| = 7,160, so P is nearer.
   - Excess = (21,503.31 − 19,800)/19,800 = 8.60%: the largest excess at the central clock.
3. **Run 2026-11-29T01** (tick 01:01:02.083, not seen, long clock).
   - L = 14,900, so c0 = 2.238529 h and long = 2.753391 h (2:45:12.2). Yardstick time 03:46:14.3.
   - Little Falls 03:45 = 20,600 and 03:50 = 20,700, so T1 = 20,600 + 100·(74.3/300) = 20,624.76.
   - P = 17,880, N = 28,655. |P−T| = 2,745, |N−T| = 8,030, so P is nearer.
   - Excess 15.35%, the largest at the long clock. P's error is −13.3% (within 15%); N's is +38.9%.

## 6. What the report must and must not say
**Must say:**
- The headline, as the rule gives it: "On the part of this rise that nobody had seen, the cap helped", with y1 and y2 agreeing. Beside it: "if the water was slower" helped, and "if the water was faster" helped. The faster-water label is forced and is not evidence.
- The counts as "9 of 9 hourly runs of one night", from one rising episode. Three of the nine were decided because the model's number stayed above the crest Little Falls ever reached (A1, A2).
- That runs 00 and 01 were partly foreseeable and a forecast was known (A5).
- The whole-rise sentence only with its clause: "of its 15 capped hourly runs, 9 had Little Falls later at or below the cap, where the card is the nearer number whatever the model said; of those, 6 were already known on 28 November."
- The fixed sentence of 6 (b): "At the central clock, against yardstick 1, Little Falls later read above the cap on 6 of 49 hourly runs (of them, 6 not seen before); the largest excess was 8.6% of the cap, at the run of 2026-11-29T02." At the long clock it is 7 of 49 (7 not seen), largest 15.4% at 2026-11-29T01. At the short clock it is 0 of 49.
- The Edwards Ferry stage difference at 2026-11-29T19, and that it changes nothing.
- That the readings are provisional.

**Must not say:**
- Anything general about the cap.
- That this tests or confirms the replay.
- Any label built on the four classes ("rescued" 14 of 15 is the class built to show gains).
- Any ranking of Y0, Y1, YE, CEF, C125 or F0.
- That the yardstick is the flow at Great Falls.
- That the log is what the owner saw on screen.

---

## Rulings of the orchestrator (2026-12-01)

| Note | Ruling | Where in `REPORT.md` |
|---|---|---|
| A1 (major, wording) one unbroken stretch, one episode | **Taken up** | 1, 2 |
| A2 (major, wording) three of the nine runs not seen before were settled whatever the clock | **Taken up.** The three midpoints and the crest were recomputed by the orchestrator from the analysts' files: 33,601, 34,838 and 35,818 cfs against a highest reading of 33,000 cfs | 1, 3 |
| A3 (minor) how slow the clock would have to be | **Taken up as the auditor's figure, outside the plan.** The six multiples were recomputed by the orchestrator from the pulled readings: 1.48 to 2.09 against the auditor's 1.49 to 2.12 (3.1 to 4.2 hours after the run); the small differences come from how the crossing time is read | 3 |
| A4 (minor) the faster clock is nearly forced | **Taken up** (already in the rule) | 1 |
| A5 (minor) the first two runs "not seen before" were partly foreseeable; a forecast was known | **Taken up, beside the headline** | 1 |
| A6 (minor) no departure of the specification from the plan | Noted | 9 |
| A7 (minor) the stray file `data/0` and `py/__pycache__/` | **Not committed, not deleted.** Both are put to the owner | 12 |
| A8 (minor) readings provisional | **Taken up** | 2 |
| Not compared row by row by the auditor: `counts_c` at the 10% and 25% lines and its seen and not-seen sets | Said in the report; every input of those rows matched | 9 |
