# Report: what changed in November? The versions, the USGS numbers, the learning

2026-11-28. Analysis only; nothing in the app was changed. On the owner's word of 2026-11-28: the app did a much better job before November; review the version change history and its effects; what had looked better was the Great Falls number on the card. Plan: `PLAN.md` (version 2, the owner's yes in section 11). Verified: the fact sheet re-derived from the code history by the plan audit (`PLAN_AUDIT.md`); the code comparison re-run by a second party and audited; November's scored estimates under the old rules recomputed by hand (`PART3_AUDIT.md`: pass with notes); the replay's inputs audited and 22 readings matched against the public USGS service (`INPUT_AUDIT.md`: fit for use); the tables computed by two analysts whose eight files are identical byte for byte and rebuilt by a third auditor (`RESULTS_AUDIT.md`: pass with notes).

## In one paragraph

The app's code did not make the estimate worse in November. The code that computes the estimate has not changed since June. The two rule changes of 9 and 10 November did not hurt; they helped slightly. What changed was the data. The Point of Rocks gauge had been reading lower and lower since early October, by up to 29%, and the app's learned corrections had quietly made up for it. On 13 November USGS corrected five weeks of readings at once. From one run to the next that make-up was wrong, and it pushed the number on the card 15 to 19% too high, often onto the cap, for about five days. The app unlearned it by itself, slowly, because at low water each correction cell is scored only once or twice a day. By 25 November the number was back. The rise of 26 to 28 November is a separate matter (the clock and creek reports).

## What this cannot show (read first)

1. **There is no hourly record of the app's own numbers before 10 November.** October is replayed, and a replay is not the live app: hourly values, readings one to two hours old, corrections learned since 2011 where the live app's date from 6 May.
2. **The replay understates the live job.** Over the same hours of 14 to 26 November the live job's number was 11.8% off on average; the replay of what the app saw gives 9.7%. The live job sat at the cap in 31% of hours, the replay in 16%, and the live job caught up about a day later. This makes the comparison below cautious, not generous.
3. **"With the corrected numbers all along" is a world that never existed,** and USGS's corrected record is still provisional. That replay is not "what the app would have shown".
4. **The size of the effect is largely arithmetic.** Given the size of the step and the speed of the learning, a bad stretch had to follow. The replay shows how large it was and how long it lasted; it is not an independent proof of the cause.
5. **What was on the owner's screen was never logged.** The browser changed on 10, 12 and 17 November (section 6). For about 36 hours after the rewrite a freshly loaded page worked from corrected readings only, while the server still held old ones; such a page was probably worse off, not better.
6. **"Little Falls at the same hour" is a crude yardstick.** It ignores the travel time. It is used here because at steady low water the two are nearly the same; on the rise of 27 and 28 November it is not a fair measure.

## 1. The code that computes the estimate: unchanged

- The function that computes the estimate is identical, byte for byte, from v37.0 (18 June) to v39.0; since then it only gained logging.
- The server code as it ran from 2 September to 9 November (v37.20) and today's code (v39.16) were run on every hour of the record, with no corrections and with the live corrections of 10 November: **0 of 126,042 hours differ on any returned field.** As a control, one constant changed in the old code made 56,980 hours differ, and another 18,020 to 22,893.

## 2. The rule changes of 9 and 10 November: not the cause

