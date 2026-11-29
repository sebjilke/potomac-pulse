# Plan audit, version 3: the cap that also reads Edwards Ferry (CEF) and the Edwards Ferry estimate (YE)

2026-11-29. Independent audit of `PLAN.md` version 3, the parts marked "new in 3" and sections 17 to 20, and whether they weaken what version 2 settled (sections 14 and 16). Read-only. Nothing was compared with a yardstick. I counted hours only: the size of groups 12 and 13, the bands of R5b, the fallback hours and the stage range, with a rough reader of my own (integer-hour placement at +22.5 minutes, early lag, hold at 12,050 cfs, default law only, hard-flagged and old-reading hours removed, before the yardstick-present rule). Those counts are approximate and are not a result. The only figures about performance below are quoted from `MEMO.md`, `CHECK.md` and earlier reports.

Abbreviations: CF = `analysis/cap_first_principles_2026-11-28/`, CS = `analysis/clock_study_2026-11-27/`, CB = `analysis/clock_build_2026-11-27/`, CK = `analysis/creek_look_2026-11-27/`.

## 1. Verdict

**Ready after changes.** No blocker. Six major findings and twelve minor ones. The new part is built on sound lines: the two numbers use only readings in hand at the hour, the new groups 12 and 13 are fixed at the hour, the forced directions of CEF are named, and the consequences stop short of a build. But four things need fixing before the specification is written. (1) Reading R6 on "badly off" alone hides the most common way CEF can do harm (raising a number that was already too high), so it leans toward CEF. (2) R7 (b) compares YE with "Little Falls now", which does not aim ahead at all, so it cannot tell "Edwards Ferry adds" from "any forecast of Little Falls later beats Little Falls now". The fair rival is "Little Falls now plus its rise" (Y1). (3) "Only the lag is out of sample" overstates even that: between 1,400 and 12,050 cfs the early lag is within 5% of the all-years lag, and above that the two differ only because of the hold, a choice. The owner should hear "this is in effect in sample". (4) Reading the log rows of 28 to 29 November spends what may be the only large rise of the later check, for every candidate, not only for the Edwards Ferry rule. The owner has to decide that knowingly. The rest are forks and wording that a specification writer would otherwise settle alone.

## 2. Findings (most serious first)

### 1. MAJOR. R6 on "badly off" alone leans toward CEF.

**What is wrong.** On group 12 the shown number P is exactly 1.2 x L and CEF lies between 1.2 x L and the model's own number. "Badly off" counts only hours that cross the 15% line. P is already badly high whenever the yardstick is at or below about 1.04 x L (1.2 / 1.15). On those hours CEF can raise the number further, from +20% to +50%, and R6 counts nothing, because P was badly off already. A rescue, in turn, needs the yardstick at about 1.41 x L or more (P at least 15% low). The first look says the river was above 1.2 x L on only 3.3% of the hours where its cap was looser (CF `ef_ratio_results.txt`, 1,297 of 39,416), so the hidden harm (river near L, P already high) is the frequent case and the hidden benefit (river far above 1.41 x L, CEF still short) the rare one. The measure is not neutral here. The difference in absolute error is "reported beside it without a label", so the harm is seen but not read.

**Why it matters.** "Rescues more than it lets through" can come out on hours where CEF makes the number worse on average. Under section 11 that makes CEF "the leading candidate".

**Change.** Give R6 two conditions, as R4 has: "rescues more than it lets through" needs the badly-off interval wholly below zero in all twelve cells AND the paired difference in absolute error on group 12 with its upper end below zero (or below a margin fixed now, for example +0.10 points as in R4) in all twelve cells. Add the same caveat to expected outcome 7. Report in the R6 table the count of group-12 hours on which P was already badly high, so the hidden part is visible.

### 2. MAJOR. R7 (b) cannot isolate what Edwards Ferry adds; the fair rival is Y1.

