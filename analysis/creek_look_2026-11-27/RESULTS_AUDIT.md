# Results audit: creek look of 26 and 27 November 2026 (third, independent auditor)

Date: 2026-11-28. Scope: the twenty output files in `py/` and `r/`, against `PLAN.md` (v2), `ANALYSIS_SPEC.md` (v1.2, SHA-256 `4f496365...dfa8fbc`, unchanged) and its clarifications C1 to C3. My own code was written from the specification and the raw inputs before I read either analyst's script; it lives in the scratch folder `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/creek_results_audit/` (`event_audit.py`, `record_audit.py`, `extra_event.py`, `extra_record.py`, `exp3.py`, `fetch_usgs.py`, `parse_usgs.py`, raw USGS answers in `usgs_raw/`, my tables `*_mine.csv`). Nothing in the repository was changed except this file.

## Verdict: PASS WITH NOTES

The numbers are right. Every row I recomputed matches the files exactly, as written to six decimals, and the five USGS checks (62 single readings and 5 hourly medians) match the data used. No result rests on arithmetic that I could fault. The checks that can fail worked: they refute the central and ceiling scenarios on the event at every clock, in both views, by a wide margin that does not depend on the choice of the pre-storm flow. The notes concern what the numbers mean. The floor scenario's "near the line" result on the event is caused by gauge noise before the storm, not by creek water. The reading-rule label "in between" sits on a knife edge. Most "explained" hours were only just badly low. And on the event, how the app is judged depends more on the clock and the cap than on the creek. None of this is a blocker. All of it must be said in the owner's report.

## Findings

1. **MAJOR. The floor scenario is "near the line" on the event because of noise before the storm, not because of creek water.** `A5_refuted.csv`, main view, floor: 50 minutes below P0 at every clock (`5 * n_below_truthgrid` = 60), which is inside the 45 to 75 minute band where specification 13.3 requires the words "near the line". All 10 points below lie between 26 Nov 12:03 and 14:10 UTC (truth time), before the storm reached Little Falls. On 7 of them (8 at the short clock) Little Falls itself is below P0, and the amount taken off is only Difficult Run's base flow (12 to 24 cfs). P0 = 1,640 cfs is a single 5-minute reading at a local high: the readings of 11:00 to 13:00 run from 1,450 to 1,730 cfs (the gauge steps by about 40 to 120 cfs between readings), the median of 06:00 to 12:00 is 1,480 and of 12:00 to 13:00 is 1,620. After 26 Nov 15:00 the floor scenario's lowest flow at the falls is 1,766 to 1,799 cfs, above any reasonable P0. With P0 between 1,480 and 1,560 the floor has 0 to 20 minutes below; with P0 = 1,730 (the reading 45 minutes later) it would have 105 minutes and be "refuted", all of them before the storm. So the floor scenario's pass is sound during the storm, but the check's margin on it measures gauge noise. The report must say "near the line" and give this reason. The refutations of central and ceiling do not depend on P0: from P0 = 1,480 to 1,730 they stay at 160 to 900 minutes below, nearly all of it after 15:00.

2. **MAJOR. The label "in between" sits on a knife edge; the fixed lags L1 and L3 give "large".** Floor net shares (shown): central clock 25.81, long 24.02, short 21.10; precap 27.94, 26.88, 21.58. The "large" bar is 25 on all three clocks, so the short clock alone decides the label for precap, and the long and short clocks for shown. `main_central` is "large" for both numbers; L1 (25.71) and L3 (25.18) give "large", L5 (18.78) gives "in between". My leave-one-test-year-out at the central clock gives net floor 23.5 to 28.0; single test years run from 11.6 (2024) to 35.1 (2020). The design period, shown beside, gives 21.8 to 25.6. So the label could easily have come out "large". It is not evidence that the effect is moderate rather than large. The honest reading is a net share of about 21 to 26 points in the floor scenario, near the bar. The "small" branch rests on the central scenario, which is refuted for the event at all three clocks (B12 = 0:0). It does not change the label, because the floor nets (at least 21) are far above 10 and the central explained share cannot be smaller than the floor's by much. The report must say both things in the sentence that states the label (specification 13.7).

3. **MAJOR. Most "explained" hours were only just badly low.** Central clock, floor, shown, Little Falls rising test hours: 170 of the 291 explained hours (58%) had an error against Little Falls between -20% and -15%. By band: -25% to -15%: 224 of 515 explained (43%); -40% to -25%: 58 of 310 (19%); -40% or worse: 9 of 128 (7%). Deep misses mostly stay deep: 656 of 953 badly low hours (69%) stay badly low against the flow at the falls in the floor scenario. The placebos take out part of the threshold effect (P1 explains 24 hours, all in the -25% to -15% band; P2 explains 45). But P1 subtracts only a typical base flow, so neither placebo tests a subtraction of storm size at the wrong time. P2 comes closest to that, and it gives the larger share on every row.

