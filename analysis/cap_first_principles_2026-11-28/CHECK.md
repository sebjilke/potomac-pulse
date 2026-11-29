# Independent check of MEMO.md (cap from first principles, 2026-11-28)

Checker started 00:48 UTC on 29 November 2026; this report written 02:14 UTC. Own scripts in `check/`, own USGS pulls in `check/raw/` (public service, no key, no custom header; pulled 00:48, 01:19 and 02:05 UTC). Nothing else was changed. All river readings from 28 and 29 November are provisional.

**Verdict: the memo's numbers HOLD WITH CORRECTIONS.** Every long-record number reproduces exactly with independent code. The corrections are small (upstream gauge times, a rounding, one study quote). The qualifiers are larger: the headline failure rate of the premise depends heavily on an assumed travel time and on a stand-in truth that counts local creek water. The Edwards Ferry results hold up under sensitivity, with one clear exception: on a creek-fed rise the Edwards Ferry anchor also carries the creek water.

## 1. How often the cap's premise fails (long record)

Own script `check/premise_check.py` (integer-hour arrays, linear interpolation only between two consecutive hourly stamps), same definitions as the memo.

| Figure | Memo | Mine | Ruling |
|---|---|---|---|
| Fail share, central clock | 1.45% (1,856 of 127,873) | 1.45% (1,856 of 127,873) | RIGHT BUT NEEDS A QUALIFIER (travel time, local creeks; below) |
| Episodes a year (gap over 24 h) | about 21 | 21.1 (315 in 14.94 years) | RIGHT BUT NEEDS A QUALIFIER (with a 1 h gap rule: 407 runs, 27 a year) |
| Fail share, 45% clock | 1.93%, about 24 a year | 1.93%, 23.6 a year | RIGHT BUT NEEDS A QUALIFIER: 45% is the memo author's own choice, not the clock study's long end. The clock study's long end is about 42 to 45% of the fitted lag (3.1 h at 10,000 cfs against 3.3 h from 45%), so "45%" is a little longer than the study's long end. |
| By flow, below 3,000 / 3,000 to 6,000 / 6,000 to 12,000 / 12,000 to 25,000 / above | 2.4 / 1.8 / 1.1 / 0.7 / 0.6% | 2.39 / 1.80 / 1.12 / 0.72 / 0.63% | RIGHT BUT NEEDS A QUALIFIER: the low-water excess comes from the assumed clock (longer travel at low flow) and from summer storms. On fixed hours the pattern reverses (long_record_results.txt: more failures at high flow). |
| Little Falls rising hours | 10.0% (935 of 9,314) | 10.0% (935 of 9,314) | RIGHT |
| Truth over cap when failing | median 1.10, 90th percentile 1.47 | 1.095, 1.472 | RIGHT |

**What the failing hours are.** I looked at all 1,856 (`check/fail_audit.py`, `check/fail_source.py`).
- Data errors are not a big part. 58 hours (3%) are a recovery from a dip in the reading; 57 hours (3%) have water at or below 1 C (possible ice); 232 (12.5%) are short spikes, most of them real summer storm pulses (for example 1 September 2021, 8 July 2019), not bad data.
- **Half the failing hours show no rise at Edwards Ferry.** On 931 of 1,856 (50%) the Edwards Ferry stage that feeds the water at Great Falls rose by less than 5%. On 412 of those 931 the gauged creeks that join between Edwards Ferry and the falls (Seneca, Broad Run, Goose) explain less than a fifth of the Little Falls rise. 47% of all failing hours fall in July to September. These are mostly local storm rises. Part of that water joined below the falls, which the stand-in truth (Little Falls later) counts as Great Falls water. The memo names this weakness for creek-fed rises but still counts these hours as premise failures.
- Rough bounds (my classification, not a measurement): without the 412 unexplained hours the fail share is 1.13%; without all 931 hours with a flat Edwards Ferry it is 0.72%.

**How a value between hourly points is read.** Linear between hourly medians. Each stamp T is the median of readings in [T, T+1 h) (PROVENANCE), so it sits about 20 minutes after T. The memo shifts both the reading and the truth the same way, so the gap between them is right. Hourly medians smooth the steepest fronts a little.