**What is wrong.** YE is aimed at `t + 0.36 x lag`, which is the central yardstick moment within about 5% (the yardstick clock is `0.36 x` the all-years lag, `CS/ANALYSIS_SPEC.md` section 12; FACTS line 195, `98.2 x Qc^-0.3935`). Y0 is aimed at the time of the reading, about an hour in the past. So YE against Y0 mixes two things: "aims at the right moment" and "uses the upstream gauge". On rising water any number aimed ahead beats Y0 against "Little Falls later". Y1 is also built on Little Falls only and is also aimed at the yardstick moment (`clock + a`). YE against Y1 is the like-for-like test: two forecasts of the same moment, one from Little Falls' own rise, one from Edwards Ferry. Also, whatever R7 (b) shows, it is a statement about forecasting Little Falls a few hours ahead, not about Great Falls now.

**Why it matters.** "Edwards Ferry adds" is close to foregone against Y0 (first look: median 2.5% against 6.0%, mean 5.5% against 8.6%, rising hours, all years; it held at shorter and longer clocks, `CHECK.md` section 3). The owner would hear "the upstream gauge contributes" from a comparison that would pass for most forward-aimed numbers.

**Change.** Add R7 (c): YE against Y1, read like R7 (b), on the same hours and cells; make (c) the reading for "Edwards Ferry adds" and keep (b) as the reading for "beats Little Falls now". Add to section 8: R7 (b) "largely known and partly forced by aim". Add to section 12: R7 may not be told as "Edwards Ferry improves the estimate of Great Falls"; it is about Little Falls later. The cost is small: 2 groups x 6 cells x 2 measures for the reading.

### 3. MAJOR. "Only the lag is out of sample" has almost no content; tell the owner so.

**What is wrong.** From the two coefficient pairs of `CS/py/fits.csv` the early lag divided by the all-years lag is 0.96 at 1,400 cfs, 0.99 at 3,000, 1.01 at 6,000, 1.04 at 10,000, 1.04 at 12,050, and 1.27 at 20,000 (where it is held). So below 12,050 cfs the two lags agree within 5%; the check shows YE keeps its lead under a lag 20% shorter or 25% longer (`CHECK.md` section 3). Above 12,050 cfs the difference comes from the hold, which is a choice made now, not from what the early data say. The early fit itself has 13 points, of which 7 are small low-water bumps and only 3 lie above 6,000 cfs (7,835, 11,700 and 12,050 cfs; `CS/py/unit_lags.csv` and `units.csv`, LOW_P, status ok, g60, clean). The form of the rule, the 64/36 split and the yardstick's clock were all set with the whole record in view.

**Why it matters.** Section 0 point 6 says "the later years test it on rises it has not seen". The owner, who reads plain English, will take the later-years rows as an out-of-sample result. They are not, in any useful sense.

**Change.** Rewrite section 0 point 6 to: "The new numbers are in effect in sample. Their lag was fitted on the rises before 2020, but between 1,400 and 12,050 cfs it differs from the all-years lag by less than 5%, and above that only because we hold it. The later years therefore test neither the idea nor, in practice, the lag. The only test is the check on new rises." Then drop YE_all and CEF_all (finding 12).

### 4. MAJOR. Section 18 spends the rise of 28 to 29 November for the later check of every candidate.

**What is wrong.** Section 0 point 1 says the only real test is the later check on rises after 2026-11-09 from the app's own log, and that the 180 days hold about three rises and about one large one. Section 18 reads the log of the 28 to 29 November rise and shows P, N, Y0, Y1, C125 and F0 against both yardsticks. Once N and L are on the table, C125 and F0 can be worked out by hand, so the rise is spent for those candidates too, and for Y1. Section 18 says only that the Edwards Ferry rule can never count this rise. (The rise of 26 to 27 November is already spent: the creek look read its rows.)

**Why it matters.** It may remove the one large rise the later check would have had, for all candidates. The owner is asked only "ok to read about 40 rows?", which does not show this cost.

**Change.** State in section 18 and in the question of section 13: "Reading this rise now means it cannot count in the later check of any candidate (C125, F0, Y1, CEF). The later check then starts from rises after 2026-11-30, or excludes 26 to 30 November." Let the owner choose between (a) the full table as planned, with that cost, and (b) no section 18 at all until the later check's own plan exists, which can then include the rise as its first case. My recommendation is (a) only if the owner wants to see the evening he observed; it is description and cannot change any reading.

