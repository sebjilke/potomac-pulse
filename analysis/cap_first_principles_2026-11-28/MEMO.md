# Does the cap make sense in its current form?

> **Note added by the orchestrator, 2026-11-28 about 9:20 pm Eastern, after the independent check (`CHECK.md`: the numbers hold with corrections).** The memo below is unchanged. Four corrections from the check: (1) the times of the upstream gauges in "Today's rise" are Eastern time labelled UTC (Hancock about 20,500 cfs at 09:00 UTC, Shepherdstown 21,300 at 17:00 UTC, Millville 15,800 at 12:15 to 13:15 UTC; the Point of Rocks figures are right); (2) "7 to 11% too high" is 7 to 10%; (3) the sentence that a band around alternative B "would also catch creek-fed overshoots" is not supported (on 26 November the anchor started from a Little Falls reading that carried the creek water); (4) "they never tested the cap's own premise" is overstated: the earlier studies did count what the cap costs against the truth, what they lacked was a test without the model. Qualifiers the reader needs: the 1.45% and "21 a year" swing with the assumed travel time (0.56% at half, 3.5% at double; 1.8% with a 60 minute old reading), and about half of the failing hours show no rise at Edwards Ferry, so they are not all failures at Great Falls (rough bound there 0.7 to 1.1%). See `CHECK.md`.

A fresh look from the starting point, 2026-11-28. Written by an agent that had no part in the earlier studies. Analysis only: nothing in the app was changed. Every number computed here is a **first look that nobody has checked yet**. River readings from today are **provisional** USGS values.

## The answer in five lines

1. **Only in named situations.** The cap's idea is sound on steady, falling and gently rising water, which is about 98.5% of hours. It is wrong on the steep front of a rise, and it is too loose when creeks below the falls swell Little Falls.
2. **The cap is not the main problem.** Water takes only about 2.5 to 5 hours from Great Falls to Little Falls. So "Little Falls now plus 20%" is usually a fair upper bound. The model it guards overshoots badly on rises: today at 20:01 UTC the model said 20,541 cfs before its correction, when the falls carried about 13,000.
3. **At 20:50 UTC today the cap was not holding the number too low; the card was about 7 to 11% too high.** Little Falls later read about 13,450 to 13,900 cfs for that water, below the 14,880 shown (provisional readings; my check, written down before the readings came in, passed). The Edwards Ferry number on the card (18,707 cfs) describes water that reaches Great Falls about 4 hours later, so it cannot be used to check Great Falls at the same moment.
4. **What is wrong with it as built:** it looks only at Little Falls. It cannot loosen when Edwards Ferry shows a real wave arriving, and it loosens when creek water that never passed the falls lifts Little Falls.
5. **Next step:** one pre-registered replay of a cap that also reads Edwards Ferry (the "Edwards Ferry ratio" cap below), with the plain Edwards Ferry ratio estimate scored in the same run.

## Weaknesses of this memo, first

- There is no gauge at Great Falls. My stand-in for "the flow at Great Falls at hour t" is Little Falls one travel time later. The travel time comes from the clock study's fit (Edwards Ferry to Little Falls) and its split by distance (36% of that time for the last stretch). The split is an assumption, and above 12,000 cfs the fit rests on 4 rises only.
- Little Falls later also carries creek water that joined below the falls, so on creek-fed rises the stand-in is too high.
- All long-record numbers are my own, from a script run once, with no second analyst and no audit. The lag fit I use was made on the same record, so the Edwards Ferry results are in-sample.
- "Little Falls now" and "Little Falls times a ratio" have a built-in advantage when the truth is Little Falls a few hours later.
- I saw the app's own numbers only for its 20:01 UTC run (public payload) and up to 13:01 UTC (log export). I did not see the card at 20:50; the 14,880 is the owner's report, and the app's 20:01 run (public payload) shows the same 14,880 = 1.2 x 12,400.

## Part 1: from the starting point

The physics and the fixed-hour counts were written before I read any earlier study. The rows marked "measured clock", the analogs' use of it, and the hour-by-hour table were computed after I had read the clock study (I needed its lag fit). The first draft of this part, as written then, is kept unchanged in `data/MEMO_part1_as_written_before_reading_studies.md`. One thing changed after that draft, and I say so openly: my first guess was that the owner was right at 20:50. When I later timed today's rise on the measured clock (from the clock study, which I read in Part 2), that guess no longer held. Both versions are on file.