**Sensitivity (central split unless stated):**

| Change | Fail share | Episodes a year | Rising hours failing |
|---|---|---|---|
| Travel time halved | 0.56% | 13.4 | 4.6% |
| As in memo | 1.45% | 21.1 | 10.0% |
| Travel time doubled | 3.53% | 28.6 | 21.5% |
| Reading 0 min old | 1.22% | 19.0 | 8.0% |
| Reading 60 min old | 1.78% | 23.5 | 12.0% |
| Reading 75 min old | 1.93% | 24.0 | 13.4% |
| 45% split, reading 60 min old | 2.32% | 25.5 | 15.3% |

**Is "1.2 x a reading 30 minutes old" fair to the live app?** Optimistic for the app. The tech appendix (5.6) says the reading is typically 10 to 70 minutes old. On the evening in question the card held 14,880 = 1.2 x 12,400 at 20:50 UTC, while Little Falls read 12,700 at 20:50. The 12,400 was therefore 60 to 105 minutes old. USGS delivery was about 1 hour behind at 00:48 UTC and about 15 minutes behind at 02:05 UTC. With a 60-minute reading the share is 1.78%, not 1.45%.

## 2. Tonight's check

**Readings (my read of the raw files, UTC; Little Falls reports every 5 minutes, not every 15):** 23:10 13,400; 23:15 13,500; 23:50 13,900. The memo's "about 13,450 and 13,900" is RIGHT (13,450 is its own interpolation at about 23:12). From these, the card at 20:50 was 7 to 10% too high (14,880 / 13,900 = 1.07; 14,880 / 13,500 = 1.10). The memo's "7 to 11%" is a rounding: corrected to 7 to 10%.

**The app's 20:01 run** (app_sync_gf_20261128T2102Z.json): rawFinalCFS 20,541; correctionApplied 4,062; 20,541 - 4,062 = 16,479; lfCFS 12,400, cap 14,880; predictedCFS 14,880; ceilingApplied true; porEstimateCFS 22,991; efEstimateCFS 16,772; validationDue 22:57:48 UTC. All RIGHT. One fact the memo leaves out: the app's own Great Falls to Little Falls time in that run is 2.95 h. If the 14,880 on the card is that 20:01 run, its own truth time is about 22:25 to 23:00 UTC, when Little Falls read 13,000 to 13,300. The card was then 12 to 14% too high, so the memo's conclusion gets stronger.

**When would the conclusion flip?** Little Falls first read 14,880 or more at **00:45 UTC on 29 November (14,900)**. For the card at 20:50 to have been too low, the water would have needed **3 h 55 min or more** from Great Falls to Little Falls. That is 1.65 times the central clock (2.4 h), about 1.3 times the clock study's long end (about 2.9 h at this flow) and 1.3 times the app's own 2.95 h. So the memo's conclusion holds across the whole measured range. It fails only if the last stretch is much slower than the split by distance, which nobody has measured.

**Wording.** The memo calls check 1 "PASSED" under its own rule (Little Falls not above 14,880 by 23:50). That is RIGHT. Its expected range (13,000 to 13,800) was missed at the top (13,900), as the memo says.

**Check 2, settled as far as the readings allow (newest Little Falls reading 16,500 at 01:50 UTC; pulled 02:05 UTC).** Stand-in truth is Little Falls one travel time later. The cap uses the reading 30 minutes old (60 minutes in brackets):