### 5. MAJOR. R6's "lets through more" in any one cell closes CEF, and the short clock tilts against any looser number.

**What is wrong.** CEF is never below P. At the short clock (0.30 x the central clock, about 0.6 to 1.7 hours) Little Falls later is closest to Little Falls now, so on group 12 any number above 1.2 x L is at its weakest there; the short end itself is "a floor set by judgment" (`CS/REPORT.md` line 67). Expected outcome 7 already predicts CEF is "not nearer at the short clock against yardstick 2". With "any cell" for the harm label, one adverse cell at a judgment clock closes CEF "in this form" (section 11), while the benefit label needs all twelve. R1 has the same asymmetry, but its consequence ("the lead is closed") was set by version 2; R6's consequence is stronger, because it ends the very proposal the owner said yes to.

**Why it matters.** The outcome could be decided by the clock range rather than by Edwards Ferry.

**Change.** Keep the "all twelve" bar for "rescues more". For "lets through more", require the whole interval above zero at the central clock in both periods against yardstick 2 (and name any other cells where it holds); "above zero only at an end of the clock" reads "unclear, harm at the [named] end". Section 11 then keeps "closed in this form" for the central-clock case only.

### 6. MAJOR. "The app's law" is a fork: the rule is not in the file named, and it has a stage range.

**What is wrong.** Lines 90 to 105 of `netlify/functions/shared/model.js` hold only the constants. The choice of law is in `netlify/functions/scheduled-update.js` lines 1041 to 1045 (and 1289 to 1292) and `src/estimation/edwards-ferry.js` lines 140 to 151: the law applies only when the stage lies within 2.5 to 20.0 ft (`EF_MODEL.minStage`, `maxStage`), the cold law when the water temperature is known and at or below 10 C, the default when it is unknown; and the flow must lie between 500 and 500,000 cfs. The plan's fallback is "missing or not above zero". Which temperature (the replay's `tempC`, the hourly file's `water_temp_c`, and at which time: `t`, or each stage's own time) is not said. In the hourly file the Edwards Ferry stage is above 20 ft on 105 hours and below 2.5 ft on 11 (my count). These are few, but above 20 ft is exactly the large floods.

**Why it matters.** Two analysts can choose differently and fail to match; the stage-range choice also changes YE at the largest rises.

**Change.** Fix in the plan: k from the replay's `tempC` of the hour (the temperature the app had), default when blank; the fallback `ρ = 1` also when either stage lies outside 2.5 to 20.0 ft, as the app would not use it. These are the app's own constants, so nothing is tuned. Cite `scheduled-update.js:1041-1045` as the source.

### 7. MINOR. Stopping check (d) checks the reader of the first look, not the study's own ρ.

**What is wrong.** Check (d) is well defined only if the specification copies the first look's exact choices (`CF/scripts/ef_ratio.py`): lag `273 x max(q, 1000)^-0.394` (rounded coefficients, lower limit 1,000, no upper limit); Little Falls at `t - 0.5` and the "truth" at `t + 0.36 x lag`, both read from integer-hour stamps with no placement offset and linear only between two present neighbours; Edwards Ferry at `t - 0.64 x lag` and `t - lag`; values at or below zero missing; cold law on `water_temp_c` of hour `t`; "looser" as above `1.2 x L x 1.0001`; "above" strict. With those, the counts reproduce (two scripts already agree, `CHECK.md` section 3). But a pass says only that the analyst reads the columns the same way. It does not test what the study computes: `S2` at `t - a - lag`, the early lag and its hold, the replay's L and age, the +22.5 minute placement, the fallback.

**Change.** List the first look's choices above in the specification. Add check (e): the specification works out ρ, YE and CEF by hand for at least six named hours (one each: L below 1,400; L above 12,050; a cold hour; a fallback hour; an hour with one Edwards Ferry neighbour missing; a capped hour with ρ above 1), and both analysts must match them. Add identity checks that stop the run: CEF equals P on every hour outside group 12; YE equals Y0 on every fallback hour; CEF is never below P.

### 8. MINOR. Group 14 and expected outcome 9 leave forks.