4. **MAJOR. On the event, how the app is judged depends more on the clock and the cap than on the creek.** At the measured central clock, the app's shown number is badly low against Little Falls on the runs of 26 Nov 09:01 to 20:01 (-16.8% to -43.1%). Taking off the measured creek moves these only to -16.2% to -38.4% through the 19:01 run (the 20:01 run moves from -20.4% to +9.2%). From the 21:00 run to the 03:01 run of 27 Nov, the shown number is within 15% of Little Falls but badly high against the floor flow at the falls (+19.9% to +76.3%). On all 20 runs from 26 Nov 20:01 to 27 Nov 15:01 the cap holds. There the shown number is 120% of the Little Falls reading the run held and says nothing about the model. The number before the cap was +68% to +130% above Little Falls on the runs of 22:01 to 07:01, and +142% to +219% above the floor flow at the falls on 27 Nov 00:01 to 05:01. At the app's own clock (`due`, about 9.3 to 13.4 hours on these runs, against 3.0 to 5.6 hours on the measured clock), the shown number is badly low against Little Falls on every run from 26 Nov 03:00 to 27 Nov 10:01 (-16% to -63%). So "the app looked low on 26 and 27 November because of the creeks" is not what the event shows. At the measured clock, creek water explains a small part of the early miss. The look computes no creek water at the app's own clock (by design), so it says nothing about the miss there. After about 21:00 the shown number is the cap, and the model before the cap was far too high.

5. **MINOR. The group `falls_rising` is picked on the refuted central scenario, and on it the floor net share is lower.** Floor net (shown): 9.8, 8.9 and 18.7 at the central, long and short clocks (my count; explained 161 of 1,095, 163 of 1,229, 143 of 527); precap 11.1, 10.9, 19.8. That is far below the 21 to 26 on Little Falls rising hours. This is expected: hours when only Little Falls rose (the creek artefacts) are left out of this group. But the group is selected through `Tc`, the central scenario at the central clock, which is refuted for the event. The group also leans low by selection (specification 13.5). The report must say both beside every `falls_rising` table.

6. **MINOR. The per-row floor removes almost nothing.** Floor scenario, Little Falls rising test hours: 3 of 294 candidate hours fail it (`within_breaks_floor`, central clock), and 70 of 4,464 rows break it. On the event, the central scenario's rows are mostly `ok` (147 of 174) although the scenario is refuted, because `m24` (the lowest of 24 hours, 1,410 cfs) is far below the pre-storm flow. The per-row floor is a weak check. A pass on it should not be cited as evidence.

7. **MINOR. The direction of every paired difference is fixed by construction.** Difficult Run never reads below 3 cfs, so `B > 0` on every hour and `e_falls > e_lf` always. Therefore `d_low <= 0`, `d_high >= 0` and `d_bias > 0` in every row, and the central and ceiling scenarios exceed the floor in B by construction. Only the sizes carry information. On creek hours the change is also large in size by construction (specification note).

8. **MINOR. B4 (the long-run level) is mostly base flow, not storm water.** In the test years the floor scenario's ratio of means is 0.696% (real), 0.336% (P1) and 0.695% (P2). The mean share is 0.925% (real) and 1.148% (P2). P2 is higher than the real source because shifting Difficult Run by 14 days puts its peaks on low-flow hours. The level that the app's learned corrections already carry is about 0.7% (floor) to 1.4% (central) of Little Falls by volume. Most of it would be there with no storm on the day.

9. **MINOR, information. An event volume check (not in the plan) agrees with the refutation, weakly.** Over 26 Nov 12:00 to 27 Nov 12:00, Little Falls rose by 58,209 cfs-hours and Seneca plus Broad Run rose by 31,508 (no time shift), which leaves 26,701. B was 14,142 in the floor scenario (passes), 29,185 in central and 32,946 in ceiling (both exceed). To 28 Nov 00:00 every scenario passes. Water from Seneca and Broad Run arrives late, which makes the check too strict at the earlier window end. Information only.

10. **MINOR. The record: the central scenario also breaks the volume check on 2 of 48 usable test rises, and the ceiling on 4 to 5.** The rises are S54 (Oct 2021) and S74 (Sep 2023), plus S45 and S64 for the ceiling, and S53 at the short clock. B would be 53% to 96% of the Little Falls rise volume there. The floor breaks it on none (0 of 30 design and 48 test rises at every clock). With the event refutation, this is a second, independent sign that doubling Difficult Run is too much on creek-fed rises, or wrongly timed.