| UTC (28 Nov) | Cap | Truth, central clock (about 2.35 h) | Truth / cap | Truth, 45% clock (about 2.95 h) | Truth / cap |
|---|---|---|---|---|---|
| 22:00 | 15,360 (15,240) | 14,441 | 0.94 (0.95) | 15,100 | 0.98 |
| 22:15 | 15,360 (15,240) | 14,641 | 0.95 (0.96) | 15,451 | **1.01** |
| 22:30 | 15,480 (15,360) | 14,964 | 0.97 (0.97) | 15,780 | **1.02** |
| 22:45 | 15,600 (15,360) | 15,323 | 0.98 (1.00) | 16,229 | **1.04** |
| 23:00 | 15,720 (15,480) | 15,615 | 0.99 (**1.01**) | not yet | |
| 23:15 | 15,840 (15,600) | 15,919 | **1.005** (**1.02**) | not yet | |
| 23:30 | 15,960 (15,720) | 16,496 | **1.03** (**1.05**) | not yet | |
| 23:45 and later | | not yet (needs Little Falls after 01:50) | | not yet | |

So **the premise failed tonight, as check 2 expected**: from about 23:15 UTC on the central clock, about 22:15 on the 45% clock, and about 23:00 with a 60-minute reading. As far as can be seen it is small so far (at most 3 to 5% above the cap by 23:30), and it is still growing (Little Falls rose about 1,600 cfs between 00:50 and 01:50). Hours from 23:45 UTC on cannot be judged yet. The pre-registered expectation "Little Falls passes 1.2 x its own 22:30 reading (15,720) between 01:00 and 05:00 UTC" came true: 15,700 at 01:25 and 15,900 at 01:30.

**The memo's Edwards Ferry ratio tonight** (my code, with the long-record rule that uses Little Falls 30 minutes old; the memo's today_table.py uses Little Falls now, which runs 1 to 1.5% higher): 22:00 14,552 against a later 14,441 (+0.8%); 23:00 15,942 against 15,615 (+2.1%). It called the crossing correctly.

**Other facts in "Today's rise":**
- WRONG: the upstream gauge times are Eastern time labelled UTC. Hancock was about 20,500 cfs at 09:00 UTC (peak 20,800 at 08:00), not at 04:00. Shepherdstown was 21,300 at 17:00 UTC, not 12:00. Millville was 15,800 at 12:15 to 13:15 UTC, not 08:00. Point of Rocks (12,200 at 12:00, 30,000 at 20:00 UTC) is RIGHT.
- RIGHT: Edwards Ferry 18,707 = 160 x 7.52^2.36; the 26% gap (18,707 / 14,880 = 1.257); Edwards Ferry 9.27 ft at 00:30 UTC.

## 3. The Edwards Ferry ratio (Part 3, A and B)

Own script `check/ef_check.py`. Reproduces ef_ratio_results.txt exactly.

| Figure | Memo | Mine | Ruling |
|---|---|---|---|
| Rising hours, median miss: ratio / Little Falls now | 2.5% / 6.0% (n 9,101) | 2.47% / 6.00% (n 9,101) | RIGHT BUT NEEDS A QUALIFIER (stand-in truth, in-sample lag) |
| Rising hours, mean miss | 5.5% / 8.6% | 5.46% / 8.64% | RIGHT |
| Truth above the cap | 0.91% against 1.47% | 0.91% against 1.47% (124,456 hours) | RIGHT |
| Looser than today's cap | 32% of hours, truth above 1.2 x Little Falls on 3.3% of those | 31.7%, 3.3% (1,297 of 39,416) | RIGHT |

**Leaks.** None found. At hour t the estimate uses Little Falls at t - 0.5 h, a lag computed from that reading, and Edwards Ferry at t - 0.64 lag and t - lag (at least 2.4 h in the past, so in hand even with an hour of delivery delay). The lag law was fitted by the clock study on the same 2011 to 2026 record (31 rises), so the result is in-sample, as the memo says.

**Same hours?** Yes: both estimates are scored on the same 124,456 hours (9,101 rising). 3,417 hours (2.7%) are dropped for a missing Edwards Ferry reading, 213 of them rising. Dropping them does not flatter the ratio: the premise fails on 0.67% of the dropped hours against 1.47% of the kept ones, and Little Falls now does better there (median 4.7%).

**Not rising and all hours:** the ratio is also better there. Not rising (115,355 hours): median 0.78% against 1.70%. Falling: 0.87% against 2.99%. All hours: 0.84% against 1.81% (means 2.08% against 3.00%). Signed mean on rising hours: -1.5% against -5.8%.