### What the cap does and why it exists
After the model has built its Great Falls number and subtracted the learned correction, the number is cut to 1.2 x the latest Little Falls reading if it is higher (`applyGFCorrection`, netlify/functions/shared/model.js lines 705 to 721; `CEILING_RATIO = 1.20` at line 502 and src/model/constants.js line 136). It came in with v28.0. The tech appendix (section 5.6) gives the reason: the Point of Rocks change term plus the Edwards Ferry blend "can overshoot by 200% or more", and 120% was preferred to 110% because 110% read too low on rising hours (-509 cfs against -61 cfs on average). The learning never sees the cap; it changes only the shown number.

### The assumption, in one sentence
The flow at Great Falls right now is never more than 20% above what Little Falls read a few minutes ago.

### The physics: when it is true and when it must be false
- **Steady or falling river.** Great Falls now is what Little Falls will read in a few hours, which is at or below what it reads now. True. Here the cap is a cheap guard against a broken input (a bad upstream reading, ice, a wrong learned correction).
- **A rise from upstream, or from creeks that join above the falls** (Monocacy, Goose Creek, Broad Run, Seneca Creek). The water passes Great Falls first. Whether the assumption holds depends on one thing: does Little Falls rise more than 20% within the travel time? With a travel time of about 2.5 h at 12,000 cfs, the rise must run faster than about 7% per hour to break it. At low water the travel time is 4 to 6 h, so a slower rise breaks it. So it is false on steep fronts, and more easily at low water.
- **A rise from creeks below the falls** (Difficult Run and the small creeks of the gorge). Little Falls goes up and Great Falls does not. The assumption is safe, but the cap is then too loose: it lets a model overshoot through.
- **The model is wrong.** In steady water the cap catches it. On a real rise the cap cannot tell an error from a real rise.

### What the long record says, with no model at all
File: analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv (130,416 hours, December 2011 to 9 November 2026). Scripts and outputs in this folder (computed by me today, first look):

| Question (stand-in truth = Little Falls one travel time later; cap reading 30 min old) | Result | Source |
|---|---|---|
| Hours where the cap's premise fails, measured clock (central) | 1.45% of hours, about 21 separate episodes a year | long_record_clock_results.txt |
| Same, longer clock (45% split) | 1.93%, about 24 a year | same |
| By flow (central): below 3,000 / 3,000 to 6,000 / 6,000 to 12,000 / 12,000 to 25,000 / above | 2.4% / 1.8% / 1.1% / 0.7% / 0.6% | same |
| On Little Falls rising hours (10% up on 6 h before) | fails on 10.0% (935 of 9,314) | same |
| When it fails, truth divided by the cap | median 1.10, one failure in ten 1.47 or more | same |
| Hours like today's (EF-implied at least 1.35 x LF, Edwards Ferry rising fast, Point of Rocks up 50% in 6 h): 22 past rises | Little Falls above the cap level within 3 h in 13 of 22, within 6 h in 21 of 22 | analogs_results.txt |
| Edwards Ferry's rating law against Little Falls in steady water, by year 2011 to 2026 | reads 0.86 to 0.93 of Little Falls every year (reads low, not high) | analogs_results.txt |

The fixed-hour counts (3, 4, 6 and 8 h, long_record_results.txt) are higher (2.5% at 4 h) because they ignore that travel is shorter at high water; the measured-clock rows above are the fair ones.

### Today's rise
A real main-stem wave is coming down: Hancock near 20,500 cfs around 04:00 UTC, Shepherdstown 21,300 at 12:00 and rising, the Shenandoah at Millville 15,800 at 08:00 (data/raw/iv_upstream_flow_P4D.json). Point of Rocks went from 12,200 cfs at 12:00 UTC to 30,000 at 20:00. The rise of 26 and 27 November before it was creek-fed.

The app's run at 20:01 UTC (its public pending row, data/raw/app_sync_gf_20261128T2102Z.json, read from file): model before correction 20,541; learned correction 4,062; before the cap 16,479; cap 14,880 = 1.2 x 12,400; shown 14,880. The model's Point of Rocks part alone said 22,991, its Edwards Ferry part 16,772. The app scores this run against Little Falls at 22:57 UTC.

Hour by hour (data/today_table.csv, from scripts/today_table.py; computed by me, provisional readings). "Water at the falls" uses the Edwards Ferry ratio explained in Part 3. "Little Falls later" is the stand-in truth, filled in only where it has been observed.