11. **No finding on the analysts' judgment calls or the clarifications.** Every listed judgment call is a choice of reading or writing method that leaves the numbers alone (the outputs are byte-identical across two implementations that made different such choices, and my third implementation matches). C1 fixes the order of `listing_rows.csv` only. C2 and C3 correct two unit-test expectations; with the rule as written (product first; all three creek-hour conditions), my own code gives the same group counts (`falls_rising` 4,450 and 4,568; `creek_hours` 962 and 1,418). The timing construction matches plan section 2: `xDR = tau - (7.3/9.1) c`, `xN = tau - (2.3/9.1) c`; truths read at the exact time on the event, with no staircase; hourly medians placed at hour start plus 22.5 minutes for both Little Falls and Difficult Run, with the replay tool's one-neighbour rule; the clock read on `lfCap` (record) and `lf_q` (event). I found no shared misreading. Two literal readings of the plan cost something and are disclosed in specification 14: P0 as one reading (finding 1), and the refutation minutes counted on estimate time.

## 1. Agreement and inputs (task 1)

- `cmp` on all 20 files: 20 of 20 byte-identical. `tools/compare_analysts.py py r`: "20 IDENTICAL ... AGREE".
- `checks.csv`: 100 rows, 83 `P`, 17 `I` (information), 0 `F`.
- Input SHA-256: all eight match specification 1.1 (hourly `d1d3f6a5...`, drh `fc35a7fc...`, shadow `dcc63931...`, units `9f912c54...`, boot `71d75af9...`, event `90b801c0...`, ticks `4b1ac176...`, events `978c6c2f...`). MD5 of the log extract `46c312dc79d5f436d03cbe0561cb6df8`, as stated.

## 2. My recomputation (task 2)

Written from the specification alone (my own time and calendar code, maps, `H()` and `E()` readers, sums in plain loops).

| Table | Rows compared | Mismatches |
|---|---|---|
| A1, floor scenario, central clock (every field: c, tau, t_lf, m24, b, share, tf, state, both errors against both truths, shown, precap, cap, lf_q, dr_q) | 58 | 0 |
| A2 (all rows: n_grid, n_skipped, v_lf, v_b, share, refuted) | 18 | 0 |
| A5 (all rows and columns, both views, with n_below_lf_alone, n_below_truthgrid, min_tf, min_tau) | 15 | 0 |
| reading_rule (all 40 rows, shares, net shares and labels) | 40 | 0 |
| B3, real source, groups lf_rising, falls_rising, creek_hours, both periods, both numbers, nine cases | 108 | 0 |
| B1 (all sources, periods, groups, scenarios) | 126 | 0 |
| B4 | 54 | 0 |
| B5_summary, plus v_lf, v_creeks, v_b, b_share of the 696 usable B5_rises rows | 18 + 696 | 0 |

Base-set group counts from my code: design all 60,663, lf_rising 4,428, rl_large 275 (creek-fed 167, not 108); test all 60,120, lf_rising 4,514, rl_large 452 (159, 293). All as in specification 3.2.3. On base hours without the cap, shown equals `floor(rawUnc - corrUsed + 0.5)` on every hour (0 exceptions).

**A5, mine = file:**

| view | clock | scenario | n_eval | minutes_below | 5 x below LF alone | 5 x truthgrid | min T_falls | at (truth time) | refuted |
|---|---|---|---|---|---|---|---|---|---|
| main | central | floor | 467 | 50 | 35 | 60 | 1561.7 | 26 Nov 12:13 | 0 |
| main | central | central | 467 | 285 | 35 | 270 | 1037.9 | 27 Nov 01:29 | 1 |
| main | central | ceiling | 467 | 370 | 35 | 345 | 635.8 | 27 Nov 01:29 | 1 |
| main | long | floor | 475 | 50 | 35 | 60 | 1548.9 | 26 Nov 12:15 | 0 |
| main | long | central | 475 | 260 | 35 | 245 | 1170.9 | 27 Nov 02:00 | 1 |
| main | long | ceiling | 475 | 350 | 35 | 320 | 777.2 | 27 Nov 02:00 | 1 |
| main | short | floor | 442 | 50 | 40 | 60 | 1562.8 | 26 Nov 12:04 | 0 |
| main | short | central | 442 | 485 | 40 | 500 | 899.2 | 27 Nov 00:41 | 1 |
| main | short | ceiling | 442 | 760 | 40 | 750 | 496.7 | 27 Nov 00:41 | 1 |
| dead_shape | central | central | 467 | 605 | 35 | 545 | -1148.9 | 26 Nov 21:57 | 1 |
| dead_shape | central | ceiling | 467 | 655 | 35 | 630 | -2329.2 | 26 Nov 21:57 | 1 |
| dead_shape | long | central | 475 | 570 | 35 | 555 | -854.9 | 26 Nov 22:16 | 1 |
| dead_shape | long | ceiling | 475 | 645 | 35 | 615 | -2034.6 | 26 Nov 22:16 | 1 |
| dead_shape | short | central | 442 | 640 | 40 | 615 | -2094.4 | 26 Nov 21:04 | 1 |
| dead_shape | short | ceiling | 442 | 665 | 40 | 645 | -3280.4 | 26 Nov 21:04 | 1 |