**What is wrong.** Group 14 is picked on the yardstick, so it is a different set for each yardstick and clock (six sets per period); the plan does not say which one outcome 9 is read on. Section 5 gives "the share on which CEF is still below the yardstick" without its denominator (all of group 14, or group 14 within group 12); outcome 9 says "of those" (within group 12). Also the second half of outcome 9 is largely known: CEF is never above the first look's cap C3, and C3 was still below the "truth" on 61.5% of the hours where the premise failed (`ef_ratio_results.txt`), so CEF below the yardstick on more than half is close to forced.

**Change.** Fix group 14 per yardstick and clock, both periods, and say outcome 9 is judged at the central clock against each yardstick. Denominator: group 14 within group 12. Mark the second half of outcome 9 "largely known" in section 8.

### 9. MINOR. Expected outcomes 7 and 8 are not yet checkable.

**What is wrong.** Outcome 7: "CEF is nearer than P at the long clock and against yardstick 1" does not say by which measure or bar. Outcome 8: "rises from band to band" does not say in how many cells (two yardsticks, two periods, three clocks), whether strictly, or what happens to a band with few hours.

**Change.** Outcome 7: "nearer" means the paired difference in badly off has its whole interval below zero, in the long-clock cells against yardstick 1 in both periods; "not at the short clock against yardstick 2" means the interval is not wholly below zero there. Outcome 8: strictly rising share over the five bands, in every cell where every band has at least 100 hours, central clock, both yardsticks and both periods; "below one half" in the same cells. (My rough count gives about 200 to 750 capped hours per band and period, so the 100-hour floor is met.)

### 10. MINOR. Fallback hours dilute R7 and are twice as many in the later years.

**What is wrong.** On fallback hours YE equals Y0, so R7 (a) partly repeats R2's Y0 result and R7 (b) adds exact zeros. My rough count: about 1,360 fallback hours in 2012 to 2019 and about 2,430 in 2020 to 2026 (2.3% and 4.1% of the hours). Edwards Ferry is missing on 777 and 1,866 hourly rows.

**Change.** Read R7 on the hours with a valid ρ; show the all-hours version beside it. State the fallback count per period and group in the specification, as section 2 already promises.

### 11. MINOR. Section 8 pairs figures that are not comparable.

**What is wrong.** "Mean miss 5.5% on rising hours against 10.7% for the app on other hours": the 5.5% is the first look (all years, model-free, 30-minute reading, its own truth time); the 10.7% is the relearned app (P_NEW, "inside the new run") on the clock build's 4,397 rising hours of the test years (`CB/REPORT.md` lines 58 to 66). It is neither today's app nor the same hours. The like-for-like figure the first look gives is Little Falls now at 8.6% on the same hours.

**Change.** Write: "first look, all years, same hours: YE 5.5% against Little Falls now 8.6% (mean); for scale only, the relearned app on other hours of the test years: 10.7%".

### 12. MINOR. YE_all and CEF_all can be dropped.

**What is wrong.** Below 12,050 cfs they differ from YE and CEF by less than 5% in the lag (finding 3); above it they differ only by hold against extrapolation. They are also not the first look's numbers (that used `273 x max(q, 1000)^-0.394` with no upper limit and the reading at `t - 0.5`), so they do not link to the first look either. They add 4 x 17 x 12 cells.

**Change.** Drop both. If a view of the hold is wanted, give one description row: YE with the early law run on to 20,000 cfs, on group 7's bands at and above 12,000 cfs only.

### 13. MINOR. "Taking the ratio cancels the level error of the law" overstates.

**What is wrong.** The ratio cancels a constant factor of the law (126 or 160). It does not cancel an error in the shape: a law with no stage offset, used as `(S1 / S2)^k`, gives a different ratio from a rating of the form `a x (S - e)^b`. A shift of the gauge datum also does not cancel.

**Change.** Write "cancels the constant factor of the law, not an error in its shape".

### 14. MINOR. "13 rises" and "the lag the fresh look used".

**What is wrong.** The 13 points of the early fit are 6 rises of the rise list and 7 low-water bumps found in the hourly record, 3 of them above 6,000 cfs. The fresh look used the rounded `273 x Q^-0.394` with a lower limit of 1,000 cfs and no upper limit, not the row `LOW_P, all` held within 1,400 and 20,000.