Two releases changed which scored estimates count and how they are learned (v37.21: warm low-water checks are no longer thrown out; v39.0: estimates far from their cell's usual error are learned in a limited step and no longer thrown out). The 33 estimates the live job scored from 11 to 28 November, at the same times, were put through both sets of rules.

| | Rules before November | Today's rules |
|---|---|---|
| Scored estimates left out | 6 of 33 | 0 |
| Accuracy line at the end | 7.51% | 7.67% (the live line) |
| The server's number, 414 hourly runs | the same on 303; higher on 77, by up to 190 cfs (median 93) | as logged |

- The old rules would have made the accuracy line read better only because six estimates are left out of it (four low-water checks, the two of the rise on 27 and 28 November).
- The number itself would have been slightly further from Little Falls from 14 to 26 November (12.9% against 12.1%, crude yardstick). Today's rules helped a little.
- A correction of what the owner was first told: the estimates thrown out before November were not "the worst misses"; 21 of 35 were off by less than 15%. Counting everything left out during the October flood would have moved the accuracy line by 0.17 points.

## 3. The step in the USGS numbers: the cause of the bad stretch

Today's code was replayed over the whole record twice: on the Point of Rocks numbers as the app saw them, and on the corrected numbers all along. The two input files differ in 859 cells, all Point of Rocks flow between 8 October and 13 November, and in nothing else.

**The reading fixed before the numbers:** over 14 to 26 November, the error of the number shown against Little Falls at the same hour is **9.7% as the app saw it and 3.9% with the corrected numbers all along** (ratio 0.40). The rule called it "the step caused it" below 0.5, provided the replay matches the live log, which it does (the model before correction differs from the logged one by 0.6% at the median).

**How firm is that reading:**
- Every variant on the plan's own window and yardstick stays below 0.5: the median instead of the mean (0.32), cfs instead of percent (0.41), the window shifted by a day (0.39 to 0.46), capped hours left out (0.41), any one day left out (0.39 to 0.42). Resampling the 13 days gives 0.34 to 0.49.
- Two variants come to the line: against Little Falls at the travel-time-shifted moment the ratio is 0.49, and the second half of the window alone gives 0.51.
- Nothing comes near the 0.8 that would have meant "the step did not cause it".

**It was a spike, not a uniform bad fortnight:**

| Days | As the app saw it | Corrected all along | The live job |
|---|---|---|---|
| 10 to 13 November | 3 to 6% off | 3 to 6% off | about 5% |
| 14 to 19 November | 13.9% off; the card at 108 to 120% of Little Falls | 4.8% | 15 to 19% on 14 to 18 November |
| 20 to 26 November | 6.1% off, falling to 2.4% on the 26th | 3.1% | about a day behind the replay |
| 27 and 28 November | 10.0% | 10.0% | the rise; says nothing about the step |

## 4. The mechanism, as the files show it

- **October:** the Point of Rocks reading drifted low (debris at the gauge; USGS's later correction grows from 1% on 9 October to 29% by 9 November). The corrections of the three low-water cells followed it down: from +190 to +260 cfs to −80 to −190 cfs. With correct readings they would have stayed at +185 to +285.
- **13 November, 19:41 UTC:** USGS rewrites five weeks of readings. The job's Point of Rocks reading goes from 1,420 to 1,780 cfs between two runs. The corrections are now wrong by 356, 371 and 438 cfs (falling, rising and steady water), about a quarter of a river of 1,600 cfs.
- **14 to 19 November:** the number stands 15 to 19% above Little Falls and is often held by the cap at 120%.
- **The recovery:** each scored estimate closes 30% of the gap in its cell, and a cell is scored once or twice a day (the three cells share about two scored estimates a day). The steady cell needed about 4 days, the rising cell about 13.
- **Inference, not shown by the files:** that the debris was the cause of the low readings (USGS's field notes say "Debris, moderate" on 3 September and 8 October and "Clear" on 10 November).

## 5. October was not as good as it looked

With the corrected numbers all along, the replay's number is closer to Little Falls from 15 October to 13 November as well (5.0% off against 7.3%). And the good number of early November was partly two errors cancelling: a reading that was too low and a correction that had learned to make up for it. This rests on the replay alone.

## 6. The browser and the screen (facts from the code; untested)

- **Before 10 November (v37.10 to v39.0)** the page was served a saved copy of the readings first and refreshed only every 15 minutes. The number on the card could come from old readings. How old on any given device, nobody can say.
- **v39.1 (10 November):** fresh readings first; the age of the readings is shown.
- **v39.7 (12 November):** the page no longer waits for the learned corrections. If that call takes more than 10 seconds, the card shows an uncorrected number until it arrives; with the correction as large as it was in mid-November that would read about 20% high. Whether this ever happened is not logged.
- **v39.13 (17 November):** the browser's readings come through the app's own function.
- **How it reads:** v39.0 draws unusual scored points as solid points in the 7-day chart and widens its scale; v39.3 prints the model's number before the cap in the cap note (after the step that number was 20 to 35% above Little Falls); v39.8 puts the notes in one box.
- None of these changes the server's number. Whether any of them made the card look worse to the owner cannot be tested.

## 7. The outage and the rise

- **The outage of 16 and 17 November** (USGS's old service slowing down): 25 of 50 runs failed, 3 of 23 hours had no estimate at all, and it cost about one scored estimate. It does not explain the slow recovery.
- **27 and 28 November:** both replays read 10% off. That is the creek-fed rise and the upstream water; it has nothing to do with the step.

## 8. Expectations written before the run that did not hold

The error as the app saw it was expected at 12 to 18% for 14 to 26 November; it was 9.7% in the replay (11.8% live). The corrected replay was expected between 4 and 8% throughout; it was 3.9% in the window and above 8% on some days. "About 5% before 13 November" holds only for 10 to 13 November (7.7% over 8 October to 13 November). The cells were expected to take about ten days; they took 4 to 13. Held: the reading "the step caused it", the match with the live log, about two scored estimates a day, no differing hour in the code comparison, and that the old rules would have left out four to eight estimates (six).

## 9. What may not be said from this review

That the replay is what the app showed (the live job was worse); that with correct data the app would have shown 3.9%; that the whole fortnight was equally bad; that the outage caused or prolonged it; that this is what was on the owner's screen; that October was fine and November broke it; that the errors of 27 and 28 November are the step; that the replay is an independent proof of the cause.

## 10. Where this leaves things (the orchestrator's reading)

- **The answer to "what changed":** not the app. A gauge that drifted for five weeks and was corrected in one batch, met by an app that had learned to make up for the drift and can unlearn only slowly at low water.
- **The weakness this exposes is real and remains:** the app cannot tell a step in its main input from a change in the river, and at low water it corrects itself only once or twice a day per cell. It will happen again whenever USGS revises in a batch. Earlier decisions on this stand (TODO D25, 2026-11-23: wait; no hand edit of the learned corrections; faster learning was tested twice and made ordinary hours worse). This review gives their price: about five bad days.
- **No change is proposed here.** Whether anything should be done about batch rewrites is the owner's question to raise.
- **The check due about 1 December** (TODO D25: has the error come back down?) is answered early by the replay: by 25 and 26 November the number was back at the level of the corrected replay, with the live job about a day behind.