P0 = 1,640.0. Dead Run scale s = 31.014; largest `n_dead` 4,746 cfs (run 26 Nov 16:01, long clock), against Difficult Run's own peak of 1,610 cfs. A refutation of the Dead Run view refutes that shape, not the main view a second time.

**A2, mine = file (share of the Little Falls rise volume that came in below the falls, %):**

| end | clock | floor | central (refuted) | ceiling (refuted) |
|---|---|---|---|---|
| 27 Nov 12:00 | central | 24.30 | 50.14 | 56.60 |
| 27 Nov 12:00 | long | 23.75 | 49.42 | 55.84 |
| 27 Nov 12:00 | short | 25.88 | 52.28 | 58.88 |
| 28 Nov 00:00 | central | 10.66 | 21.74 | 24.51 |
| 28 Nov 00:00 | long | 10.51 | 21.55 | 24.31 |
| 28 Nov 00:00 | short | 11.09 | 22.34 | 25.16 |

V_LF = 58,209 and 151,027 cfs-hours; floor V_B 13,823 to 15,064, and 15,878 to 16,755. No grid point is skipped.

**A1, floor scenario, central clock, selected runs (mine = file; full table in `a1_floor_central_mine.csv`):**

| run (UTC) | truth time | T_LF | B floor | share % | T_falls floor | state | shown | e shown vs LF | e shown vs falls | precap | e precap vs LF | cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26 Nov 09:01 | 26 Nov 14:31 | 1816 | 13.7 | 0.8 | 1803 | ok | 1511 | -16.8 | -16.2 | 1511.0 | -16.8 | 0 |
| 26 Nov 13:01 | 18:14 | 2350 | 46.0 | 2.0 | 2304 | ok | 1683 | -28.4 | -27.0 | 1683.0 | -28.4 | 0 |
| 26 Nov 16:01 | 21:09 | 3544 | 268.6 | 7.6 | 3276 | ok | 2017 | -43.1 | -38.4 | 2016.9 | -43.1 | 0 |
| 26 Nov 19:01 | 23:37 | 4253 | 741.9 | 17.4 | 3511 | ok | 2875 | -32.4 | -18.1 | 2875.5 | -32.4 | 0 |
| 26 Nov 20:01 | 27 Nov 00:22 | 4144 | 1121.1 | 27.1 | 3023 | ok | 3300 | -20.4 | +9.2 | 3538.6 | -14.6 | 1 |
| 26 Nov 22:01 | 01:50 | 4230 | 1560.0 | 36.9 | 2670 | ok | 4632 | +9.5 | +73.5 | 7096.3 | +67.8 | 1 |
| 27 Nov 00:01 | 03:43 | 4783 | 1580.2 | 33.0 | 3202 | ok | 5004 | +4.6 | +56.3 | 9843.9 | +105.8 | 1 |
| 27 Nov 03:01 | 06:35 | 5504 | 950.9 | 17.3 | 4553 | ok | 5460 | -0.8 | +19.9 | 11016.1 | +100.2 | 1 |
| 27 Nov 08:01 | 11:13 | 7160 | 342.0 | 4.8 | 6818 | ok | 7200 | +0.6 | +5.6 | 12614.1 | +76.2 | 1 |
| 27 Nov 16:01 | 18:44 | 9870 | 166.3 | 1.7 | 9704 | ok | 10656 | +8.0 | +9.8 | 10656.0 | +8.0 | 0 |
| 27 Nov 22:01 | 28 Nov 00:38 | 9680 | 104.7 | 1.1 | 9575 | ok | 11441 | +18.2 | +19.5 | 11440.8 | +18.2 | 0 |

**reading_rule.csv, mine = file (net share, percentage points):**

| number | case | explained | P1 | P2 | net | refuted on event |
|---|---|---|---|---|---|---|
| shown | central floor | 30.54 | 2.52 | 4.72 | 25.81 | no |
| shown | long floor | 29.43 | 3.10 | 5.41 | 24.02 | no |
| shown | short floor | 28.21 | 3.50 | 7.11 | 21.10 | no |
| shown | central central | 35.47 | 4.93 | 7.56 | 27.91 | yes |
| shown | long central | 35.54 | 5.71 | 8.71 | 26.83 | yes |
| shown | short central | 30.77 | 6.29 | 8.98 | 21.78 | yes |
| precap | central floor | 32.58 | 2.71 | 4.64 | 27.94 | no |
| precap | long floor | 31.75 | 3.10 | 4.87 | 26.88 | no |
| precap | short floor | 28.54 | 3.54 | 6.96 | 21.58 | no |
| shown | L1 k1 / L3 k1 / L5 k1 | 30.43 / 30.12 / 23.19 | | | 25.71 / 25.18 / 18.78 | |
| precap | L1 k1 / L3 k1 / L5 k1 | 32.24 / 32.24 / 24.43 | | | 27.60 / 27.38 / 20.02 | |