**Sensitivity** (rising hours, median miss of the ratio; Little Falls now is 6.0% unless the truth changes):

| Change | Ratio median | Truth above C3 |
|---|---|---|
| Lag x 0.8 | 3.2% | 0.97% |
| Lag x 1.25 | 2.5% | 0.91% |
| Lag x 0.5 | 4.4% | 1.14% |
| Lag x 2 | **7.7% (worse than Little Falls now)** | 1.01% |
| Split 50/50 | 3.0% | 0.84% |
| Split 55/45 | 2.6% | 0.86% |
| Truth on 45% clock, estimate unchanged | 3.1% against 7.0% | 1.21% against 1.95% |
| Truth on 18% clock | 2.4% against 3.9% | 0.38% against 0.57% |
| Truth on 72% clock | 5.6% against 9.5% | 2.34% against 3.57% |

The advantage survives every plausible error in the lag and the split. It is lost only with a lag twice too long.

**Qualifier the memo understates:** the ratio is built to forecast Little Falls a fraction of a lag ahead, and the truth is exactly that. Part of its edge is the yardstick. More important:

**The creek-fed rise of 26 and 27 November** (raw P8D files, `check/today_check.py`). Edwards Ferry stayed flat while Little Falls rose:
- At 17:00 UTC on 26 November the ratio estimate was 1,924 against a later Little Falls of 3,964 (-51%). Difficult Run alone was 770 to 1,600 cfs over those hours.
- Through the evening the anchor (Little Falls now x ratio, 3,133 to 4,520 at 21:00 to 00:00 UTC) was only 10 to 16% below the capped card. The card was 51 to 76% above the flow at the falls (creek look), so the anchor was probably still well above it too. The reason: the anchor starts from Little Falls now, which carries the creek water.
- The morning of 27 November went the other way: 04:00 to 08:00 UTC the ratio estimate was 7 to 20% above the later Little Falls (06:00: 7,664 against 6,396).

So the memo's claim that a band around option B "would also catch creek-fed overshoots" is NOT supported by the one creek-fed rise there is.

## 4. The memo's claims about the earlier studies

Quoted figures, checked against the sources:
- Cap study (REPORT.md): one in five capped among badly-low rising hours (section 0.4): RIGHT. 43% badly low on large-rise limbs: RIGHT. Cap binds on about 4% of hours (section 3): RIGHT. The overall-error hurdle on 2012 to 2019 (section 1): RIGHT. Section 10 "only these ten looser rules were tested": RIGHT.
- **None of the ten rules used Edwards Ferry: RIGHT.** The rules are F135, F150, F200, LF3, LF6, MR, UP (Point of Rocks), RIS, ICE, N. The report never mentions Edwards Ferry. MR follows the model's rise, and the model contains an Edwards Ferry blend, so the gauge enters only indirectly.
- Evidence sheet: "19% too high, capped 1% too high" (+19.3% and +0.9%, 2,511 capped hours): RIGHT BUT NEEDS A QUALIFIER. It is on the app's own clock, and the sheet itself warns that part of it is built into how the hours were picked. One in twelve on the measured clock (eleven in twelve not capped): RIGHT. 10.7% on 4,397 rising hours: RIGHT.
- Clock build / evidence sheet: 25% not 43% (114 of 452): RIGHT.
- Clock study: 273 x Q^-0.394, 4 rises above 12,000 cfs, 36% by distance: RIGHT.
- Creek look: 51 to 76% (4 to 7 pm Eastern, floor case, central clock; 41 to 98% across clocks): RIGHT.

The five criticisms (the memo lists five, not four):
1. "Never tested the cap's own premise": PARTLY FAIR. There was no model-free test. But the cap study did count against the truth what the cap costs: 215 hours pushed from within 15% to badly low, plus 76 from high to low, out of 2,511 capped hours. The clock build counts 906 against 840. "Says nothing about" overstates.
2. Wrong signals, no Edwards Ferry: FAIR on the fact. Overstated in its physics: "Point of Rocks says nothing about Great Falls now" is too strong, and Point of Rocks readings also carry water that reaches Great Falls in the coming hours, only further ahead.
3. Averaging over quiet water: FAIR AS A TILT, but it did not decide the result. Cap study section 4: even without the hurdle, no rule had fewer badly-off rising hours (best LF6, 1,382 against 1,321). The memo half says this.
4. Same gauge as yardstick and cap: FAIR, and supported by the creek look.
5. Large-rise figures on 13 rises and the too-long clock: FAIR.

