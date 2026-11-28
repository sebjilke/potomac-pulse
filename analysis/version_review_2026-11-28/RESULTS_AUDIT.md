# Results audit: the step replay, S against R (2026-11-28)

Third, independent auditor. I recomputed every table asked for from the specification (`ANALYSIS_SPEC.md` 1.1 with `ANALYSIS_SPEC_CLARIFICATIONS.md`) and the raw inputs, with my own scripts, before reading any analyst code. My numbers equal the files in every cell I computed, so I never needed to open `py/run_all.py` or `r/run_all.R`. Scripts: `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/version_results_audit/` (`load.py`, `common.py`, `t1.py`, `t3.py`, `t45.py`, `rob.py`, `live.py`).

## Verdict: PASS WITH NOTES

The numbers are right and the label is computed right: "step caused it", ratio 0.402. The label holds under almost every choice the plan left open. The notes are about meaning. Five things must be said with the label. (a) The excess error under S is concentrated in 14 to 19 November and is gone by 25 to 26 November. (b) Most of the result follows by construction from the size of the learned offset and the learning rate. (c) The live job was worse than run S, and S must not be quoted as "what the app showed". (d) Yardstick 2 sits just under the line. (e) The good numbers of early November came from a wrong input that the learned correction had compensated.

## Findings

1. **MAJOR (meaning). The label measures a short spike, not a fortnight-long fault.** Under S the error of the number shown against Little Falls at the same hour is 13.86% over 14 to 19 November (R 4.84%) and 6.11% over 20 to 26 November (R 3.07%). The daily ratio R/S rises from 0.24 to 0.31 (14 to 16 Nov) to 0.80 (25 Nov) and 1.08 (26 Nov). The second half of the window alone gives 0.508, which is "in between". The window was fixed before the numbers, so the label stands. But "the step caused the bad fortnight" must be followed at once by: in the replay, the extra error lasted about six days at full size and had faded by 25 November. The live job was slower (finding 3).

2. **MAJOR (by construction).** From 13 November 18:00 the inputs of S and R are identical. From 15 November 06:00 their model before correction is identical too (raw ratio R/S 1.040 over the window comes only from the 30 mixed-history hours). So the whole S against R difference in the window is the gap in the learned corrections on 13 November. That gap was 371, 438 and 356 cfs in the rising, steady and falling low-water cells, about 20 to 25% of the flow. Each scored estimate closes the gap by a factor of 0.7 (EMA alpha 0.3), and the three cells got 24 scored estimates in 13 days. The predicted decay matches what the files show: steady cell after 6 S updates (14 to 17 Nov), 0.7^6 x 438 = 52 cfs, observed 71; rising after 8 updates, 0.7^8 x 371 = 21, observed 23. So once the step size and the learning rate are known, the result that R beats S early in the window is close to arithmetic. Two things are not by construction: how low R's own error is (3.89%), and the agreement of the replay with the live job's model before correction (fidelity, median 0.61%). The replay therefore shows the mechanism and its size. It is not an independent test of what the owner saw.

3. **MAJOR (live job). Run S understates the live job's bad stretch.** Over the 309 hours of 14 to 26 November with a finished live run (first run of each hour), compared against Little Falls at the same hour:
   - the error of the number shown is 11.84% for the live job (12.06% against the Little Falls reading the run held), 9.66% for S and 3.85% for R;
   - the share of hours at the cap is 31.1% live, 15.5% S and 1.6% R;
   - the mean correction is 150 cfs live, 207 cfs S and 349 cfs R;
   - the live number shown is above S by 34 cfs at the median (+2.0%).

   The model before correction agrees (live 123.3% of Little Falls, S 122.9%), and the live cells on 13 November (steady -138, rising -176, falling -100) were close to S's (-153, -186, -77). The difference is the live job's correction catching up about a day later in mid-window (16 Nov: live mean correction 61 cfs, S 204). The live job scored the same number of estimates in the window as the replay (24), so the outage does not explain this. The different residuals and the clamp of individual scorings are the likely causes, but I did not test that.

   Before the switch (10 Nov 21:00 to 13 Nov) S is a fair picture: live 5.24% against S 5.33%. Effect on the comparison: it does not weaken it. R/live on the same hours is 0.325, against R/S 0.398. The S figures are a lower bound on what the server showed, not a picture of it.