Labels (mine = file), shown and precap alike: main "in between"; main_central "large"; L1 "large"; L3 "large"; L5 "in between".

**B3, Little Falls rising, test years, real source, shown (mine = file):**

| clock | scenario | n | badly low vs LF | stays low | explained | within, breaks floor | turns high | within that turn high |
|---|---|---|---|---|---|---|---|---|
| central | floor | 4464 | 953 | 656 | 291 | 3 | 3 | 128 of 3374 |
| central | central (refuted) | 4464 | 953 | 480 | 338 | 24 | 111 | 340 |
| central | ceiling (refuted) | 4464 | 953 | 454 | 321 | 30 | 148 | 398 |
| long | floor | 4476 | 999 | 699 | 294 | 3 | 3 | 117 of 3359 |
| short | floor | 4470 | 858 | 610 | 242 | 1 | 5 | 287 of 3311 |

Precap, central floor: 884 badly low, 591 stay low, 288 explained, 3 within but breaking the floor, 2 turn high; 92 of 3,058 within turn high.

**B1, test years, real source (mine = file):**

| group | scenario | n | median % | mean % | p90 | p99 | share of hours at 10% or more |
|---|---|---|---|---|---|---|---|
| all | floor | 59708 | 0.50 | 0.92 | 1.39 | 9.96 | 1.00 |
| all | central | 59708 | 1.01 | 1.87 | 2.85 | 20.13 | 2.55 |
| lf_rising | floor | 4464 | 0.82 | 3.42 | 10.32 | 27.90 | 10.42 |
| lf_rising | central | 4464 | 1.68 | 6.77 | 20.41 | 53.36 | 21.30 |
| rl_large_creekfed | floor | 159 | 3.55 | 6.47 | 18.92 | 27.74 | 23.90 |
| creek_hours (large by construction) | floor | 1418 | 8.94 | 11.24 | 21.18 | 34.24 | 41.96 |

**B4, test years (mine = file):** floor mean share 0.925 / 0.924 / 0.930 (central / long / short clock), ratio of means 0.696 / 0.696 / 0.694; central 1.869 / 1.870 / 1.866 and 1.401 / 1.404 / 1.391. P1 floor 0.539 and 0.336; P2 floor 1.148 and 0.695.

**B5_summary (mine = file):** floor: B at least 10% of the rise volume on 14 (short 15) of 48 usable test rises and 3 (short 5) of 30 design rises; at least 25% on 8 (long 7) test and 0 design rises; breaks 0 everywhere. Central: 19 / 13 test, breaks 2. Ceiling: 22 to 23 / 14 to 15, breaks 4 (short 5). No `rhs_negative`.

## 3. The checks that can fail (task 3)

- **Refuted for the event:** central and ceiling at all three clocks in the main view (260 to 760 minutes below P0), and all six Dead Run shape cases (570 to 665 minutes; the flow at the falls goes negative, to -855 to -3,280 cfs). Floor: not refuted at any clock (50 minutes, near the line, see finding 1).
- **Named as refuted and kept out of ranges:** `refuted_event` = 1 on every central and ceiling row of A2, B2, B3 and reading_rule. `B2_envelope.csv` `_unrefuted` columns use the three floor cases only, so they are a range over clocks only (the report must say so, specification 13.5). For example, test, lf_rising, shown, low_falls: all nine cases 10.13 to 15.62; unrefuted 13.65 to 15.62.
- **Does any headline rest on a refuted scenario?** The reading-rule label's "small" branch does (central scenario), but the label would be the same without it (finding 2). The group `falls_rising` is selected through the refuted central scenario (finding 5). Plan section 6 expectations 1 to 4 are phrased in the central case. Nothing else does, provided the report leads with the floor scenario.
- **Volume check per rise:** floor 0 breaks; central 2 of 48 test rises (0 of 29 design); ceiling 4 to 5 test (0 design).
- **Per-row floor:** weak (finding 6). Impossible rows on the record: 0 in every case (I03 = 0). On the event, the floor scenario has no impossible row; the Dead Run shape has 4 (central) and 6 (ceiling).
- **Placebos:** P1 explains 2.5 to 3.5% of badly low hours, P2 4.4 to 7.1% (floor, shown). So 15% to 25% of the floor's explained share would also appear with no creek water of the day. P1 lowers the share of badly-low hours on Little Falls rising test hours by 0.54 points and P2 by 1.08, against 6.65 for real Difficult Run (floor, central clock).

## 4. The log extract (task 4)

All 64 runs checked, not only five. `lf_q` equals the Little Falls reading of the pull at `lf_qT` on 63 runs. The 64th (28 Nov 03:01) holds a reading of 02:50, after the end of the pull (01:50); this is check E03. `dr_q` equals the Difficult Run reading at `dr_t` on 64 of 64 runs. Examples:

| run | lf_q at time | pull | dr_q at time | pull |
|---|---|---|---|---|
| 25 Nov 12:01 | 1480 @ 11:50 | 1480 | 11.6 @ 11:15 | 11.6 |
| 26 Nov 12:01 | 1560 @ 11:50 | 1560 | 15.2 @ 11:15 | 15.2 |
| 26 Nov 20:01 | 2750 @ 19:50 | 2750 | 532 @ 19:15 | 532 |
| 27 Nov 00:01 | 4170 @ 26 Nov 23:50 | 4170 | 1590 @ 23:15 | 1590 |
| 27 Nov 04:01 | 4810 @ 03:50 | 4810 | 1090 @ 03:15 | 1090 |
| 27 Nov 08:01 | 6000 @ 07:50 | 6000 | 412 @ 07:15 | 412 |
| 27 Nov 16:01 | 9130 @ 15:50 | 9130 | 185 @ 15:15 | 185 |

`ceil_lim` = 1.2 x `lf_q` on every run, and `ceil_bound` is true exactly when `corr_unc` exceeds `ceil_lim`. In A1, `lf_q`, `dr_q`, `shown`, `precap`, `ceil_lim` and `capped` equal the extract on all 58 central-clock rows. The Difficult Run reading the job held was 35 to 45 minutes old (15-minute gauge).

## 5. USGS service (task 5)

Request pattern of the clock study's fetch script: `waterservices.usgs.gov/nwis/iv/`, only `sites`, `parameterCd=00060`, `startDT`, `endDT`, `format=json`, no key, no custom header, five requests at 1.2 s intervals, answers saved in `usgs_raw/`. Still qualifier `P`.

| check | USGS now | data used | result |
|---|---|---|---|
| Difficult Run 01646000, 26 Nov 22:00 to 27 Nov 01:00, 13 readings incl. 23:00 (1560), 23:15 (1590), 23:30 (1610, peak), 23:45 (1610) | as listed | event pull identical | 13 of 13 equal |
| Little Falls 01646500, 26 Nov 11:00 to 13:00, 25 readings incl. 12:00 = 1640 (P0) | as listed | identical | 25 of 25 equal |
| Little Falls 01646500, 27 Nov 19:00 to 20:30, 19 readings incl. peak 10100 at 19:40 | as listed | identical | 19 of 19 equal |
| Difficult Run hourly median 2023-09-24 00:00 and 01:00 (rise S74, test years) | 673.5, 874.0 | `difficult_run_hourly.csv` 673.5, 874.0 | equal |
| Little Falls hourly median 2023-09-24 02:00, 03:00, 04:00 | 2900, 2960, 3010 | `hourly_backtest_data_v39.csv` same | equal |

No revision since the pull of 28 Nov about 02:55 UTC. The readings remain provisional.

## 6. Shared misreading or departure from the plan (task 6)

Read as a lawyer would: the specification follows the plan's words. Where the plan is open, the specification writes the choice down (section 14), and I found none that departs from the plan's meaning. Points the owner should know:
- P0 as one reading: literal ("Little Falls at 26 November 12:00 UTC"), but noisy (finding 1).
- The refutation counts minutes on the 5-minute grid of estimate times and applies the window to the truth time. For the floor, every below point is pre-storm, so the choice does not matter; for central and ceiling the margins are large.
- The reading rule's "small" test uses the central scenario, as the plan wrote before the audit. The plan's "not part of any range" applies to ranges, not to the label; the report must still name it (finding 2).
- `falls_rising` uses the central scenario, as the plan wrote (finding 5).
- The analysts' judgment calls: all harmless (finding 11). C1 to C3 changed no number.
- Timing: as plan section 2 (finding 11). One small point that is not a misreading: the hourly medians of recent Little Falls 5-minute data centre near 27.5 minutes, not 22.5. The 2023 hours I fetched have 15-minute readings, so the effect is at most 5 minutes and negligible here.

## 7. What the numbers mean (task 7)