## 5. Anything else

- Code facts: RIGHT. `applyGFCorrection` is at model.js lines 705 to 721; `CEILING_RATIO = 1.20` at model.js 502 and constants.js 136; the v28.0 origin is in the code comment at model.js 500 to 501; tech appendix 5.6 gives "200% or more", -509 against -61 cfs, and "10 to 70 min old".
- "Water takes only about 2.5 to 5 hours": on the clock study's own table it is 2.2 to 5.5 h on the central clock (15,000 down to 1,500 cfs) and up to 6.8 h on the long end. The memo's physics section does say 4 to 6 h at low water.
- Analogs ("within 3 h in 13 of 22"): the script tests Little Falls at exactly +3 h and +6 h, not "within". The counts are right; the word is loose.
- The "98.5% of hours" headline is 100% minus a number that ranges from 96.5% to 99.4% under half or double travel time.
- Not examined by the memo or by me: on a rise the wave flattens between Great Falls and Little Falls, so Little Falls later can sit below the peak flow at the falls. Unmeasured.

## What the owner may be told as checked

1. Every long-record number in the memo was reproduced exactly by an independent script: on the measured clock, Little Falls one travel time later is above 1.2 x the cap's reading on 1.45% of hours, about 21 episodes a year, and on 10% of Little Falls rising hours.
2. That rate rests on the assumed travel time: 0.56% if travel is half as long, 3.5% if twice as long. With the 60-minute-old reading the app had tonight it is 1.8%.
3. Half of those failing hours show no rise at Edwards Ferry and fall mostly in summer storms, so part of them is creek water that joined below the falls. At Great Falls itself the rate is probably lower than 1.45% (my rough bound 0.7 to 1.1%, a classification, not a measurement).
4. At 20:50 UTC on 28 November the card (14,880) was 7 to 10% above what Little Falls read when that water arrived (13,500 to 13,900), so it was not too low then. That reading would flip only if the water took 3 h 55 min or more to reach Little Falls, which is beyond every measured clock.
5. Later that evening the cap's premise did fail, as predicted: from about 23:15 UTC (central clock), Little Falls later read above the cap, by up to 3 to 5% at 23:30. Hours after 23:45 UTC cannot be judged yet.
6. The Edwards Ferry ratio estimate (Little Falls now x the ratio of two past Edwards Ferry readings) has a median miss of 2.5% against 6.0% for Little Falls now on 9,101 rising hours, uses no future data, and keeps its lead if the lag is off by 20 to 25% or the split is 50/50.
7. As a cap rule it would leave the truth above the cap on 0.91% of hours instead of 1.47%, and it would loosen the cap on 32% of hours; on 97% of those the old cap was not too tight.
8. The earlier studies' figures are quoted correctly, and it is true that none of the cap study's ten rules used Edwards Ferry.

## What he may not be told

- That the premise fails "about 21 times a year" as a fact about Great Falls. It is a fact about Little Falls later, on an assumed clock, and it includes creek water from below the falls.
- That the Edwards Ferry ratio or a band around it "would catch creek-fed overshoots". On 26 November it carried the same creek water as the card.
- That the ratio's advantage is shown out of sample. The lag was fitted on the same record, and the truth is the same gauge it forecasts.
- That Hancock peaked "around 04:00 UTC", Shepherdstown 21,300 "at 12:00" or Millville 15,800 "at 08:00" UTC. Those are Eastern times.
- That tonight's premise failure is large, or how large it got after 23:30 UTC. That cannot be seen yet.
- That the earlier studies "never tested" what the cap costs. They counted it against the truth; they did not test the premise without the model.