4. **MAJOR (robustness of row 2). Yardstick 2 sits on the line.** Its ratio is 0.491, 0.009 under 0.5 (spec 14.2 asks for this to be named). The labelled row 1 is robust (section "Robustness" below): the day-block 95% interval is 0.340 to 0.486, and 1.3% of resamples reach 0.5.

5. **MAJOR (October and what the rewrite undid).** In October the corrections had absorbed most of a Point of Rocks reading that drifted low by up to 29%. Under S the three low-water cells went from +191 to +262 cfs (8 Oct, equal in both runs) to -77 to -186 cfs (13 Nov), while under R they stayed at +185 to +285. The absorption lagged. Under S the number shown ran low through late October: 89 to 95% of Little Falls on most days, error 7.27% from 15 October to 13 November, against R 4.97%. By 8 to 13 November S was good (3.0 to 6.0% a day) because a wrong input and a compensating correction cancelled. The rewrite of 13 November removed the input error at once, but the compensation stayed and took one to two weeks to unlearn. So the lower error under R in stretch 1 (ratio 0.76) has the same mechanism, run slowly and in the opposite direction. "The app was clearly better before November" holds in the replay for early November, and only partly for October.

6. **MINOR. The model before correction is 23% above Little Falls in the window in both runs** (raw ratio mean 123%). At low water the learned correction carries about 350 cfs of the estimate. Any sudden change of input reaches the card in full until it is relearned at about two scored estimates a day. This is context, not a defect of the analysis.

7. **MINOR. The cap.** The cap holds in 49 of 312 S hours and 5 of 312 R hours, and all 5 R hours are among the 49. It limits S's overestimate: dropping those hours gives 0.407, removing the cap altogether 0.383. It is not what drives the label.

8. **MINOR. Fidelity table counts retries.** Taking one run per hour (420 hours) gives a median of 0.615% against 0.614%. No effect. `rawUnc` equals `rawFinalCFS` within 0.5 cfs in all 1,404 estimate hours from 1 October, so it is the right like-for-like column.

9. **MINOR. Mixed-history hours (input audit finding 1).** Leaving out 14 Nov 00:00 to 15 Nov 05:00 gives 0.422.

10. **MINOR. The outage.** The live job finished no run in 3 of the 23 hours (17 Nov 03:00, 10:00, 12:00), and 25 of 50 runs failed. It scored 1 estimate in the window against the replay's 2, and 24 in 14 to 26 November, as the replay did. The outage cost about one scored estimate, about one day of catching up in one cell at most. It is not the cause of the slow recovery.

11. **NOTE. Stretch 3 (27 and 28 Nov) says nothing about the step.** S and R are equal: 9.99% against 9.96%, raw 171% of Little Falls in both, cap 47% in both. This is a new event (a flood rise) with its own large errors (live 13.6%).

## 1. Agreement and checksums

- All 8 files are byte-identical between `py/` and `r/` (`cmp`, and `tools/compare_analysts.py`: AGREE, 8 IDENTICAL).
- `checks.csv`: 43 rows, 0 F (37 P, 6 I).
- The SHA-256 and byte counts of all 10 inputs equal section 1.1 of the specification. The specification's own SHA-256 is `7dac3a65...b07169d`, as the clarifications state.

## 2. Recomputation (mine against the files)

- **Table 1:** all 124 rows and all 2,232 cells recomputed. 0 differ as written text.

| Stretch | Run | n | shown y1 MAPE | raw y1 MAPE | shown y2 MAPE | shown y1 ratio mean | cap share | corr mean | file |
|---|---|---|---|---|---|---|---|---|---|
| 1 | S | 888 | 7.744271 | 10.960643 | 7.295692 | 95.522971 | 0.055180 | 77.104391 | same |
| 1 | R | 888 | 5.882470 | 10.903704 | 5.841335 | 99.328970 | 0.058559 | 207.375308 | same |
| 2 | S | 312 | 9.684902 | 22.988058 | 11.077328 | 109.082532 | 0.157051 | 206.625038 | same |
| 2 | R | 312 | 3.889524 | 23.896931 | 5.435273 | 101.940831 | 0.016026 | 348.838940 | same |
| 3 | S | 36 | 9.994694 | 71.414360 | 5.395855 | 108.440177 | 0.472222 | 1404.655933 | same |
| 3 | R | 36 | 9.963395 | 71.414360 | 5.277832 | 108.302628 | 0.472222 | 1480.865430 | same |

Day rows, shown y1 MAPE, S / R (all 59 dates equal the file; a selection):