- **Decided by construction:** the sign of every paired difference (finding 7); larger effects in the central and ceiling scenarios than in the floor; the size of the change on creek hours; B1 on creek hours (at least 5% by definition); `main` "in between" cannot be "small" while the floor net is above 10.
- **Could have come out the other way:** the refutation of each scenario on the event (the floor survived; central and ceiling did not); the volume-check counts; the size of the explained share against the placebos; whether the floor net clears 25 (it did at one clock of three).
- **Robustness of the floor result:** to the clock, net 21.1 to 25.8; to a fixed lag, net 18.8 (5 h) to 25.7 (1 h) against 25.8 for the two-part timing; to dropping one test year, 23.5 to 28.0; by year, 11.6 to 35.1. The explained hours are spread over 108 days in 88 separate spells; the ten largest spells hold 30% of them. So the result is not one storm, but it is near the bar.
- **The placebos produce 15% to 25% of the "explained" share** (finding 3 and section 3).
- **Shown and precap:** on Little Falls rising test hours the cap holds on 778 of 4,464 hours. Precap is badly low less often against Little Falls (19.8% against 21.3%) and badly high far more often (11.7% against 3.1%). Against the floor flow at the falls, precap is badly high on 13.8% of hours. Both numbers give the same label. On the event the two numbers tell different stories (finding 4).
- **The event, hour by hour (floor, central clock):** see the A1 table and finding 4. Below-falls water is under 2% of Little Falls until the 13:01 run (truth 18:14), rises to 37% of Little Falls at the truth time of the 22:01 run (27 Nov 01:50), and falls to 5% by the 08:01 run. By volume it is 24% of the Little Falls rise through 27 Nov 12:00 and 11% through 28 Nov 00:00.
- **What one event can and cannot show:** it can refute a scenario's timing and amount (it did); it cannot give a share for other storms, because rain fell unevenly (Broad Run shed 443 cfs-hours per square mile, Difficult Run 302, Dead Run 274, Seneca 87). It rests on provisional readings and on one Difficult Run gauge. The timing of the clock alone moves the app's errors by 30 to 60 points, more than the creek does.

## 8. Expectations written before the run (plan section 6)

| # | Expectation | Result | Held? |
|---|---|---|---|
| 1 | All hours: central B 1 to 2% of LF at the median; 10% or more on a few percent of hours | Test: median 1.01%, 2.55% of hours at 10% or more. Design: 0.86%, 1.70%. Central scenario refuted on the event | Test yes, at the lower edge; design no (median below 1%) |
| 2 | LF rising hours below 6,000 cfs: central B often 10% or more | 27.6% of such test hours (design 34.1%); median 2.65% (design 4.48%). Floor: 14.5% (14.9%) | Yes, if "often" means a quarter to a third of hours |
| 3a | Event: central B peaks near 3,000 cfs around midnight UTC | 3,089 to 3,220 cfs at 00:25 to 01:50 UTC 27 Nov (truth grid, by clock) | Yes |
| 3b | ... a third to a half of LF at that time | 73% to 78% | No (much larger), and the scenario is refuted |
| 3c | Against the flow at the falls the app's early misses shrink strongly | Central scenario: yes (26 Nov 14:01 run -30.1 to -13.2%). Floor: no, -30.1 to -26.4%; strong only from the 19:01 run | Only in the refuted scenario |
| 3d | Some hours turn too high | Floor: 7 runs at +15% or more (21:00 to 03:01), all capped | Yes |
| 4a | Record: share of badly low LF rising test readings falls by a fifth to a third in the central case | Central: 21.35% to 10.75%, a fall of 49.6% (precap 51.9%). Floor: a fall of 31.2% (precap 33.1%) | No in the central case (about half); the floor case falls in that range |
| 4b | The reading comes out "in between" | "in between" for shown and precap; "large" at the central clock alone and at L1 and L3 | Yes, on a knife edge |

## 9. Statements for the report to the owner

### Supported (say each with its limits)