| UTC | Little Falls 30 min before (the cap's reading) | Cap (1.2 x) | Edwards Ferry stage | EF-implied (app law) | Point of Rocks | Water at the falls, Edwards Ferry ratio | Little Falls later (central clock, about 2.4 h) | Later (long-end clock) |
|---|---|---|---|---|---|---|---|---|
| 28 12:00 | 9,220 | 11,064 | 6.39 ft | 12,738 | 12,200 | 10,833 | 10,800 | 11,108 |
| 28 13:00 | 9,680 | 11,616 | 6.43 ft | 12,927 | 14,700 | 11,230 | 11,200 | 11,500 |
| 28 14:00 | 10,200 | 12,240 | 6.47 ft | 13,118 | 17,900 | 11,519 | 11,600 | 11,853 |
| 28 15:00 | 10,700 | 12,840 | 6.5 ft | 13,262 | 20,200 | 11,862 | 12,000 | 12,283 |
| 28 16:00 | 11,200 | 13,440 | 6.58 ft | 13,650 | 22,200 | 12,190 | 12,273 | 12,383 |
| 28 17:00 | 11,600 | 13,920 | 6.7 ft | 14,245 | 23,700 | 12,428 | 12,400 | 12,500 |
| 28 18:00 | 12,000 | 14,400 | 6.95 ft | 15,531 | 25,500 | 12,483 | 12,600 | 12,700 |
| 28 19:00 | 12,300 | 14,760 | 7.25 ft | 17,160 | 27,700 | 12,694 | 12,871 | 12,900 |
| 28 20:00 | 12,400 | 14,880 | 7.6 ft | 19,180 | 30,000 | 12,943 | 13,000 | 13,284 |
| 28 21:00 | 12,600 | 15,120 | 7.96 ft | 21,393 | 31,800 | 13,613 | 13,500 | not yet |
| 28 22:00 | 12,800 | 15,360 | 8.34 ft | 23,882 | 33,400 | 14,680 | not yet | not yet |
| 28 23:00 | 13,100 | 15,720 | 8.72 ft | 26,530 | 34,400 | 16,186 | not yet | not yet |

**What the Edwards Ferry number means.** 18,707 cfs is the app's law applied to 7.52 ft at Edwards Ferry (160 x 7.52^2.36). Edwards Ferry is about 4 h of travel above Great Falls at this flow. On a rise it should read well above Great Falls at the same moment. A gap of 26% between the two numbers at 20:50 is what a sound estimate looks like on this rise, not a sign of a fault.

### Follow-up: what Little Falls read afterwards
Readings pulled up to 00:46 UTC on 29 November (provisional; the newest Little Falls reading in hand is 23:50 UTC, 13,900 cfs; data/raw/followup/).

- **Check 1 (written 21:10 UTC in PREREGISTERED_CHECK.md, before the readings): PASSED.** The water at Great Falls at 20:50 UTC reached Little Falls at about 23:15 (central clock) to 23:50 (long end). Little Falls read about 13,450 and 13,900 cfs then (interpolated from the 15-minute readings). Both are below the 14,880 on the card. I had expected 13,000 to 13,800; the long-end value is just above that range.
- So at 20:50 the card was about 7 to 11% **too high** against the stand-in truth, not too low. Without the cap it would have shown about 16,479 (the 20:01 run's value before the cap), 19 to 23% too high. Today, at that hour, the cap moved the number toward the truth.
- The Edwards Ferry ratio estimate for 20:00 to 21:00 UTC (12,943 and 13,613) was within about 1% of what Little Falls later read (13,000 and 13,500).
- **Check 2 is still open:** whether the cap's premise fails later tonight. The Edwards Ferry ratio says the water at the falls passes the cap level after about 23:00 UTC (16,186 against a cap of 15,720 at 23:00), and Edwards Ferry kept climbing (9.27 ft at 00:30 UTC). If that holds, tonight's cap is too tight from about 23:00 UTC on. Re-run `python3 -I scripts/today_table.py data/raw data/today_table.csv` after a fresh pull (README) to settle it; the truth for 23:00 arrives at Little Falls about 01:30 UTC.

## Part 2: the earlier studies, where they hold and where they do not

Read after Part 1: analysis/cap_study_2026-11-26/ (REPORT, PLAN, RESULTS_AUDIT), analysis/cap_options_2026-11-28/EVIDENCE.md, analysis/clock_study_2026-11-27/REPORT.md, analysis/clock_build_2026-11-27/REPORT.md (through TODO and the evidence sheet), analysis/creek_look_2026-11-27/REPORT.md, analysis/cap-mechanism-map-2026-11-10.md, TODO rows A6, A7, D27, D28, D29, D32.

### Where they hold
- **"With this model, the cap is closer than no cap."** Holds, and my look agrees for a reason the studies do not state: the premise itself is true on about 98.5% of hours, so the cap rarely cuts a correct number. On the hours it holds, the model reads 19% too high on average and the capped number 1% too high (evidence sheet, from the audited cap study files). Today's 20:01 run is a live example: 20,541 before correction against roughly 13,000 at the falls.
- **"Most low readings on a rise are not the cap's doing."** Holds. Only one in five badly-low rising hours is capped (cap study), one in twelve on the measured clock (clock build). That is the model, not the cap.
- **The clock.** The clock study's finding that the app's clock was too long is sound, and I use its measured fit. Its own caution (high water barely measured, split by distance assumed) applies to my numbers too.
- **The creek look** found the other side of the cap: on 26 November evening the capped card stood 51 to 76% above the flow at the falls, because Little Falls carried creek water from below the falls. That is a real fault of tying the cap to Little Falls, and it points the opposite way from the owner's worry.

### Where the way they examined it could hide a problem
1. **They scored the app with the cap against the app with looser caps. They never tested the cap's own premise.** That answers "does the patch help this model?", not "is the patch right?". The answer to the first is yes. It says nothing about the 1.5% of hours where the cap is cutting a number that is too low already.
2. **The candidate rules all loosened on the wrong signal.** Little Falls' own past rise (it lags), the model's own rise (it overshoots), Point of Rocks (10 to 20 h upstream, so a rise there says nothing about Great Falls now). None used Edwards Ferry, the only gauge whose readings already contain the water that will be at Great Falls in the next hours. So "no better rule found" means "none of these ten", as the report itself says in section 10, not "the cap as built is right".
3. **Averaging over years of quiet water.** The hurdle was "no loss in overall error, all hours of 2012 to 2019". The cap binds on about 4% of hours; any rule pays for its noise on the other 96% while it can only gain on a few. That tilts the result toward keeping. The studies did report rising and large-rise groups separately, so this is a tilt, not a hidden result.
4. **The yardstick is the same gauge as the cap.** Truth is Little Falls later, the cap is Little Falls now. On creek-fed rises both are inflated by the same creek water, so the studies cannot see the cap being too loose there (the creek look shows it can be).
5. **The large-rise figures** rest on 13 rises since 2020 and on the app's too-long clock. The clock build already showed they were too pessimistic about the cap (badly low 25% of hours, not 43%).

### Is it the studies or the owner's instinct that is off?
Mostly the studies hold for what they asked; they asked a narrower question than the owner. The owner's general instinct (on a fast rise the truth can be above 120% of Little Falls) is right: it happens about 21 times a year. His reading at 20:50 today was most likely off, because he compared Great Falls with Edwards Ferry, which on a rise reads ahead of the falls by hours. The readings tonight bear this out: the card was too high at 20:50, not too low, and the cap had pulled it toward the truth. But the same readings suggest that two or three hours later, when the steep part of the wave reached the falls, the cap began to hold the number too low. That is the situation he had in mind; he looked a few hours early.

## Part 3: verdict, alternatives, the next step

### Verdict
**The cap makes sense only in named situations.** On steady, falling and gently rising water it is right and useful. It is wrong on steep fronts (fails on 10% of Little Falls rising hours, worst at low water where travel takes longer), and it is too loose on rises fed by creeks below the falls.

What exactly is wrong, in order of weight:
1. **It ignores the upstream gauges.** Edwards Ferry already shows what will be at Great Falls in the next 4 h. The cap cannot use that, so on a true steep front it holds the number down for no reason.
2. **It is tied to Little Falls now**, which carries water that never passed the falls on creek-fed rises. Then the cap is too loose.
3. **The fixed 20%** is less important. The same 20% covers more hours at high water (travel about 2.5 h) than at low water (4 to 6 h). The earlier ladder (110% to 175%) shows no fixed setting fixes both sides.

### Three alternatives in principle
**A. Edwards Ferry ratio cap.** Water at Little Falls now passed Edwards Ferry one lag ago (lag about 6.6 h at 12,500 cfs; 273 x Q^-0.394, clock study). Water at Great Falls now passed it about 0.64 of that lag ago. Both readings are already in hand. So: cap = 1.2 x Little Falls x max(1, EF-implied then for Great Falls / EF-implied then for Little Falls). The ratio cancels the bias of the Edwards Ferry law. Assumes: the lag and the 64/36 split, a working Edwards Ferry gauge (in the long record about 7% of hours lack an Edwards Ferry or creek reading; ice is a further risk), and small creek inflow between Edwards Ferry and the falls. Model-free first look (ef_ratio_results.txt): truth above the cap 0.91% of hours instead of 1.47%; looser than today on 32% of hours, but on those the truth was really above 1.2 x Little Falls only 3.3% of the time. Must be tested with the model: how often does the looser cap let a model overshoot through?
**B. A gauge-based estimate as the anchor, with a two-sided band.** The same ratio gives a plain estimate: Great Falls now = Little Falls now x the Edwards Ferry ratio. On Little Falls rising hours (9,101 hours, all years) its median miss is 2.5% against 6.0% for Little Falls now (means 5.5% and 8.6%). For scale only: the app's own mean miss on the clock build's rising group (4,397 hours, 2020 to 2026, not the same hours) was 10.7%. The shown number could be held within, say, 15% of this anchor on either side, which would also catch creek-fed overshoots. Assumes the same as A, plus that its advantage survives out of sample (in-sample lag; built-in advantage of a Little Falls truth).
**C. Take the below-falls creek water off the anchor.** Cap = 1.2 x (Little Falls minus Difficult Run). Assumes the creek look's floor case; only one creek is gauged, so it fixes part of the loose side and nothing on the steep-front side. Smallest change, smallest gain.

### The single next step
A pre-registered replay of **A**, with **B** scored alongside, on the existing replay (which holds the model's number before the cap, hour by hour, 2012 to 2026): lag fitted on 2012 to 2019 only, tested on 2020 to 2026, on the measured clock, against both Little Falls later and the flow at the falls (creek look floor case), with rising hours, steep-front hours (premise failed) and creek-fed rises reported apart. Tonight's rise added as description once it has passed. No change to the card unless the owner says so after that.

### What would change my mind
- If the replay shows A lets more overshoots through than it rescues, keep today's cap.
- If B's advantage disappears out of sample, or Edwards Ferry proves unreliable in winter, A and B fall.
- If a direct measure of the last stretch shows the travel from Great Falls to Little Falls is much longer than the split by distance (4 to 6 h at 12,000 cfs rather than 2.5), the premise fails far more often and the case for A becomes urgent.
- If tonight's later readings show that Little Falls never went above 1.2 x its own earlier readings (check 2 fails), the steep-front problem is smaller than the record suggests on this kind of rise.

## What I could not check
- The true flow at Great Falls, at any hour.
- The split of travel time between Edwards Ferry, Great Falls and Little Falls (assumed by distance), and the lag above 12,000 cfs (4 rises).
- The card the owner saw at 20:50 UTC, and the app's runs between 13:01 and 20:01 UTC and after 20:01 (not in the export; I did not query the database).
- Ice and Edwards Ferry gaps in my long-record tests (no hours removed for them).
- Anything with the app's model in the long record: every long-record number here is model-free.
- Nobody has re-run or audited any of my numbers.

## Appendix: method, files, and the source of every number

Clock read from the shell for every time written here (memo started 21:06 UTC; pre-registered check written 21:10 UTC).

**Scripts** (Python standard library, run with `python3 -I`, in `scripts/`):
- `hourly_from_usgs.py data/raw data/hourly_usgs_P8D.csv`: hourly table of today's readings.
- `today_table.py data/raw data/today_table.csv`: the hour-by-hour table, from the 15-minute readings and the newest follow-up file.
- `long_record.py <v39 csv> .` -> `long_record_results.txt`: fixed-hour premise counts, signals, simple ceilings.
- `analogs.py <v39 csv> analogs_results.txt`: Edwards Ferry rating by year; 22 analog rises.
- `long_record_clock.py <v39 csv> long_record_clock_results.txt`: premise on the measured clock.
- `ef_ratio.py <v39 csv> ef_ratio_results.txt`: alternatives A and B, model-free.
- `PREREGISTERED_CHECK.md`: what I expected before the evening readings came in.
- `data/raw/README.md`: how each raw file was fetched.

**Numbers and their sources**
- Cap code, 120%, v28.0 origin and the 110% comparison: read from netlify/functions/shared/model.js, src/model/constants.js, src/assets/tech-appendix.md section 5.6.
- 20:01 UTC run (20,541; 4,062; 14,880; 12,400; 16,772; 22,991; scored 22:57): read from data/raw/app_sync_gf_20261128T2102Z.json (the app's public payload, fetched 21:02 UTC).
- Learned correction bin 12,000 to 25,000 cfs, rising: 4,062 cfs from 11 observations: same file.
- Today's readings (Little Falls, Edwards Ferry, Point of Rocks, upstream gauges): read from USGS, provisional, files in data/raw/.
- Everything in the Part 1 long-record table, the analogs and Part 3's A and B: computed by me today, first look, not checked.
- Cap study, evidence sheet, clock study, clock build and creek look figures quoted in Part 2 (19% vs 1%, one in five, one in twelve, 25% vs 43%, 51 to 76%, 10.7%, lag fit 273 x Q^-0.394, 4 rises above 12,000 cfs): read from those reports, which passed their own audits.