| Day | S | R | Day | S | R |
|---|---|---|---|---|---|
| 11-12 | 5.95 | 3.31 | 11-24 | 5.41 | 3.40 |
| 11-13 | 5.38 | 3.26 | 11-25 | 4.03 | 3.23 |
| 11-14 | 17.37 | 5.16 | 11-26 | 2.42 | 2.63 |
| 11-15 | 15.44 | 3.68 | 11-27 | 12.51 | 12.17 |
| 11-16 | 13.78 | 4.31 | 11-28 | 4.96 | 5.56 |

- **Table 2:** mine is 9.684902 / 3.889524 = 0.401607, label "step caused it". Row 2: 0.490666. Rows 3 and 4: 1.039537 and 1.039750. All identical to the file.
- **Table 4:** all 20 rows (n, median, p90, max) are identical. The base set is 425 runs. `all, model_before_correction`: median 0.614207, pass 1. `number_shown` median 2.82 (switch split 3.25); `correction_cfs` median 61 cfs (switch split 72, 27 to 28 Nov 637).
- **Table 5:** identical: 50, 25, 25, 23, 3, 2, 0.
- **Table 3, low-water cells:** 3 cells x 21 days (8 to 28 Nov) x 2 runs = 126 rows, plus 18 stretch totals. 0 differ. The ema_end at the end of the day (cfs) and scored estimates that day:

| Day | rising S | rising R | steady S | steady R | falling S | falling R |
|---|---|---|---|---|---|---|
| 11-13 | -186 (1) | 185 (0) | -153 (0) | 285 (2) | -77 (1) | 278 (0) |
| 11-14 | -115 (1) | 185 (0) | -63 (1) | 312 (2) | -77 (0) | 278 (0) |
| 11-15 | -115 (0) | 185 (0) | 139 (2) | 326 (2) | -77 (0) | 278 (0) |
| 11-16 | -115 (0) | 185 (0) | 259 (1) | 386 (2) | -77 (0) | 278 (0) |
| 11-17 | -115 (0) | 185 (0) | 353 (2) | 424 (1) | -77 (0) | 278 (0) |
| 11-18 | 44 (1) | 251 (1) | 353 (0) | 424 (0) | 32 (1) | 282 (1) |
| 11-20 | 250 (1) | 339 (1) | 353 (0) | 424 (0) | 204 (1) | 341 (1) |
| 11-22 | 254 (1) | 399 (1) | 376 (1) | 370 (1) | 204 (0) | 324 (0) |
| 11-24 | 266 (1) | 362 (0) | 376 (0) | 386 (0) | 344 (1) | 364 (1) |
| 11-25 | 305 (1) | 356 (1) | 376 (0) | 386 (0) | 353 (1) | 380 (1) |
| 11-26 | 355 (1) | 378 (1) | 376 (0) | 386 (0) | 194 (1) | 288 (1) |

Stretch totals, scored estimates (hard-skipped 0 everywhere):

| Stretch | Run | rising | steady | falling |
|---|---|---|---|---|
| 1 | S | 7 | 27 | 9 |
| 1 | R | 7 | 26 | 9 |
| 2 | S | 8 | 9 | 7 |
| 2 | R | 8 | 9 | 7 |
| 3 | S | 1 | 0 | 0 |
| 3 | R | 1 | 0 | 0 |

## 3. Robustness of the label (row 1 base 0.402)

| Variant | S | R | R/S |
|---|---|---|---|
| Base: mean APE, y1, 14 to 26 Nov (312 h) | 9.685 | 3.890 | 0.402 |
| Median APE | 9.529 | 3.056 | 0.321 |
| Mean absolute error, cfs | 157.2 | 63.9 | 0.407 |
| Median absolute error, cfs | 151.5 | 49.0 | 0.323 |
| Yardstick 2 (exact time + travel), mean | 11.077 | 5.435 | **0.491** |
| Yardstick 2, median | 9.494 | 3.683 | 0.388 |
| Window 13 to 26 Nov | 9.377 | 3.844 | 0.410 |
| Window 15 to 26 Nov | 9.045 | 3.784 | 0.418 |
| Window 14 to 25 Nov | 10.290 | 3.995 | 0.388 |
| Window 14 to 27 Nov | 9.887 | 4.481 | 0.453 |
| Window 13 to 27 Nov | 9.586 | 4.399 | 0.459 |
| First half, 14 to 20 Nov | 13.173 | 4.777 | 0.363 |
| Second half, 21 to 26 Nov | 5.615 | 2.855 | **0.508** |
| Without capped hours (49) | 7.981 | 3.245 | 0.407 |
| No cap at all (raw minus correction) | 10.490 | 4.015 | 0.383 |
| Without the 30 mixed-history hours | 9.012 | 3.803 | 0.422 |
| Leave one day out (13 variants) | | | 0.388 to 0.424 |
| Day-block bootstrap, 13 days, 20,000 draws | | | 95%: 0.340 to 0.486; 90%: 0.348 to 0.470; P(>= 0.5) = 1.3% |

