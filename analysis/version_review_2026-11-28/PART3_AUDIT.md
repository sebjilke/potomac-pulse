# Audit of Part 1 and Part 3 (version review, 2026-11-28)

Auditor: independent (did not build Part 1 or Part 3, did not see the builder's report). Read-only on the repository except this file. Scratch work: `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/version_part3_audit/` (my own exports `exp_A`, `exp_D`; negative-control copy `ctlD`; my scripts in `scripts/`: `mycalc.py` (independent recomputation of Part 3 in Python, no builder code), `c2.mjs` (Check 2 inputs), `indep.mjs` (do the raw estimate, the cell and the scoring time depend on the corrections?), `cmp_ctl.mjs` (negative control); my output `mycalc_out.json`).

## Verdict: PASS WITH NOTES

Every number in `part3_README.md` that I checked reproduces exactly from the raw rows with my own code: which estimates are left out, the cells after each estimate under both rules, the end cells, the accuracy line, and the shown number at all 414 hourly runs (0 differences in the shown number under either track). Part 1 reproduces on my own exports (0 of 126,042 hours differ), and my own negative control is detected. No blocker, no major finding. Five minor findings, mostly about wording and one point the owner must hear the right way round (finding 5).

## Findings

1. **MINOR. The start state is right, but the README asserts the key point without showing it.** "The same start cells are used for track A and D: both were in this state at the first estimate" is true, and I checked why. The v37.21 release was committed 9 November 23:32 UTC, after the last validation of 9 November (15:00 UTC, per `snapshot-2026-11-10-gf.json`), so every validation up to the 10 November file ran under the old rules. Between that file (00:23 UTC 10 November) and the 11 November 03:00 snapshot there were exactly two validations, both in `0-3000_steady` (the only cell whose sums changed apart from the manual reset of `12000-25000_steady`). From the change in sums (sum -221, sum of squares +24,425) their raw errors were -112 and then -109 cfs (the order is fixed by the EMA: only -112 then -109 gives -122.294). Under the old rules their lifetime z is 1.52 and 1.51, and Little Falls was about 1,850 to 1,940 cfs, so neither would have been left out or clamped. Old and new rules therefore reach the 11 November snapshot in the same state. Rebuilding the start from the 10 November file plus these two errors reproduces every cell of the 11 November snapshot (n, sum, sum of squares exactly, EMA to 3 decimals). Action: add this paragraph to `part3_README.md`.
2. **MINOR. Wrong slope in the README.** The README says the interpolation near the 6,000 and 12,000 cfs edges "changes about 9 cfs per cfs of raw". On 27 and 28 November near 12,000 cfs it changes about 2.3 to 2.4 cfs per cfs (for example 462.4 to 1,215.5 cfs of correction over 318.9 cfs of raw). The conclusion stands: 2.4 times the raw rounding (0.05) plus the 1-decimal rounding of the logged correction (0.05) allows up to about 0.17; the ten differences are 0.053 to 0.121. Action: correct the number.
3. **MINOR. The 34 runs where track A shows 1 cfs less are not pure rounding.** All 34 are in the steady state. They come from a real, tiny difference: at estimate #10 (soft, Edwards Ferry) the old clamp is computed after the new error enters the sums, the new one before, so the old rule learned 505.5 instead of 504.9 and left the steady cell 0.17 cfs higher; that gap decays to 0.02 cfs by the end. It shows up as 1 cfs only where the number sits on a rounding edge. Action: say "a 0.03 to 0.17 cfs difference in the steady cell from the different clamp rule, visible as 1 cfs on 34 runs", not "rounding".
4. **MINOR. The "track D accuracy line equals the live line" is true by construction, not a check.** The start (441 counted, sum 3,197.52) is the live total minus track D's own 33 recomputed errors, so track D lands on the live 7.667 automatically. The only independent checks are that the live mean equals the live sum over the live count (it does) and that the 33 recomputed errors match the logged ones (31 exactly at 2 decimals, #24 and #25 off by 1 cfs at the prediction run, see check 5). If the logged 2-decimal errors are subtracted instead, the start sum is 3,197.67 (mean 7.2509 instead of 7.2506): no effect at the second decimal of any reported number. Action: word it as a construction and give the 7.2506 start with this note.
5. **MINOR (for what is said to the owner). The old rules make the accuracy line look better and the shown number slightly worse.** This is outside the plan's numbers, so I report it as the auditor's supplement and not as a finding of Part 3. Against Little Falls at the same hour (a crude yardstick: it ignores the travel time from Great Falls to Little Falls), the mean absolute error of the shown number over 14 to 26 November is 12.11% under today's rules and 12.94% under the old rules (mean signed error +11.26% and +12.91%); over all 414 runs 11.25% and 11.89%. The old rules show a higher number (up to +190 cfs, all positive differences in the falling and rising states, 20 to 28 November) because they throw out warm low-water estimates whose errors were about +430 to +500 cfs, so the falling and rising cells learn less of the over-estimate. Action: when the owner is told the old rules' accuracy line (7.51 against 7.67), he must also be told that the line improves because estimates are left out of it, and that the number on the card would have been higher, not closer to Little Falls.

No finding on: the load paths, the decision logic of either track, the use of each export's own `updateCorrectionBin`, Check 1 from the logged flag, the explanation of the 1 cfs mismatches (confirmed and its cause identified, check 5), the exactness of holding the estimates and their timing fixed (confirmed by a direct test, check 9).

## The checks, one by one

### 1. Part 1
- My exports: `git archive bfb2da9 netlify` and `git archive 56f0a4c netlify`. Checksums equal the builder's: A `scheduled-update.js` md5 `6ee79db9565a81a186c98b24f8eed73d`, `shared/model.js` md5 `f793640e5f54968e5ae56231db4a46af`; D `2f087a3491341c5e2bb444162a926646`, `59ee150bf8294bd7b835aa84fccb64d8`.
- `tools/cmp_estimate.mjs`: loads `${S}/exp_A/...` and `${S}/exp_D/...` with `require`; I confirmed in one process that the two modules and the two functions are distinct objects, that six separate files are in the require cache (each export's own `shared/model.js` and `observations.js`, plus D's `usgs-adapter.js`), and that only D's function contains `trace`. Inputs are deep-copied per call; the clock is set to the hour; the whole returned object is compared (JSON, timestamp removed), so a field present in only one would count. It skips only hours without Point of Rocks or Little Falls flow.
- Run on my exports: 126,042 hours with no corrections and 126,042 with the 10 November corrections; 0 differ in either set.
- My own negative control (different from the builder's): a copy of D with `CEILING_RATIO` 1.20 changed to 1.19. Detected: 18,020 hours differ (no corrections) and 22,893 (with corrections), `predictedCFS` 17,992 and 22,893. The builder's control (DECAY_CAP) I did not rerun; mine shows the harness detects a change in a shared constant loaded through D's own `shared/model.js`.

### 2. The rules as coded
Export A (`validatePendingPredictions`, `scheduled-update.js` lines 931 to 1470; `updateCorrectionBin`, `shared/model.js` line 725):
- Check 1 (Edwards Ferry estimate more than 25% above Little Falls): soft +2.
- Check 2 (flow from Little Falls stage more than 35% above the reported flow): hard +2.
- Check 3 (Little Falls below 1,500 cfs and stage above 2.45 ft): hard +2, no temperature condition.
- Check 4 (raw error above 50%): soft +1 (never soft alone).
- Check 5 (cell count at least 10, before the update): z = |error - stored lifetime mean| / lifetime spread; z above 3 is hard +2.
- Hard = hard score at least 2: left out of the line and of the learning. Soft = not hard and soft score at least 2: counted and learned through the clamp. Bin read failure: left out of both (none in the 33).
- Learning: sums take the raw error first; then, if soft and the count AFTER the increment is at least 10, clamp to the EMA plus or minus 2 spreads computed AFTER the new error entered; EMA = 0.3 x learned + 0.7 x (EMA or, if zero, the new mean).

Export D (lines 1140 onward; `updateCorrectionBin` line 759, `classifyOutlier` 819, `isIcePlausible` 159):
- Checks 1, 2, 4 unchanged (diff shows no change in those lines).
- Check 3 fires only if ice is plausible: water at or below 5 C, or with no temperature a UTC month from November to March.
- Check 5 soft +2, z centred on the EMA (spread still around the lifetime mean), same count gate.
- Hard and soft rules unchanged otherwise (hard now only from Checks 2 and 3).
- Learning: clamp from the statistics BEFORE the new error, gate count before at least 10, spread finite and positive; sums take the raw error; EMA = 0.3 x learned + 0.7 x pre-update centre (`EMA ?? mean`).

`tools/part3_old_rules.mjs`: lines 75 to 116 match these rules line for line (Check 1 from the logged flag; Check 2 with D's `estimateLFFlowFromStage`, which is textually identical in A, I checked; Check 3 with and without D's `isIcePlausible`; Check 4; Check 5 inline for A with `bin.meanError`, D's `classifyOutlier` for D). Line 156 calls `tr.mod.updateCorrectionBin`, where `tr.mod` is A's or D's own loaded `shared/model.js` (line 122); the loaded files' md5 are the ones above. Track A's cells evolve separately from D's. The one thing borrowed from D for both tracks is the correction chain (`applyGFCorrection` and the functions below it), which Part 1's audit and the README show textually identical in A and D.

### 3. Recomputation by hand
All 33, in my own Python (`scripts/mycalc.py`), from `state_rows.json` and `tick_log.json` only, start built independently from the 10 November file (finding 1). Every field I compared with `part3_scored.csv` agrees (outcomes under A and D, cell count and EMA after under both to 1e-9, A's lifetime z to 3 decimals, shown at the prediction run under both): 0 differences. Track D reproduces the logged cell after every one of the 33 exactly (count, sums, EMA). Selected rows (A left out: all six; clamped: #10, #30, #32; ordinary: #1, #6, #23, #29):

| # | Scored (UTC) | Cell | LF cfs, ft, C | Raw error | D: outcome, z (EMA) | D cell EMA before to after | A: outcome, z (lifetime) | A cell EMA before to after |
|---|---|---|---|---|---|---|---|---|
| 1 | 11-11 10:00 | 0-3000 steady | 1940, 2.81, 12.6 | -175 | counted, 0.21 | -122.294 to -138.106 | counted, 1.72 | -122.294 to -138.106 |
| 6 | 11-14 08:00 | 0-3000 steady | 1640, 2.74, 10.5 | +78 | counted, 0.85 | -138.106 to -73.274 | counted, 0.70 | same |
| 10 | 11-16 14:00 | 0-3000 steady | 1520, 2.71, 8.1 | +538 | soft (EF), clamped to 504.9 | -2.092 to 150.013 | soft (EF), clamped to 505.5 | -2.092 to 150.179 |
| 17 | 11-20 10:00 | 0-3000 falling | 1480, 2.70, 9.0 | +464 | soft (EF) | 155.293 to 247.905 | LEFT OUT (Check 3) | 155.293 unchanged |
| 19 | 11-21 11:00 | 0-3000 falling | 1480, 2.70, 9.2 | +433 | soft (EF) | 247.905 to 303.433 | LEFT OUT (Check 3) | 155.293 unchanged |
| 21 | 11-22 12:01 | 0-3000 falling | 1480, 2.70, 10.0 | +443 | soft (EF) | 303.433 to 345.303 | LEFT OUT (Check 3) | 155.293 unchanged |
| 23 | 11-23 14:01 | 0-3000 falling | 1520, 2.71, 10.5 | +419 | counted, 0.23 | 345.303 to 367.412 | counted, 1.13 | 155.293 to 234.405 |
| 28 | 11-26 05:01 | 0-3000 rising | 1480, 2.70, 7.2 | +501 | soft (EF) | 311.000 to 368.000 | LEFT OUT (Check 3) | 311.000 unchanged |
| 29 | 11-26 17:01 | 0-3000 falling | 2070, 2.84, 7.3 | -233 | counted, 1.84 | 345.989 to 172.292 | counted, 1.02 | 252.883 to 107.118 |
| 30 | 11-27 06:01 | 0-3000 rising | 5360, 3.41, 7.3 | -2765 | soft (outlier z 8.1, large error), clamped to -405.8 | 368.000 to 135.866 | LEFT OUT (Check 5, z 7.61) | 311.000 unchanged |
| 32 | 11-28 06:01 | 6000-12000 falling | 8770, 3.84, 7.8 | +1595 | soft (outlier z 6.88), clamped to 748.3 | 401.151 to 505.290 | LEFT OUT (Check 5, z 7.86) | 401.151 unchanged |

Checks behind the six left out under A: Check 3 inputs are logged (`actualCFS`, `actualStage`); at 1,480 cfs the rating gives about 2.73 ft, so 2.70 ft is an ordinary low-water reading, and the old Check 3 fires on any Little Falls reading below 1,500 cfs. Under D the logged temperatures 7.2 to 10.0 C make ice implausible. Check 2 is far from firing on all 33 (largest stage discrepancy +2.8%).

### 4. The start state
The snapshot of 11 November 03:00 is the last before the first scored estimate, and no validation happened in between (`validation_log` holds no earlier row; the tick log from 10 November 21:00 shows none). The builder refined the touched cells' 3-decimal EMAs by inverting the first logged update (or the `soft_outlier_event` row); I instead took the full-precision values of the 10 November file plus the two unlogged errors (finding 1). The two routes differ by at most 0.00034 cfs in any correction and change no shown number. Track D then reproduces: the logged cell after on all 33; the live `gf_correction_bin` rows of the five touched cells exactly (count, sums, mean, EMA); all 17 later daily snapshots on every cell (n, sum, sum of squares exactly, EMA to 3 decimals), counting a snapshot as written after the same run's validation.

### 5. The mismatches of 1 cfs
Verified on every one, and the hidden quantity identified. There are 29 hourly runs where the recomputed shown number differs from the log by 1 cfs; the two scored mismatches (#24 and #25) are two of them (their prediction runs, 11-23 14:01 and 11-24 03:00, logged 1735 and 1715, the same values stored with the pending rows). In all 29 the recomputed value before the cap sits within 0.01 cfs of a half (x.493 to x.510). The logged raw model value at low flow is almost always a whole number at 1 decimal (327 of 414 runs end in .0); what the log rounds away is the Edwards Ferry blend, whose weight below 2,000 cfs is about 0.0001, so it adds plus or minus 0.01 to 0.03 cfs. Adding that term (weight from the logged raw, logged Edwards Ferry and Point of Rocks estimates) predicts the logged shown number on all 52 runs that sit on a half: the 29 that differ and the 23 that agree. So the mismatches are the rounding of the logged raw value, as stated, and nothing else. The ten correction differences above 0.05 cfs (11-27 12:01 to 11-28 12:01) are the same rounding times the interpolation slope near 12,000 cfs (finding 2).

### 6. The shown number under track A, hour by hour
Recomputed on all 414 predicted runs with my own port of the correction chain (interpolation in log flow within 12% of 3,000, 6,000 and 12,000 cfs; the fallback for cells under 5 observations; the cap at 120% of the logged Little Falls reading; rounding). Against `part3_hourly.csv`: 0 differences in shown A and in shown D; corrections within 0.00034 cfs (the start-state route, see check 4). Sample of 28 runs (every 18th run plus the cap and edge runs of 26 and 27 November):

| Run (UTC) | State | Raw | LF | Corr D | Corr A | Shown D | Shown A | Cap A | Builder A | Logged |
|---|---|---|---|---|---|---|---|---|---|---|
| 11-11 10:00 | rising | 1753 | 1940 | -226.3 | -226.3 | 1979 | 1979 | no | 1979 | 1979 |
| 11-12 04:00 | steady | 1690 | 1810 | -138.1 | -138.1 | 1828 | 1828 | no | 1828 | 1828 |
| 11-12 22:00 | falling | 1642 | 1890 | -96.8 | -96.8 | 1739 | 1739 | no | 1739 | 1739 |
| 11-13 16:00 | steady | 1737 | 1810 | -138.1 | -138.1 | 1875 | 1875 | no | 1875 | 1875 |
| 11-14 10:00 | rising | 1941 | 1680 | -175.6 | -175.6 | 2016 | 2016 | yes | 2016 | 2016 |
| 11-15 04:00 | falling | 1841 | 1730 | -100.4 | -100.4 | 1941 | 1941 | no | 1941 | 1941 |
| 11-15 22:00 | steady | 2054 | 1680 | -2.1 | -2.1 | 2016 | 2016 | yes | 2016 | 2016 |
| 11-16 16:00 | steady | 1974 | 1520 | 150.0 | 150.2 | 1824 | 1824 | no | 1824 | 1824 |
| 11-17 08:01 | steady | 2018.9 | 1560 | 219.0 | 219.1 | 1800 | 1800 | no | 1800 | 1800 |
| 11-18 02:00 | falling | 1927 | 1600 | 11.0 | 11.0 | 1916 | 1916 | no | 1916 | 1916 |
| 11-18 20:00 | falling | 1963.2 | 1640 | 11.0 | 11.0 | 1952 | 1952 | no | 1952 | 1952 |
| 11-19 14:01 | rising | 2008 | 1560 | -23.4 | -23.4 | 1872 | 1872 | yes | 1872 | 1872 |
| 11-20 08:00 | steady | 1934 | 1520 | 278.5 | 278.5 | 1656 | 1655 | no | 1655 | 1656 |
| 11-21 02:00 | falling | 1930 | 1560 | 247.9 | 155.3 | 1682 | 1775 | no | 1775 | 1682 |
| 11-21 20:00 | falling | 1900 | 1640 | 303.4 | 155.3 | 1597 | 1745 | no | 1745 | 1597 |
| 11-22 14:01 | rising | 1989 | 1520 | 144.6 | 144.6 | 1824 | 1824 | yes | 1824 | 1824 |
| 11-23 08:00 | steady | 1897 | 1520 | 278.5 | 278.5 | 1619 | 1618 | no | 1618 | 1618 |
| 11-24 02:01 | steady | 2001 | 1680 | 278.5 | 278.5 | 1723 | 1722 | no | 1722 | 1722 |
| 11-24 20:01 | falling | 1885 | 1600 | 367.4 | 234.4 | 1518 | 1651 | no | 1651 | 1518 |
| 11-25 14:01 | rising | 1986 | 1560 | 311.0 | 311.0 | 1675 | 1675 | no | 1675 | 1675 |
| 11-26 08:01 | steady | 1888 | 1480 | 337.1 | 337.2 | 1551 | 1551 | no | 1551 | 1551 |
| 11-26 19:01 | rising | 3118.7 | 2400 | 243.2 | 224.5 | 2875 | 2880 | yes (D no) | 2880 | 2875 |
| 11-27 00:01 | rising | 8825 | 4170 | -1018.9 | -1018.9 | 5004 | 5004 | yes | 5004 | 5004 |
| 11-27 01:01 | rising | 10766 | 4110 | -917.4 | -917.4 | 4932 | 4932 | yes | 4932 | 4932 |
| 11-27 02:01 | rising | 12446 | 4230 | 2141.2 | 2141.2 | 5076 | 5076 | yes | 5076 | 5076 |
| 11-27 03:01 | rising | 14778 | 4550 | 3761.9 | 3761.9 | 5460 | 5460 | yes | 5460 | 5460 |
| 11-27 04:01 | rising | 16910 | 4810 | 3761.9 | 3761.9 | 5772 | 5772 | yes | 5772 | 5772 |
| 11-27 20:01 | rising | 9967.2 | 10100 | -1018.9 | -1018.9 | 10986 | 10986 | no | 10986 | 10986 |

(Edge runs: 11-26 19:01 at 3,119 cfs is inside the 3,000 cfs band; 11-27 00:01, 01:01, 20:01 inside the 6,000 and 12,000 bands. The 1 cfs "shown D vs logged" cases in the table are the rounding cases of check 5.)

Summary, confirmed: 111 of 414 runs differ, first 11-16 23:01; 77 positive, 34 at -1 (finding 3); largest +190 cfs at 11-22 19:00 (falling; A 1,761, D 1,571, Little Falls 1,640); median of the nonzero differences 93 cfs; 68 runs at 50 cfs or more, 38 at 100 or more; mean absolute difference 20.3 cfs. The cap holds on 113 runs under D and 114 under A; it differs on one run (11-26 19:01).

### 7. What is not logged
- Edwards Ferry stage at scoring: the Check 1 code is identical in A and D (the diff of the two functions has no line in it), and its inputs (Edwards Ferry stage, water temperature for the cold model, Little Falls flow) are readings, not rules, so they are the same in both worlds. Taking the outcome from the logged flag is sound.
- Water temperature: needed only by D's Check 3 and logged (`tC`) on 32 of 33; #11 has none, which would make ice plausible under D in November, but Little Falls was 1,600 cfs there, so Check 3 cannot fire. A does not use it for Check 3.
- Stage: logged on all 33.
- Count gate: the only cells under 10 observations are `12000-25000_rising` (7 and 8 at #31 and #33); Check 5 cannot run there under either rule, and #31 (large error only) and #33 (Edwards Ferry, soft) are learned the same way under both. Neither is clamped (A's gate needs 10 after the increment; D's 10 before).
- Bin read failures: none in the 33.
- Nothing else unlogged can change which estimates A leaves out.

### 8. The accuracy line
| | Counted | Left out of the 33 | Sum of absolute errors | Line |
|---|---|---|---|---|
| Start (derived) | 441 | | 3,197.52 | 7.2506% |
| Today's rules (D) | 474 | 0 | 3,634.30 | 7.6673% (equals the live `avgErrorPercent`) |
| Old rules (A) | 468 | 6 | 3,514.00 | 7.5086% |

Over the 33 alone: 13.24% mean under D (33 counted), 11.72% under A (27 counted). The start rests on the live metadata (528 total, 474 counted, sum 3,634.2999) minus the 33 as scored under D (finding 4), and on the old and new rules agreeing on every estimate before 11 November (finding 1). It does not depend on the two unlogged validations of 10 November being known individually. How sure: the start sum is uncertain by about 0.15 (two 1 cfs rounding cases); that moves no reported number at the second decimal. The difference between the tracks (-0.16 point) is determined by the six left out estimates and is exact.

### 9. What the result means
Holding the estimates and their timing fixed is exact for this code. I ran both exports' `makeGFPrediction` on all 126,042 hours three times (no corrections, the 10 November corrections, and an extreme set of plus or minus 3,000 cfs in every cell): the raw estimate, raw stage, flow range, flow state, travel time, scoring due time, Point of Rocks and Edwards Ferry estimates are identical in all three, while the shown number changes on 114,221 hours. The pending slot does not depend on the rules (a left out estimate is claim-deleted before the checks decide, as a learned one is; `storePrediction` and `isExistingPredictionReplaceable` are the same logic in A and D, the latter byte-identical). Track A changes the rules only from 11 November; it does not replay the old app's data path (the old USGS service, v39.11 and later changes), the browser, or anything before 11 November.

What may be said to the owner:
- With the same November estimates, scored at the same times, the old rules would have left out 6 of the 33: four warm low-water checks at 1,480 cfs (20, 21, 22 and 26 November) and the two flood-rise checks of 27 and 28 November.
- The accuracy line would read 7.51% instead of 7.67%. It reads better because estimates are left out of it, not because the estimates were better.
- The learned corrections would end differently in three cells: low-water falling 107 instead of 172 cfs (lower, the four warm checks not learned); low-water rising 311 instead of 136 (higher, because A threw out the flood-rise miss of 27 November); 6,000 to 12,000 falling 401 instead of 505 (the miss of 28 November not learned). Low-water steady (337.17 against 337.15) and 12,000 to 25,000 rising (4,233 in both) are the same.
- The number on the card (as the server computes it) would have been the same on 303 of 414 hourly runs and higher on 77, by up to 190 cfs (median 93 among those that differ), mostly from 20 November in the falling state.
- Against Little Falls at the same hour (a crude yardstick), the old rules' number would have been slightly further off over 14 to 26 November (12.9% against 12.1%), not closer.
- So Part 3 gives no sign that the November rule changes caused the bad fortnight: with the old rules November would not have looked better on the card, only on the accuracy line. (Whether something else caused it is Part 5's question.)

What may not be said:
- Not that the old rules would have made the app as good as before November, or that the rule changes explain the owner's impression.
- Not that this is what the app would have shown under v37.20 in full (data path and browser not replayed), nor anything about October.
- Not that the shown number matches what the owner saw on his screen (the server's number only; the browser is not tested).
- Not that the crude Little Falls comparison measures accuracy at Great Falls; it only fixes the direction.
- Not a label on Part 3 (the plan fixes none).