**Change.** Section 0 point 7 and section 2: "13 rises (6 storm rises and 7 small low-water rises; 3 above 6,000 cfs)". Section 2, all-years lag: "the fresh look used this fit rounded, with other limits".

### 15. MINOR. Section 18 needs its reading rules fixed.

**What is wrong.** The event part does not say how the yardsticks and the Edwards Ferry stages are read from raw 5 or 15 minute readings (the creek look's `E(S, x)`: linear, no gap over 60 minutes bridged, no extrapolation, `CK/ANALYSIS_SPEC.md` 116 to 122, FACTS line 215), that the estimate time is the run's `tick` time and the age is `tick - lf_qT`, nor where k comes from (the log's temperature; November water is near the 10 C line). The window ends at 2026-11-30 00:00 UTC; whether the crest and some falling hours are inside is not known now. On falling water ρ is below 1, so CEF equals P and YE lies below Y0: those hours belong in a fair picture.

**Change.** Fix the creek look's event rule for every gauge, the tick time, the log's temperature. Fix the window end so it surely covers the crest and at least 12 falling hours: I suggest 2026-11-30 12:00 UTC, with the fetch not before 2026-11-30 20:00 UTC. Mark in the table each row whose yardstick had already been seen by `CHECK.md` (to about 23:30 UTC on 28 November).

### 16. MINOR. Version 2's ruling 18 is changed but not listed.

**What is wrong.** Ruling 18 took the November event out of the study, and version 2 said "nothing is fetched". Version 3 adds an event and a fetch. Section 17 says "No rule of version 2 is altered".

**Change.** List it in section 17: "Ruling 18 is reversed for the rise of 28 to 29 November (description only), on the memo's proposed step". Also say that R4 now has three candidates (an addition to a version 2 rule).

### 17. MINOR. ρ without an upper bound: count the wild hours.

**What is wrong.** CEF is bounded by the model's number, YE is not. My rough count: ρ above 2 on about 22 and 14 hours, above 1.5 on about 96 and 84 hours (earlier and later years). Some of these may be faulty stage readings; YE's mean absolute error can move on a few such hours.

**Change.** No bound (no new constant). With the stage range of finding 6 in place, report the count of hours with ρ above 1.5 and above 2 per period, and one description row of YE without them. No reading uses that row.

### 18. MINOR. Wording the owner could misread.

- Section 0 point 5: "Two things take part of it out: the comparison against Little Falls now ..." The comparison against Little Falls now does not take the aim advantage out (finding 2). Say: "the comparison against Little Falls now plus its rise, and the long and short clocks".
- Section 11: "Edwards Ferry adds" should read "Edwards Ferry adds to a forecast of Little Falls a few hours ahead".
- Section 0 point 7: "up to 27% longer at 20,000 cfs" is right, but say what it means: above 12,050 cfs the new numbers look up to about half an hour further ahead (0.1 h at 12,050 cfs, 0.55 h at 20,000) than the yardstick's central clock.
- "Both stages are at least 4.5 hours old" is true only with the hold; with the all-years lag at 20,000 cfs it is about 3.5 hours. Still in hand, but say "with the early lag".

## 3. The nine open points of section 19

1. **Hold at 12,050 cfs, or run to 20,000?** Hold. It is the project's convention (the measured clock is held at its fit limits), and it is the honest "rule as written at the end of 2019": nobody then had a lag above 12,050 cfs, and the early fit has only 3 points above 6,000 cfs. Do not choose by the later years' lag points (one of them, 20,000 cfs, has a lag of 7.0 hours, which happens to agree with the hold; that is data of the test period and must not decide). The hold makes the new numbers aim a little further ahead above 12,050 cfs (finding 18); say so and report group 7's high bands apart. No second variant in the readings.
2. **`S2` at `t - a - lag`?** Right. The reading held is from `t - a`, so its water passed Edwards Ferry one lag before that. The first look's `t - lag` with a 30-minute reading was off by half an hour; with the replay's hour-old reading it would be off by an hour and make ρ too small on a rise. The lag itself is taken at L, which is the flow of that water; consistent. Hours with a blank age need a rule (fallback, or out of the set as for Y1); fix it in the specification.
3. **Upper bound, ice?** No bound on ρ (it would be a new constant; CEF is already bounded by the model's number). Use the app's own stage range 2.5 to 20.0 ft as part of the fallback (finding 6). Report the hours with ρ above 1.5 and 2 (finding 17). Ice: no removal in any reading (the plan says none is removed, keep that), but one description count: group 12 and 13 hours on which the app's own ice rule would call ice plausible (`ICE_CHECK`: water at or below 5 C, or November to March when unknown; `model.js:150`), per period.
4. **Group 12 and "badly off"?** Group 12 is the right place: it is exactly where CEF differs from P, and it is fixed at the hour (about 1,850 and 1,980 hours by my rough count, well above the 100-hour gate; about 78 to 87% of the capped hours). "Badly off" alone leans toward CEF (finding 1); add the absolute-error condition. The bars are not even-handed: "any cell" for harm against "all twelve" for benefit, with a judgment short clock that tilts against any looser number (finding 5). Fix both as recommended. Also show group 12 split by Little Falls rising and not.
5. **Is R7 (b) enough?** No. Add YE against Y1 (finding 2): both use Little Falls only for their level and both aim at the yardstick moment, so the comparison isolates the upstream gauge. The long and short clocks are the other lever, already in. Nothing on this record can take out the shared advantage of scoring on Little Falls; the creek-heavy group 6 and yardstick 2 take out part of it.
6. **Three candidates under R4?** Acceptable. The rule of all twelve cells is strict, the candidates are correlated (CEF and C125 both loosen on capped hours), and "qualifies" only means "a candidate for the check on new rises". Report "k of 3 qualified" and never rank them. Note that R4's all-hours margin is weak for any rule that acts on about 3% of hours; for CEF the condition added to R6 (finding 1) covers that.
7. **All-years clock against early lag?** It does not leak performance: the yardstick's clock is the same for every number and was not chosen for YE. But it means YE aims at the yardstick moment in both periods, and since the two lags agree within 5% below 12,050 cfs, the later years test almost nothing about the lag (finding 3). That is a wording matter, not a design flaw. No change in the design; change section 0.
8. **The event window; add 26 to 27 November?** The start (28 November 12:00 UTC) is fair: it is before the steep part and matches the memo's table, so nothing is picked by its result. The first part, to about 23:30 UTC, has already been scored for the cap and the first look's ratio by `CHECK.md`; mark those rows. The end should be later so the crest and falling hours are in (finding 15). Yes, add the creek-fed rise of 26 to 27 November in the same table, with a window fixed now (I suggest 2026-11-26 12:00 UTC to 2026-11-27 18:00 UTC, the creek look's runs), because it is the case the Edwards Ferry numbers are known to get wrong (`CHECK.md` section 3: 51% low at 17:00 on 26 November, 7 to 20% high on the morning of 27 November). Showing only the evening the owner saw would be one-sided. Its log rows were already read by the creek look (`CK/data/tick_log_event.csv`, 64 runs, 25 November 12:01 to 28 November 03:01 UTC), so no new reserved rows; the USGS fetch must then start on 2026-11-25 to give the Edwards Ferry stages up to 16 hours back.
9. **Does version 3 undo a ruling of section 14 or a note of section 16?** Not a rule of section 7, and note 1 is applied to the new groups. But: (a) ruling 18 (no event, nothing fetched) is reversed without being listed (finding 16); (b) section 0 point 1, "the only real test is the later log check", is weakened by section 18, which spends a rise of that check for all candidates (finding 4); (c) ruling 2 (forced and known items marked) is incomplete for the new parts: R7 (b) is partly forced by aim, the second half of outcome 9 is largely known (findings 2 and 8); (d) ruling 5 (the clocks favour the rule) now applies more strongly to YE than to Y1, which section 0 point 5 says but section 8 does not carry into R7. Nothing else.

## 4. Factual claims checked

| Claim (plan section) | Ruling | Source |
|---|---|---|
| Row `LOW_P, pre2020`: 13 rises, 1,400 to 12,050 cfs, A = 5.268869, B = -0.352907 (2) | right; but 7 of the 13 are low-water bumps, 3 above 6,000 cfs | `CS/py/fits.csv`; `unit_lags.csv`, `units.csv` |
| The R file is identical (2) | right | `cmp CS/py/fits.csv CS/r/fits.csv` |
| exp(A) about 194.2 (2) | right (194.2) | arithmetic |
| Row `LOW_P, all`: 31 rises, A = 5.608510, B = -0.393546, about 272.7 (2) | right (272.7) | `CS/py/fits.csv` |
| Lag 15.1 h at 1,400, 11.5 at 3,000, 9.0 at 6,000, 7.5 at 10,000, 7.05 from 12,050 (2) | right (15.06, 11.51, 9.01, 7.53, 7.05) | arithmetic |
| "Up to 27% longer at 20,000 cfs" than the all-years fit (0) | right (7.05 against 5.53 h, ratio 1.27) | arithmetic |
| "Both stages at least 4.5 hours old" (3) | right with the hold (0.64 x 7.05 = 4.51 h); about 3.5 h for the all-years lag at 20,000 cfs | arithmetic |
| "This is the lag the fresh look used and the one behind the measured clock" (2) | partly wrong: behind the clock yes (98.2 = 0.36 x 272.7, held 1,400 to 20,000); the fresh look used 273 x max(q, 1000)^-0.394, rounded, no upper limit | `CF/scripts/ef_ratio.py`; FACTS line 195; `CS/ANALYSIS_SPEC.md` section 12 |
| The split 0.64 and 0.36 is the clock study's split by distance, an assumption (2) | right | `CS/REPORT.md` lines 9, 18, 67 |
| The app's two laws 126 x s^2.46 and 160 x s^2.36 in cold water (2) | right, but the choice rule (and a 2.5 to 20 ft range) is in `scheduled-update.js:1041-1045`, not `model.js` 90 to 105 | code |
| Check (d) counts 124,456; 1,833; 1,127; 39,416; 1,297 (8) | right | `CF/ef_ratio_results.txt` |
| "Two independent scripts already agree on these counts" (8) | right | `CHECK.md` section 3 ("Reproduces ef_ratio_results.txt exactly") |
| "The cap study bounded its looser rules at 2.0 x L" (19) | right (LF3, LF6, MR and UP all use `min(2.0 x L, ...)`) | FACTS lines 130 to 132 |
| First look, rising hours, median 2.5% against 6.0% (8) | right (n 9,101) | `ef_ratio_results.txt`; `CHECK.md` |
| "Still ahead at a shorter and a longer clock" (8) | right (18% clock 2.4 against 3.9; 45% clock 3.1 against 7.0; 72% clock 5.6 against 9.5) | `CHECK.md` section 3 |
| First look mean miss 5.5% on rising hours (8) | right | `ef_ratio_results.txt` |
| "Against 10.7% for the app" (8) | right number, wrong label: it is the relearned app (P_NEW) on the clock build's test-year rising hours | `CB/REPORT.md` lines 58 to 66 |
| "The check found that the Edwards Ferry estimate carried the same creek water on 26 November" (0) | right | `CHECK.md` section 3 |
| "Fitted on the rises before 2020" (0, 2) | right (period by window start before 2020-01-01) | `CS/ANALYSIS_SPEC.md` 2.1 |
| Count of cells about 3,100 and intervals about 6,100 (6) | right (15 x 17 x 12 = 3,060; 15 comparisons x 17 x 12 x 2 = 6,120) | arithmetic |
| CEF is never below P (8) | right by its formula | section 3 |

## 5. What I could not check

- Any performance of YE or CEF with the model on this record; by the rules of this audit I computed none.
- The exact group counts: mine are rough (my own reader, default law only, before the yardstick-present rule and the hard-flag details of the specification). They are good enough to say the 100-hour gates are met, not to serve as the specification's expected counts.
- When the rise of 28 to 29 November crested, and so whether the planned window holds its falling limb.
- Whether the 64/36 split is right; whether the Edwards Ferry stage was iced or faulty on any given hour; whether the gauge datum changed during the record.
- Whether the specification of version 1.0 (its 19 open points, section 20 step 4) conflicts with any of this; I did not read it.