Reading: robust. Every variant on the plan's own window and yardstick is under 0.5, with a margin of 0.08 to 0.18. Two variants come to the line: yardstick 2 (0.491), and the second half of the window alone (0.508, "in between"). The label sits on an edge only if the window starts after about 20 November. None of the variants comes near 0.8. Signed error: S overestimates in 86% of hours (mean +9.1%), R in 64% (mean +1.9%).

## 4. Against the live job (tick_log, first finished run of each hour, yardstick Little Falls at the same hour from the hourly file; the reading the run held gives the same picture)

| Span | Hours | Shown MAPE live / S / R | Raw ratio live / S | Cap share live / S / R | Mean correction live / S / R |
|---|---|---|---|---|---|
| 10 Nov 21:00 to 13 Nov | 75 | 5.24 / 5.33 / 3.04 | 92.6 / 92.3 | 0.01 / 0.03 / 0 | -142 / -138 / 255 |
| 14 to 26 Nov | 309 | 11.84 / 9.66 / 3.85 | 123.3 / 122.9 | 0.31 / 0.16 / 0.02 | 150 / 207 / 349 |
| 27 to 28 Nov | 36 | 13.57 / 9.99 / 9.96 | 172.5 / 170.6 | 0.44 / 0.47 / 0.47 | 1356 / 1405 / 1481 |

By day, live / S shown MAPE: 14 Nov 17.0 / 17.4; 16 Nov 18.7 / 13.8; 18 Nov 16.0 / 13.6; 20 Nov 11.7 / 9.1; 22 Nov 9.9 / 7.8; 24 Nov 8.8 / 5.4; 26 Nov 4.6 / 2.4. The live job was at 15 to 19% for 14 to 18 November and above 9% until 22 November. S is fair before the switch and for the model before correction throughout. It is too kind after the switch, by about 2 points of error, half as many hours at the cap, and roughly one day of catching up. This leaves the S against R comparison standing, and if anything makes it conservative (R/live 0.325).

## 5. The chain, as the files show it

1. USGS's old Point of Rocks record drifted low over five weeks, from 0% (8 Oct) to about 29% (13 Nov). Shown by the input audit, check 4.
2. Under S, the low-water corrections followed the drift down, from about +190 to +260 to about -80 to -190 cfs, so the number shown stayed near Little Falls, a little low (Table 3; Table 1 days). Under R they stayed at +185 to +285. Shown.
3. On 13 November at 18:00 the input jumped up to the corrected level. Under S, the model before correction went from about 92% to about 123% of Little Falls, and the correction was still about 370 to 440 cfs too negative. The number shown rose to 113 to 117% of Little Falls and hit the cap in up to 62% of the hours of a day. Shown.
4. The cells caught up at 0.7 per scored estimate, with about 1.85 scored estimates a day across the three cells. Steady closed by 17 Nov, falling by 24 to 25 Nov, rising by 26 Nov. Shown.
5. Inferences, not shown by the files:
   - that the live app followed the same path. Partly supported: live cells on 13 Nov were close to S's, and its raw tracked S, but its recovery was slower and is not explained here;
   - that what the owner saw on his card was this number. Not tested: browser, fresh loads, device history;
   - that R's level (3.9%) is what "corrected all along" would have given live. R is a replay with corrections learned since 2011;
   - that the drift was the only reason for S's October error. Other differences were not tested.

## 6. What the result does not show