1. **The checks threw out the scaled-up scenarios for this event.** Doubling Difficult Run (central, about 116 sq mi) or scaling it by 2.25 (ceiling) puts the flow at the falls below the pre-storm flow for 4 to 13 hours at every clock (lowest 497 to 1,171 cfs against 1,640 before the storm, while every creek above the falls was rising). Dead Run's shape gives negative flows. Limit: this refutes area scaling with this timing and shape on one storm. It does not show how much water the ungauged creeks really gave.
2. **The measured creek alone (floor) passes every check.** Event: no time below the pre-storm flow once the storm arrived (lowest 1,766 to 1,799 cfs after 15:00). The 50 minutes counted are pre-storm gauge noise around a single high reading of 1,640, which is why the case is "near the line". Record: 0 rises break the volume check. Limit: the floor is the least the below-falls water can be, only if its timing is right.
3. **On 26 and 27 November at least about a quarter of the Little Falls rise through 27 Nov 12:00 never passed Great Falls.** Floor: 24.3% (23.7 to 25.9% across clocks) of the rise volume through 27 Nov 12:00, 10.7% (10.5 to 11.1%) through 28 Nov 00:00. In the worst hour, 37% of the Little Falls flow (central clock, truth time 27 Nov 01:50). Limits: provisional readings (unrevised as of this audit); Difficult Run only; the ungauged creeks add an unknown amount, which doubling overstates for this storm.
4. **Over the record the measured creek's water is a small share most of the time and a large one on creek-fed rises.** Test years, floor: median 0.5% of Little Falls over all hours (1.0% of hours at 10% or more). On Little Falls rising hours: median 0.8%, 10.4% of hours at 10% or more, 3.0% at 20% or more. On large creek-fed rises: median 3.5%, 23.9% of hours at 10% or more. B makes up at least 10% of the rise volume on 14 of 48 test rises and at least 25% on 8. Limits: Difficult Run only; hourly medians flatten peaks; "creek-fed" in the rise split includes Seneca and Broad Run, which join above the falls.
5. **Judged against the falls instead of Little Falls, the app's record on rising water looks better, and the gain is mostly at the edge.** Little Falls rising test hours, central clock, floor: the share of shown readings that are badly low falls from 21.3% to 14.7% (a paired change of -6.7 points, interval -8.7 to -5.0); badly high rises from 3.1% to 6.0%. Of the 953 badly low hours, 291 (30.5%) come within 15% of the falls flow, 656 stay badly low and 3 turn high. Net of the placebos, 21 to 26 points across clocks (precap 22 to 28). Limits: 58% of the explained hours were only just badly low (-20% to -15%); placebos alone produce 15% to 25% of the explained share; on falls rising hours the net is 9 to 19.
6. **The pre-set reading is "in between" for both numbers, by a hair.** Floor net shares are 25.8, 24.0 and 21.1 (shown) against the bar of 25 on all three clocks. At the central clock alone, and with a fixed lag of 1 or 3 hours, the label would be "large"; with 5 hours, "in between". Say this in the same sentence as the label. Also say that the "small" branch rests on the central scenario, refuted for the event at all clocks (B12 = 0:0).
7. **The long-run lean is small and is mostly base flow.** Little Falls overstates the falls by about 0.7% of volume (floor, ratio of means) to 1.4% (central). A placebo with no storm of the day gives the same ratio (P2 0.695%). The app's learned corrections already carry this.
8. **On the event the cap, not the creek, decided what the app showed after about 21:00 on 26 November.** The cap held on 20 runs (26 Nov 20:01 to 27 Nov 15:01). Before the cap, the model was 68% to 130% above Little Falls at the measured clock. Before that time, the early misses (-17% to -43% against Little Falls) remain -16% to -38% against the floor flow at the falls.

### Not supported (must not be said)

1. Any share, range or "upper bound" from the central or ceiling scenario as a result for the event, or any range of the event that includes them. Also not: "the ungauged creeks double the creek water".
2. "The ungauged creeks gave about as much as Difficult Run" or any amount for them; the look cannot test the area scaling. Nor that the refutation proves they gave less than Difficult Run: it refutes the scaling with this timing and shape.
3. "The floor scenario was nearly refuted" or "the measured creek alone is borderline physically": its 50 minutes are pre-storm gauge noise.
4. "The app's too-low readings on rising water are mostly creek water" or "the app was right about the falls on 26 November". Floor: 69% of badly low rising hours stay badly low against the falls. On the event, the early misses mostly remain; the later "within" hours are the cap.
5. "The effect is moderate" as a finding, or "large" as a finding. The label is "in between" by tenths of a point.
6. "The app is well calibrated against the falls" or a claim about how good the model is from the hours where the cap held.
7. Any statement from plan section 6 quoted as a result; any `k`, lag or share as a proposal for the app; anything about the creek water that joins ABOVE the falls (Sugarland Run, Muddy Branch, Watts Branch): the residual is not a bound on it.
8. That the app's own clock or the measured clock is right on the event: this look does not test the clock, and the app's errors change by 30 to 60 points between them.
9. That "creek hours" show the creek effect: there the change is large by construction; it shows how much, not whether.

### The open lead: a rule built on the Little Falls reading and its recent rise

What this look implies:
- Any rule judged only against Little Falls on rising water is partly scored on water that never passed the falls. On Little Falls rising test hours, about 30% of the app's badly low readings (28 to 33% across clocks and numbers; net of placebos 21 to 28 points) are within 15% of the falls flow once only the measured Difficult Run is taken off. A rule that lifts the app's number when Little Falls rises would "fix" those hours against Little Falls while making them too high against the falls. On creek-fed rises like 26 November, its trigger (a Little Falls rise) is partly the creek itself.
- So such a rule must be judged against `T_falls` (at least the floor scenario) beside `T_LF`, on the same hours and at one clock. Count its badly high hours against the falls as their own row, show the `falls_rising` view, and run the same two placebos. Report its gain separately on rises where the measured creek is a large share of the volume.

What it does not imply:
- It does not say the rule is wrong. In the floor scenario 69% of the badly low rising hours stay badly low against the falls. That is an upper bound for this construction (more creek water could only lower it) if the timing is right, so a large part of the too-low problem on rising water is real against the falls. Ungauged water above the falls, which the app cannot see, may be part of it.
- It does not measure how much of a rule's gain is creek water; that needs the rule's own backtest against both truths. It gives no `k`, lag or gate for the app, and it is not the A5 backtest.