- **R as "what would have happened".** R is a world that never existed. The live app learned its corrections since May with partly fewer than 5 observations per cell, and the corrected record is provisional. R shows that the replayed code with a consistent input has no spike. It does not show the level the app would have had.
- **October.** Same mechanism, slow and in the opposite direction (finding 5). The replay before 10 November is not measured against anything live.
- **The browser.** For 36 hours after the rewrite a fresh page had only corrected history, so its model before correction was R-like (4 to 26% higher than S), with the server's S-like corrections. Its number would have been higher than S, and more often capped, not better. This is an inference; nothing logged it.
- **The outage.** The replay has none. The live job lost 3 hours and about one scored estimate (finding 10). Items 6 and 7 of Table 5 are the replay's counts, not losses.
- **27 and 28 November.** A new event. S equals R, and nothing can be read about the step.
- **Decided by construction:** that S and R agree before 8 October, that raw is about 1 for R/S in the window, and that the window difference is only the learned gap (finding 2). The window was chosen as the period the owner called bad, so S being bad within it is partly selection.

## 7. Expectations written before the run (PLAN section 6)

| Expectation | Result | Held? |
|---|---|---|
| Part 1: no differing hour | 0 of 126,042 (companion result) | Yes |
| S about 5% before 13 Nov | 7.74% stretch 1; 7.27% 15 Oct to 13 Nov; 4.87% 10 to 13 Nov | Partly (only for the last days) |
| S 12 to 18% in 14 to 26 Nov | 9.68% (13.86% 14 to 19 Nov; 6.11% 20 to 26 Nov) | No |
| R 4 to 8% throughout | 5.88% stretch 1, 3.89% stretch 2; days from 1.5 to 15.1% | No (below 4 in stretch 2; above 8 on several days) |
| Reading "step caused it" | 0.402, fidelity pass | Yes |
| Low-water cells under S rise 350 to 450 cfs in about ten days | Rises of 506 (steady, 4 days), 430 (falling, 12 days), 541 (rising, 13 days) | Partly (size larger, pace uneven) |
| About two scored estimates a day between them | 24 in 13 days (1.85 a day) | Yes |
| Part 3: four to eight left out; correction back more slowly | 6 of 33 left out (`PART3_AUDIT.md`); slower in falling and rising cells | Yes |
| Fidelity check passes | median 0.61% (limit 3%) | Yes |

## 8. Statements for the owner

### Supported (each with its limit in the same breath)

1. "In the replay, the bad stretch after 13 November comes from the USGS rewrite through the learned correction: with the corrected numbers all along, the error of the number shown in 14 to 26 November is 3.9% against 9.7% (ratio 0.40, label 'step caused it')." Limit: replay, not the live app; the label is the plan's mechanical rule. Yardstick 2 gives 0.49, just under the line.
2. "The mechanism: during October the app's corrections had learned to make up for a Point of Rocks reading that was getting lower and lower, by up to 29%. When USGS corrected the readings on 13 November, the make-up stayed and pushed the number about 15 to 17% too high, often onto the 120% cap." Limit: the size is from the replay; the live cells on 13 November were similar (within about 25 cfs).
3. "It took the corrections about 4 days (steady river) to 13 days (rising river) to unlearn this, because each low-water cell is scored about once or twice a day." Limit: replay; the live job was about a day slower.
4. "The live job was worse than the replay: 11.8% average error in 14 to 26 November, 15 to 19% for 14 to 18 November, at the cap in 31% of the hours." Limit: same-hour Little Falls is a crude yardstick (it ignores travel time).
5. "By 25 and 26 November the effect was gone in the replay (4.0% and 2.4%); the live job was at about 4.5%." Limit: 27 and 28 November are a flood rise with their own errors, unrelated to the step.
6. "The code did not change, and the rule changes of 9 and 10 November did not cause it." Limit: these are companion results. The old rules would have made the number slightly higher, not better.
7. "The early-November number looked good partly because two errors cancelled." Limit: replay; late October was not better than R in S (7.3% against 5.0%).

### Not supported (must not be said)

1. "Run S is what the app showed." The live job was about 2 points worse.
2. "With the corrected data the app would have been at 3.9%." R is a replay world, with corrections since 2011 and a provisional record.
3. "The bad period lasted a fortnight because of the step" as a uniform fact. Most of the excess was in 14 to 19 November.
4. "The outage caused or prolonged it." It cost about one scored estimate.
5. "Your screen showed this." The browser is not tested, and fresh loads in the first 36 hours were probably worse, not better.
6. "October was fine and November broke it." October under S was already 2 points worse than R, by the same mechanism.
7. "The 27 and 28 November errors are the step." S equals R there.
8. "This proves the cause independently." Given the step and the learning rate, the S against R gap is largely arithmetic. The replay shows the size and the timing, not an independent cause.
9. Any statement from rows 3 and 4 of Table 2 (raw) about the cause. They are near 1 by construction.
