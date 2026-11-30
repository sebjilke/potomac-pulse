# Plan (version 4): the simple rule built on Little Falls, the cap, and a cap that also reads Edwards Ferry, judged against two yardsticks

2026-11-29. Analysis only. Nothing in the app changes, and no result of this study leads to a build. Version 2 (`PLAN_v2.md`) had the owner's yes on 2026-11-28 (section 16). **Version 3 adds two numbers on the owner's word of 2026-11-29: a cap that also reads Edwards Ferry, and the plain Edwards Ferry estimate scored beside it** (alternatives A and B of the fresh look, `analysis/cap_first_principles_2026-11-28/MEMO.md`, checked independently in `CHECK.md` of that folder). Everything of version 2 stays. What is new is marked **(new in 3)** and listed in section 17. **Version 4 (this file) is version 3 after its independent audit** (`PLAN_AUDIT_v3.md`: ready after changes; no blocker, 6 major and 12 minor findings; all accepted, rulings in section 21; the audited text is kept as `PLAN_v3.md`). The owner said ok to version 3 on 2026-11-29 (section 22), before the audit was back. The changes the audit made to rules he had agreed to, and one decision the audit showed to be his, are listed there. **No analyst starts before the specification review has passed and the owner has seen those changes.**

The owner's words. 2026-11-28: "2. go ahead and study it" (the rule "Little Falls now plus its rise of the last three hours", against both yardsticks), and on the cap: "I still wanna adjust the 120% cap. lay out my oprtions and the evidence so far. I feel it supresses a unvioased estimate of GF". 2026-11-28, about 3:55 pm Eastern, with Edwards Ferry at 18,707 cfs beside a card held at 14,880 by the cap: "Your way of exmining the problem is not leading to resutls. wE need otg e tback tot he starting point. span ioff an entirely new agent to think whetehr the cap really makes sens ein its current form." 2026-11-29, about 11:57 am Eastern, asked "yes or no to a replay of a cap that also reads Edwards Ferry, folded into the study on hold": **"yes, go ahead"**.

Words used here: a **yardstick** is what a number is measured against. Neither yardstick is the real flow at Great Falls; there is no gauge there. A **lower limit** is a rule that keeps the shown number from going below some value (the word "floor" is avoided; it already means two other things in this project). The **lag** is the time water takes from Edwards Ferry to Little Falls; the **clock** is the time from Great Falls to Little Falls.

## 0. What the owner should know first

1. **This is description, not a test.** The rule's numbers against Little Falls are known for every year of the record, and so are the app's against both yardsticks. Both periods are therefore read by the same rule, and a reading counts only if it holds in both. **The only real test is a later check on rises after 2026-11-09 from the app's own log.** By the record's average (86 rises and 21 large rises in about 14 years) the 180 days the log is kept hold about three rises of any size and about one large one. It could be none.
2. **Both yardsticks are built on Little Falls.** A rule that reads Little Falls now is scored on the same gauge a few hours later. Part of that is real skill (a river changes slowly over 2 to 6 hours), part is a built-in advantage. This study takes the measured creek water out of the advantage and cannot take out the rest.
3. **The clocks favour the rule.** The rule carries its rise forward over the measured clock, which is the very moment the main yardstick is read. Today's app learned its corrections against its own, longer clock. So part of any lead of the rule is this mismatch. The app as relearned on the measured clock is shown beside it as a bracket (section 3).
4. **The replay's Little Falls reading is about an hour old; the live job's is 10 to 70 minutes.** That is unkind to the rule.
5. **(new in 3) The Edwards Ferry estimate is built to forecast the main yardstick.** It says: one travel time from now Little Falls will read what it reads now, times the change Edwards Ferry has already shown. Yardstick 1 at the central clock is that very moment. So it starts with a larger built-in advantage than "Little Falls now". Two things take part of it out: the comparison against "Little Falls now plus its rise" (which also aims at that moment and uses Little Falls only), and the long and short clocks.
6. **(new in 3; rewritten after the audit) The new numbers are in effect in sample.** Their lag was fitted on the rises before 2020, but between 1,400 and 12,050 cfs it differs from the all-years lag by less than 5%, and above that only because we hold it. The form of the rule, the 64 to 36 split and the yardstick's clock were all set with the whole record in view, and the rule was proposed on 2026-11-28 with that evening's rise in front of its author. The later years therefore test neither the idea nor, in practice, the lag. The only test is the check on new rises.
7. **(new in 3) The early lag rests on 13 rises and reaches only 12,050 cfs.** Six are storm rises and seven are small low-water rises; only three lie above 6,000 cfs. Above 12,050 cfs the lag is held at its last value (7.05 hours), which is up to 27% longer than the all-years fit gives at 20,000 cfs. In plain terms: above 12,050 cfs the new numbers look a little further ahead than the yardstick's central clock (0.1 hours at 12,050 cfs, about half an hour at 20,000). The steep fronts the owner cares about are large rises, where the lag is least measured.
8. **(new in 3) A cap that reads Edwards Ferry can only show today's number or a higher one.** It does nothing where today's cap is too loose (rises fed by creeks below the falls). The check found that the Edwards Ferry estimate carried the same creek water on 26 November.

## 1. The questions

**Part A (approved).**
- A1. On the same hours, against each yardstick: how do the app, "Little Falls now" and "Little Falls now plus its rise" compare, with the too-low and the too-high hours in separate columns?
- A2. How much of the rule's lead against Little Falls is creek water in the yardstick? (A size; its direction is forced, section 8.)
- A3. Where does the upstream model earn its keep? On hours when upstream says the river is rising and Little Falls does not show it yet, is the app closer than the rule?

**Part B (approved, with 125%).**
- B1. **The owner's claim, asked directly:** when the model says more than 120% of Little Falls, is the river later really that high?
- B2. Two candidates against today's cap: the 125% cap, and a lower limit at "Little Falls now" with the cap kept.

**Part C (new in 3; the owner's "yes, go ahead").**
- C1. On the hours where a cap that reads Edwards Ferry would show a different number than today's cap: was the higher number nearer, or did it let the model's overshoot through?
- C2. Does Edwards Ferry add anything to a forecast of Little Falls a few hours ahead? The Edwards Ferry estimate against "Little Falls now plus its rise", against "Little Falls now" and against the app. (A question about Little Falls later, not about Great Falls now.)
- C3. When the cap holds, does the Edwards Ferry ratio sort the hours where the river later was above 120% of Little Falls from those where it was not? (Description.)

## 2. Data (all on disk; nothing is fetched, except for the one event of section 18)

- **Today's app:** `analysis/onset_correction_2026-11-25/replay_L/shadow_L.csv` (the OLD file). Per hour: the number before the cap `u = rawUnc - corrUsed`; the Little Falls reading the run held `L = lfCap`; its age `a`; the shown number; the flow state; the flags. The clock is computed from `lfCap` of this file (it has no `clockQ`; the clock build's check I03 shows the two are equal).
- **The app relearned on the measured clock (bracket only):** `analysis/clock_build_2026-11-27/replay_NEW/shadow_L.csv`.
- **Little Falls at exact times:** `analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`, read by the clock build's rule.
- **Difficult Run, hourly:** `analysis/clock_study_2026-11-27/data/difficult_run_hourly.csv`. No gap is filled.
- **Rises:** the rise list and `units.csv` of the clock build; Difficult Run's share of each rise from the creek look's volume table.
- **Periods:** earlier years 2012-12-01 to 2019-12-31, later years 2020-01-01 to 2026-11-09. A sensitivity row cuts the later years at 2026-06-14, after which the readings are provisional.
- **(new in 3) Edwards Ferry stage, hourly:** column `ef_stage` of the same hourly file as Little Falls, read at exact times by the same rule. No gap is filled.
- **(new in 3) The lag fitted on the rises before 2020:** `analysis/clock_study_2026-11-27/py/fits.csv`, row `LOW_P, pre2020`: 13 rises (6 storm rises and 7 small low-water rises; 3 above 6,000 cfs), 1,400 to 12,050 cfs, `A = 5.268869`, `B = -0.352907` (the R file is identical; audited with that study). `lagE = exp(A + B × ln(Qc))` hours, about 194.2 × Qc^-0.353, where `Qc` is `L` held within 1,400 and 12,050 cfs. That is about 15.1 hours at 1,400 cfs, 11.5 at 3,000, 9.0 at 6,000, 7.5 at 10,000 and 7.05 from 12,050 cfs up (orchestrator's arithmetic from the two coefficients; the specification gives the exact formula). **No fit is made in this study.**
- **(new in 3) The all-years lag** (same file, row `LOW_P, all`: 31 rises, `A = 5.608510`, `B = -0.393546`, about 272.7 × Qc^-0.394, `Qc` within 1,400 and 20,000 cfs) is the one behind the measured clock of the yardsticks. No number of this study uses it. The fresh look used this fit rounded and with other limits (`273 × max(Q, 1000)^-0.394`, no upper limit); only stopping check (d) uses that form.
- **(new in 3) The split:** the water at Great Falls now passed Edwards Ferry 0.64 of the lag ago; the last stretch takes 0.36 of it. This is the clock study's split by distance, an assumption and not a measurement.
- **(new in 3) The app's two Edwards Ferry laws:** flow = 126 × stage^2.46, or 160 × stage^2.36 in cold water. The app's own rule (`netlify/functions/scheduled-update.js` lines 1041 to 1045; constants `EF_MODEL` in `netlify/functions/shared/model.js`): the cold law when the water temperature is known and at or below 10 °C, the default law when it is higher or unknown; and the gauge is used only for a stage from 2.5 to 20.0 ft. The temperature is the replay's `tempC` of the hour, the one the app had.

**One set of hours (audit finding 1 of version 1).** An hour is in the study at a given clock when: it has an estimate in the OLD file; both yardsticks are present and in range at that clock; yardstick 2 is above zero; and the hour is not hard-flagged in the OLD file. Every table of this study uses this set, so "the same hours" holds for both yardsticks. The specification states the expected count of every group before the analysts start. **(new in 3)** A missing Edwards Ferry reading does not take an hour out of the set: the new numbers fall back (section 3), and those hours are counted and also shown apart.

## 3. The numbers compared (per hour; all rounded by `floor(x + 0.5)`)

| Name | What it is | Role |
|---|---|---|
| P | today's app as shown (with the 120% cap) | the reference |
| N | today's app before the cap | Part A and B |
| Y0 | Little Falls now | Part A |
| Y1 | Little Falls now plus its rise, exactly as in the clock build: `L + max(0, ((L - L3) / 3.0) × (clock + a))`. Never below Y0. No cap. | Part A |
| P_NEW | the app relearned on the measured clock, as shown | bracket row only; no reading; "it learned against a yardstick next to the central one" |
| C125 | `min(u, 1.25 × L)` | Part B candidate |
| F0 | `max(P, Y0)`: today's app, never below Little Falls now | Part B candidate |
| C110, C130, C140, F1 = `max(P, Y1)` | | Part B, description only, no reading |
| **YE (new in 3)** | the Edwards Ferry estimate: `L × ρ`. No cap, no lower limit. | Part C |
| **CEF (new in 3)** | the cap that reads Edwards Ferry: `min(u, 1.2 × L × max(1, ρ))` | Part C; third candidate under R4 |
| **YE_run, CEF_run (new in 3)** | the same two with the early law run on above 12,050 cfs (up to 20,000 cfs) instead of held | description only, no reading; shown on the two high-flow groups only (12,000 to 20,000 cfs; 20,000 cfs and above), to show what the hold does |

**The Edwards Ferry ratio ρ (new in 3).** For the hour `t`, with the reading `L` of age `a` hours and `lag = lagE(L)`:
- `S1` = the Edwards Ferry stage at `t - 0.64 × lag` (the water that is at Great Falls now);
- `S2` = the Edwards Ferry stage at `t - a - lag` (the water of the Little Falls reading the run holds);
- `ρ = (S1 / S2)^k`, with `k` the exponent of the app's law for that hour: 2.36 when the replay's `tempC` is known and at or below 10 °C, else 2.46.

With the early lag both stages are at least 4.5 hours old at the hour of the estimate, so both are in hand; nothing from the future is read. Taking the ratio of two readings of one gauge cancels the constant factor of the law, not an error in its shape. **Fallback:** if either stage is missing, or lies outside 2.5 to 20.0 ft (the range in which the app uses the gauge), `ρ = 1`: CEF then equals P and YE equals Y0, which is what the app does today. Those hours are counted per period and group. An hour whose reading has no age is treated as the specification treats it for Y1. ρ has no upper bound (no new constant); the hours with ρ above 1.5 and above 2 are counted per period, and one description row shows YE without them.

No other variant. No constant is tuned. Left out, with reasons in sections 14 and 17: the two-way form of the rule; the cap that follows Little Falls' rise; the fresh look's alternative C (a cap on Little Falls minus Difficult Run); a band around the Edwards Ferry estimate.

## 4. The two yardsticks and the clocks

- **Yardstick 1, Little Falls later:** Little Falls at the exact time `t + c`; `c` is the measured clock (central), with its long end (1.23 × c) and short end (0.30 × c) as two further readings.
- **Yardstick 2, Little Falls later minus the measured creek:** yardstick 1 minus the Difficult Run flow read earlier by its share of the clock (the creek look's "floor" case), at the same three clocks. Only the measured creek is taken off. The creek look's scaled-up cases are refuted and are not used.
- Yardstick 2 is below yardstick 1 on every hour. So against it every number's average is higher, its too-high share higher and its too-low share lower. Only the mean absolute error and "badly off" can go either way.
- **(new in 3)** The yardsticks and their three clocks are unchanged; the measured clock comes from the all-years fit. The new numbers do not move with the yardstick's clock: ρ is computed once per hour with `lagE` and the same YE and CEF are scored at all three clocks.

## 5. Groups of hours (fixed here; all picked on what was known at the hour of the estimate, except where said)

1. All hours.
2. Little Falls rising (the reading at least 10% above the one six hours earlier).
3. Not Little Falls rising.
4. The rising limbs of all rises (kinds `event` and `small` of `units.csv`).
5. The rising limbs of the large rises.
6. **Creek-heavy rises:** the rising limbs of the rises on which Difficult Run made up at least 10% of the volume of the rise (creek look's table), and the rest, side by side.
7. Low water; 12,000 to 20,000 cfs; 20,000 cfs and above.
8. **Upstream says rising, Little Falls not yet (A3):** the model's flow state is "rising" and the hour is not Little Falls rising.
9. **The app says the falls are ahead (A3):** `u >= 1.10 × L` and the hour is not Little Falls rising. This asks whether the app's claim came true.
10. **Creek hours** (picked on the outcome side: Difficult Run at least 5% of Little Falls at the yardstick's time). Every table on it says that the change is large by construction.
11. **Old readings:** hours whose Little Falls reading is more than 2 hours old (871 hours by the plan auditor's count). Reported alone and left out of every reading rule.
12. **(new in 3) The two caps differ (C1):** `u > 1.2 × L` and `ρ > 1`. On every other hour CEF equals P.
13. **(new in 3) Edwards Ferry says a front is arriving:** `ρ >= 1.10`.
14. **(new in 3) The cap's assumption failed** (picked on the outcome: the yardstick is above `1.2 × L`; so it is its own set of hours for each yardstick and each clock). Description only: on these hours any looser cap looks better by construction. It is shown for two counts: the share of these hours that lie in group 12, and, among those that do, the share on which CEF is still below the yardstick.

Groups 12 to 14 are formed, like groups 1 to 10, after the hours with a reading more than 2 hours old are taken out (section 16, note 1). Group 12 is also shown split into Little Falls rising and not rising (description). One more count, as description: the hours of groups 12 and 13 on which the app's own ice rule would call ice plausible (water at or below 5 °C, or November to March when the temperature is unknown), per period. No hour is removed for ice.

## 6. Measures

For every number, group, period, yardstick and clock: the mean absolute error; the average signed error; the shares badly low, badly high and badly off at the 15% line; the same shares at 10% and 25% as sensitivity; and one table per year. For every comparison against P: the paired difference per hour in absolute error and in "badly off", with an interval from resampling calendar months (the clock build's method and fixed draws). **(new in 3)** The same paired difference for YE against Y0 and for YE against Y1.

**The count, stated plainly (new in 3):** 13 numbers on 17 groups, plus 2 description numbers on 2 groups; 2 yardsticks, 3 clocks, 2 periods: about 2,700 cells with five measures each, and about 5,900 paired intervals (version 2: about 1,800 and 3,400). With so many, single cells mean little; only the readings of section 7 are read as answers.

## 7. Readings fixed before the numbers

Every reading uses "badly off" (either side, 15%) with its paired interval, and holds only if it holds **in both periods and at all three clocks**.

- **R1, the rule on rising water.** Y1 against P on Little Falls rising hours, against yardstick 2. "Holds up": the whole interval below zero everywhere. "Does not hold up": the whole interval above zero in either period at any clock. Otherwise "unclear".
- **R2, over all hours.** The same for Y0 and for Y1 on all hours. (Largely known already; see section 8.)
- **R3, the creek part (a size).** On Little Falls rising hours, lead = share badly off of P minus that of Y1 (in points of hours). Creek part = lead against yardstick 1 minus lead against yardstick 2. The same is computed with the creek look's second placebo (Difficult Run of 336 hours earlier) in place of the real creek. Net share = (creek part, real, minus creek part, placebo) divided by the lead against yardstick 1. "Mostly creek water" at 50% or more, "mostly real" under 25%, else "in between". Not defined where the lead against yardstick 1 is zero or below.
- **R4 (Part B and, new in 3, Part C), the candidates.** C125, F0 **and CEF (new in 3)** each "qualify" only if, against both yardsticks: on Little Falls rising hours the candidate is badly off less often than P with the whole interval below zero; and on all hours its mean absolute error is not worse than P's by a margin, meaning the upper end of the interval of the difference lies below +0.10 points. Qualifying means "a candidate for the check on new rises". It never means "adjust now". Three candidates are three chances of a lucky pass; the rule of all twelve cells (section 16, note 3) is the guard. The report says "k of 3 qualified" and never ranks them.
- **R5 (Part B), the owner's claim.** The hours are sorted by what the model claims, `r = u / L`, into the bands below 0.9, 0.9 to 1.0, 1.0 to 1.1, 1.1 to 1.2, 1.2 to 1.3, 1.3 to 1.5, 1.5 to 2.0, and 2.0 and above, for Little Falls rising and not rising. Per band: the hours, the mean and the median of `T / L` for each yardstick `T`, and the share of hours with `T > 1.2 × L`. Reading, for each band above 1.2 with at least 100 hours: take the median claim `r̃` of the band and the point halfway between the cap and that claim, `h = (1.2 + r̃) / 2`. If the median of `T / L` is at or above `h`, the model's number was nearer than the cap: **"the cap holds back a number that was nearer"**. If it is below `h`: **"the cap was nearer"**. Over all such bands: "the cap suppresses", "the cap does its job", or "mixed, by band", with the bands named.
- **R5b (new in 3; C3; description, no label).** On the hours where the cap holds (`u > 1.2 × L`), sorted by the Edwards Ferry ratio into the bands below 1.0, 1.0 to 1.05, 1.05 to 1.10, 1.10 to 1.20, and 1.20 and above: the hours, the median of `u / L`, the median of `T / L` and the share with `T > 1.2 × L`, for each yardstick `T`, period and clock.
- **R6 (new in 3; C1; two conditions and a narrower closing rule after the audit), the Edwards Ferry cap where it acts.** CEF against P on group 12 (the two caps differ), against both yardsticks, in twelve cells (two yardsticks, two periods, three clocks). Two measures are read, because "badly off" alone is blind to one kind of harm: on these hours P stands at exactly `1.2 × L`, so when the river is at or below about `1.04 × L` P is already badly high, and a still higher CEF adds nothing to the count. (1) The difference in "badly off": the hours CEF lets through (P within 15%, CEF not) minus the hours it rescues (P badly off, CEF not), as a share. (2) The paired difference in absolute error. **"Holds up where it acts"**: both intervals wholly below zero in all twelve cells. **"Lets through more than it rescues"**: the interval of (1) wholly above zero at the central clock in both periods against yardstick 2; any further cells where it holds are named. Harm seen only at the long or the short clock reads **"unclear, harm at the [named] end"**. Everything else is **"unclear"**, reported with the sign of (2). The reading is made only if group 12 holds at least 100 hours in both periods at the central clock; else "too few hours". The table also gives the count of group 12 hours on which P was already badly high.
- **R7 (new in 3; C2; rival and hours changed after the audit), the Edwards Ferry estimate.** Read on the hours with a valid ρ (no fallback); the same on all hours of the group is shown beside it. Against yardstick 2, in six cells each (the same figures against yardstick 1 beside them without a label). (a) YE against P on Little Falls rising hours and on all hours, read like R1: "holds up", "does not hold up", "unclear". (b) YE against Y0 on the same two groups: **"beats Little Falls now"**, "does not", "unclear". This one is largely known and partly forced: YE aims at the yardstick's moment and Y0 at the time of the reading, so on rising water almost any number aimed ahead wins. (c) YE against Y1 on Little Falls rising hours: **"Edwards Ferry adds"** (the whole interval below zero everywhere), **"Edwards Ferry does not add"** (the whole interval above zero in either period at any clock), otherwise "unclear". Both aim at the same moment and take their level from Little Falls; one carries Little Falls' own rise forward, the other the change at Edwards Ferry. Reading (c) is therefore the one that tells what the upstream gauge contributes. On all hours (c) is shown without a label: Y1 can never go below "Little Falls now" and YE can, so on falling water YE would lead for a reason that has nothing to do with the upstream gauge. Whatever R7 shows, it is about forecasting Little Falls a few hours ahead, not about Great Falls now.

## 8. What can fail, what is forced, what is already known

| Item | Status |
|---|---|
| R1 | Can fail either way. |
| R2 | Can fail in principle; largely known (both yardsticks differ on few hours, and against Little Falls both simple numbers already beat the app over all hours). |
| R3 | Direction forced (the creek part is positive where Y1 is above P). Only its size is read. |
| R4, C125 | Can fail; likely to fail (every looser cap was worse on rising water on the app's clock, and the measured clock is the direction that made them worse). |
| R4, F0 | Can fail either way. Not known. |
| R4, CEF (new in 3) | Can fail either way. Not known: the fresh look tested the rule without the model. |
| R5 | Can fail either way in the bands just above 1.2. In the high bands "the cap was nearer" is likely (on capped hours as a whole the capped number read 1% high and the uncapped 19% high, app's clock). |
| R6 (new in 3) | Can fail either way. Not known. The first look suggests that the frequent case on group 12 is a river near "Little Falls now", where a higher number can only be worse; the second measure is there to see it. |
| R7 (a) (new in 3) | Can fail in principle; likely "holds up". First look, all years, same hours, yardstick 1: YE 5.5% mean miss on rising hours against 8.6% for "Little Falls now". For scale only: the relearned app on other hours of the later years, 10.7%. |
| R7 (b) (new in 3) | **Largely known and partly forced by aim** (first look and its check, all years: median miss on rising hours 2.5% against 6.0%, and still ahead at a shorter and a longer clock). |
| R7 (c) (new in 3) | Can fail either way. Not known. The clocks favour YE here more than they favour Y1 (section 0, points 3 and 5). |
| Group 8 and 9 comparisons | Can go either way. |
| Yardstick 2 against yardstick 1: averages, too-high and too-low shares | Forced. Never read as a finding. |
| With the cap the average is lower than without | Forced, and already known (4.5 and 4.8 points on Little Falls rising hours). Not a result of this study. |
| CEF against P: average, too-high share, too-low share (new in 3) | Forced: CEF is never below P. Never read as a finding. Only the mean absolute error and "badly off" can go either way. |
| Group 14, any looser cap against P (new in 3) | Forced by how the hours are picked. Description only. That CEF is still below the yardstick on more than half of its hours is largely known (first look: 61.5% for a cap that is never below CEF). |
| C110, C130, C140, F1, P_NEW, YE_run, CEF_run | Description. A C110 row may not be reported as "a tighter cap is better". |

**Checks that stop the work on a mismatch**, each on its own declared set of hours: (a) P and N must reproduce the creek look's rows of `B2_errors.csv` on the creek look's set; (b) Y0 and Y1 must reproduce the clock build's columns `mae_other` and `n_low_other` of `new_cap_yardsticks.csv` on the clock build's set (which needs the NEW file's hard flags, for this check only); (c) yardstick 2 must equal the creek look's on every common hour; **(d) (new in 3)** with the fresh look's own definitions (hourly file only, a reading 30 minutes old, the all-years lag as its script has it), the counts of `analysis/cap_first_principles_2026-11-28/ef_ratio_results.txt` must come out exactly: 124,456 hours; the yardstick above today's cap on 1,833; above the Edwards Ferry cap on 1,127; the Edwards Ferry cap looser on 39,416, of which 1,297 with the yardstick above 1.2 × Little Falls. Two independent scripts already agree on these counts, so a mismatch means the analyst reads the columns differently. The specification lists the fresh look's exact choices for this check. It tests the reader, not the study's own ρ, so there is also **(e) (new in 3)**: the specification works out ρ, YE and CEF by hand for at least six named hours (a reading below 1,400 cfs; one above 12,050 cfs; a cold hour; a fallback hour; an hour with one Edwards Ferry neighbour missing; a capped hour with ρ above 1), and both analysts must match them. Three identities also stop the run: CEF equals P on every hour outside group 12; YE equals Y0 on every fallback hour; CEF is never below P.

**Order of work:** specification with an independent review in two passes; two analysts who cannot see each other (Python standard library, base R); a compare tool; a third auditor with his own implementation and at least five readings against USGS; the report.

## 9. Expected outcomes, written before the run

1. R1: "unclear" or "does not hold up". On the rising limbs of the rises Y1 stays closer than the app at the central and short clocks.
2. R3: "in between".
3. Group 8 (upstream says rising, Little Falls not yet): the app is closer than Y0 and Y1. Group 9: the app's claim comes true less than half the time (the median of `T / L` is below 1.10).
4. R4: C125 does not qualify. F0 qualifies or comes close.
5. R5: "mixed, by band": the band 1.2 to 1.3 reads "the cap holds back a number that was nearer" on rising water at the long clock at least; every band from 1.3 up reads "the cap was nearer".
6. **(new in 3)** R7 (a): "holds up" on both groups. R7 (b): "beats Little Falls now" on Little Falls rising hours. R7 (c): "Edwards Ferry adds".
7. **(new in 3)** R6: "unclear". In the long-clock cells against yardstick 1, in both periods, the interval of the difference in "badly off" lies wholly below zero; in the short-clock cells against yardstick 2 it does not. The difference in absolute error is not wholly below zero in all twelve cells. R4: CEF does not qualify. This is a guess; nothing with the model is known.
8. **(new in 3)** R5b: at the central clock, in every cell (two yardsticks, two periods) where each of the five bands holds at least 100 hours, the share of hours with the yardstick above `1.2 × L` rises strictly from band to band of ρ, and stays below one half even in the band 1.20 and above.
9. **(new in 3)** Group 14, at the central clock, against each yardstick, in both periods: fewer than half of its hours lie in group 12; and on more than half of those that do, CEF is still below the yardstick (this second half is largely known).

## 10. What this study cannot show

Whether any number is close to the real flow at Great Falls; anything about creeks without a gauge; how the rule does on the live job's fresher readings; anything the clock does not cover (above 20,000 and below 1,400 cfs it is held at its limits); that any variant should be built. **(new in 3)** Whether the 64 to 36 split of the lag is right (nobody has measured the last stretch); how the Edwards Ferry numbers do when that gauge is iced or faulty (no hour is removed for ice; a faulty stage reading passes straight into ρ); whether the lag above 12,050 cfs is right (the early fit has no rise there); whether the idea holds on rises it has not seen (only the lag is out of sample).

## 11. What each outcome means for the owner

- **R5 "the cap does its job" and no candidate qualifies:** keep the cap; the question is answered on this record.
- **R5 "mixed" or "the cap suppresses" in the low bands, or a candidate qualifies:** that candidate goes to the check on new rises, under its own short plan. That plan has to deal with the log rows already read and with the reserved check of the half-and-half mix (`TODO.md`).
- **R1 "holds up":** the rule becomes a candidate for the same check. Otherwise the lead is closed.
- **(new in 3) CEF qualifies under R4 and R6 reads "holds up where it acts":** the Edwards Ferry cap goes to the check on new rises as a candidate. **R6 "lets through more than it rescues"** (at the central clock, in both periods, against yardstick 2): the Edwards Ferry cap is closed in this form, and today's cap stays on this record. **"Unclear"**, with or without harm at one end of the clock: it stays a lead and is said to be one; nothing is built on it.
- **(new in 3) R7 (c) "Edwards Ferry adds"** (to a forecast of Little Falls a few hours ahead): the Edwards Ferry estimate becomes a lead for a separate question (a number to hold the card against), under its own plan. It is not a candidate for the card from this study.
- No release follows from this study in any case.

## 12. What may not be said (carried over from the earlier audits)

That a tighter or a looser cap "is better"; that the cap causes the low readings on rises; one-sided shares as a benefit or harm; anything from the scaled-up creek cases; anything from the single rise of October 2026; that the yardstick with the creek taken off is the flow at Great Falls; anything about the live app's cap from a replay. Still valid dead ends: judging a rise by the app's own scoring; conditions scored on a yardstick a relearned version learned against; proposing a new warning on the card.

**(new in 3; from `CHECK.md`)** That the cap's assumption fails "about 21 times a year" as a fact about Great Falls (it is a fact about Little Falls later, on an assumed clock, and it includes creek water from below the falls); that the Edwards Ferry cap or estimate catches creek-fed overshoots; that the Edwards Ferry estimate is shown out of sample (only its lag is); anything general from the one rise of 28 to 29 November; that a result on the hours of group 14 shows a looser cap to be better; that the later years are an out-of-sample result for the new numbers; that R7 shows Edwards Ferry to improve the estimate of Great Falls (it is about Little Falls a few hours later); any ranking of the three candidates.

## 13. For the owner to confirm before anything is run (version 3)

Version 2 was confirmed on 2026-11-28 (section 16). For version 3 the owner was asked two things, and answered "ok to both" on 2026-11-29 (section 22):

1. **The added method:** the two new numbers of section 3, the groups 12 to 14, the readings R6 and R7, and CEF as a third candidate under R4.
2. **The one event (section 18):** describing the rise of 28 to 29 November needs about 40 rows of the app's own log from the period reserved for the later check of the half-and-half mix.

His ok came before the audit. **Still to go back to him before any analyst starts:** the rules the audit changed (R6, R7, the dropped description rows; section 21), the withdrawn sentence about "out of sample" (section 0, point 6), and one decision the audit showed to be his: whether to read the rise of 28 to 29 November now at all (section 18). Until he has chosen, section 18 is suspended and no log row of that rise is read.

## 14. Rulings on the audit (`PLAN_AUDIT.md`): all 20 accepted

| # | Finding | Ruling |
|---|---|---|
| 1 | Two incompatible sets of hours (blocker) | One declared set (section 2); three separate reproduction checks, each on its own set (section 8). |
| 2 | Forced and foreknown readings not marked | Table of section 8; the forced items are named and never read as findings; the old expectation 7 is dropped. |
| 3 | "Gain" not named; R3 undefined | R3 defined on "badly off" with formulas and the placebo netting (section 7). |
| 4 | "Falls ahead" picked on the outcome | Replaced by groups 8 and 9, picked at the hour of the estimate. |
| 5 | The clocks favour the rule | Said in section 0; P_NEW as a bracket row; all three clocks required. |
| 6 | R4 a weak bar | All three clocks, both yardsticks, both periods, a margin of 0.10 points; prior evidence in section 8; the C110 sentence. |
| 7 | Part B does not answer the owner | R5 is now the table by the model's claim with a reading fixed in advance; two candidates only; the rest description. |
| 8 | The main period is not a test | Both periods by the same rule; the count is stated; the only test is the later check (section 0). |
| 9 | Source of the clock and of the reading three hours earlier | From `lfCap` of the OLD file (section 2). |
| 10 | Old readings after gaps | Group 11, left out of the reading rules. |
| 11 | Weak creek-fed split | Creek-heavy rises by Difficult Run's own share of the rise (group 6). |
| 12 | Provisional readings | Sensitivity row cut at 2026-06-14. |
| 13 | The cap on "Little Falls plus its rise" was not the rule offered; rounding | That variant is dropped; rounding stated (section 3). |
| 14 | The 15% line and equal weights | 10% and 25% lines, a per-year table, and question 3 to the owner. |
| 15 | "Not rising" sentence imprecise | Reworded as a plain group (group 3). |
| 16 | "May not" lists and dead ends not carried over | Section 12. |
| 17 | The later log check touches the reserved mix check | Section 11. |
| 18 | "Needs a new pull" imprecise | The event of 26 to 28 November is not part of this study; the sentence is gone. |
| 19 | Words the owner may misread | "Yardstick" for "truth"; "lower limit" for "floor"; yardstick 2 named for what it is. |
| 20 | Ambiguous group list | Group 4 names the kinds. |

The two-way form of the rule stays out: it would be a new rule written after seeing Y1 err high on recessions (auditor's answer to open point 5).

## 15. Roles and cost

Orchestrator: plan, rulings, report. Sonnet: specification, the two analysts, the compare tool. Opus: specification review, third audit. About the size of the creek look.

## 16. The owner's confirmation (2026-11-28, 3:51 PM Eastern, 20:51 UTC)

Asked the three questions of section 13 with the orchestrator's recommendations ("1. Yes to the method? My recommendation: yes. 2. Cap part in or out, and which looser setting? My recommendation: in, with 125%. 3. Does a reading that is too high cost you the same as one that is too low? This one is yours."), the owner answered: **"1. yes 2. ok 3. same"**.

So: the method of sections 2 to 8 is confirmed; Part B is in, with the 125% cap (C125) as the looser candidate beside the lower limit F0; a too-high and a too-low reading weigh the same, so the readings of section 7 stand as written. Before this answer he had asked "explain the method before i guve an ok" and was given the method in plain words.

Notes for the specification, fixed by the orchestrator before it is written (they close forks; they change no rule of section 7):
1. **Old readings.** Groups 1 to 10 are formed after the hours with a Little Falls reading more than 2 hours old are taken out; group 11 holds those hours alone. So every table of groups 1 to 10 is on the hours the reading rules use.
2. **R1 and R2** are read against yardstick 2 in six cells each (two periods, three clocks); the same figures against yardstick 1 are reported beside them without a label.
3. **R4** needs both conditions in all twelve cells (two periods, three clocks, two yardsticks).
4. **R5** is read separately for Little Falls rising and for not rising. A band above 1.2 is judged when it has at least 100 hours in both periods at the central clock. Its label is "the model was nearer" if the median of T / L is at or above h in all twelve cells, "the cap was nearer" if it is below h in all twelve, else "mixed". The overall label of a split follows from its judged bands as section 7 says.
5. **R3's placebo** is the creek look's second placebo, built and restricted to its hours as that specification does.
6. The specification states the expected count of hours of every group before the analysts start. Counting hours is allowed for this; no error and no comparison of numbers is computed while writing it.

## 17. What changed from version 2, and why (2026-11-29)

**Why.** On 2026-11-28 the owner saw Edwards Ferry at 18,707 cfs beside a card held at 14,880 by the cap, said the way the cap was being examined led nowhere, and had an entirely new agent think it through from the start. That agent's memo (`analysis/cap_first_principles_2026-11-28/MEMO.md`) was checked by a second, independent agent (`CHECK.md`: the numbers hold with corrections). Its main point: the cap reads only Little Falls and ignores Edwards Ferry, which shows a rise some four hours before the falls. It proposed one next step: a replay, with rules fixed in advance, of a cap that also reads Edwards Ferry, with the plain Edwards Ferry estimate scored beside it. On 2026-11-29 the owner said "yes, go ahead" to that replay, folded into this study.

**What is added.**
1. Two numbers: YE (the Edwards Ferry estimate) and CEF (the cap that reads Edwards Ferry), and the same two with the early law run on above 12,050 cfs, as description on the high-flow groups (section 3).
2. Data: Edwards Ferry stage from the hourly file; the lag fitted on the rises before 2020, read from the clock study's audited file. No fit is made here (section 2).
3. Three groups: the two caps differ; Edwards Ferry says a front is arriving; the cap's assumption failed (description) (section 5).
4. Readings: CEF as a third candidate under R4; R6 on the hours where the two caps differ; R7 for the Edwards Ferry estimate against the app, against "Little Falls now" and against "Little Falls now plus its rise"; R5b as a description (section 7).
5. A fourth and a fifth stopping check: the fresh look's own counts; hand-worked hours and three identities (section 8).
6. Expected outcomes 6 to 9 (section 9), limits (section 10), what follows (section 11), what may not be said (section 12).
7. The rise of 28 to 29 November as a description (section 18).

**What is not changed.** Sections 14 to 16 are the record of version 2 and are kept word for word. R1 to R5, the candidates C125 and F0, the yardsticks, the clocks, the periods, the set of hours and the six notes of section 16 stand as confirmed. **Two things of version 2 are touched, and are said here:** R4 now has three candidates instead of two; and ruling 18 of section 14 (the November event is not part of this study, nothing is fetched) would be reversed by section 18, for description only, if the owner chooses to have that event described.

**Three choices the orchestrator made, for the auditor to test (section 19):**
1. **The lag is held at the limits of the rises it was fitted on** (1,400 to 12,050 cfs), as the measured clock is held at its limits. The other way would let the law run on to 20,000 cfs.
2. **The age of the Little Falls reading is taken into account** (`S2` at `t - a - lag`). The fresh look's script read `S2` at `t - lag` with a reading 30 minutes old. In the replay the reading is about an hour old, and Y1 already carries its rise over `clock + a`; leaving the age out would make ρ too small on a rise.
3. **ρ has no upper bound.** The fresh look had none. A faulty Edwards Ferry reading can then make YE wild; CEF can at worst show the model's own number.

The audit's answers (section 21): hold the lag; the age belongs in; no bound, but use the app's own stage range of 2.5 to 20.0 ft and count the hours with a very large ρ.

**Left out, on purpose.** The fresh look's alternative C (cap on Little Falls minus Difficult Run): it was not part of the proposed step, and yardstick 2 already takes the measured creek off. A band around the Edwards Ferry estimate: the check found no support for the claim that it catches creek-fed overshoots, and it would be a new rule with a new constant. Any setting other than 120% inside CEF: no constant is tuned.

## 18. (new in 3) The rise of 28 to 29 November 2026, as a description of one event

**DECIDED ANEW 2026-11-30, about 10:34 AM Eastern (15:34 UTC), after the report: the owner chose to open the rise ("1. open").** The study closed with no candidate left, and he was given the choice in plain words: open it now with the rule written first (one night, nothing general, the rise is used up), or keep it closed until spring 2027; the orchestrator recommended keeping it closed. **The seal stays in force until the rule is written and audited and the owner has said ok to it; then one read-only pull, not before 2026-11-30 20:00 UTC.** The opening is its own small analysis with its own plan (plan, independent audit, rulings, the owner's short ok, two blind analysts, third audit, report); the windows, data and rules of reading below are its starting point. Whatever it shows, one rise settles nothing general.

**DECIDED 2026-11-29, 12:38 PM Eastern (17:38 UTC): the owner chose (b), "b it is". The rise is kept sealed as the first case of the later check. Nothing below is run in this study.** No row of the app's log from 2026-11-28 13:02 UTC on is read, exported or summarised, and the gauge readings of the rise after about 02:00 UTC on 29 November (among them the five follow-up pulls in `analysis/cap_first_principles_2026-11-28/data/raw/followup/`) are left unanalysed, until the later check has its own plan with rules fixed in advance. The text below is kept as the record of what was proposed.

**Status after the audit: suspended until the owner has chosen.** The audit (finding 4) showed a cost that the question put to the owner did not state. Once the app's number before the cap and its Little Falls reading are on a table, every candidate can be worked out from them by hand. So reading this rise now uses it up for the later check of all candidates (C125, F0, Y1 and CEF), not only of the Edwards Ferry rule. By the record's average the 180 days of the log hold about one large rise, and this may be it. The owner's choice: (a) describe it now as written below, and the later check starts from rises after 2026-11-30; or (b) read nothing of it now and keep it as the first case of the later check, under that check's own plan with rules fixed in advance. Either way it cannot change any reading of this study. The orchestrator recommends (b). What has been seen of this rise already, and would have to be marked in that later plan: the gauge readings up to about 02:00 UTC on 29 November (memo and check), the app's log up to 13:01 UTC on 28 November (version review), and the app's single run of 20:01 UTC.

**What it is for.** The owner's observation came from this rise. The record of this study ends on 2026-11-09, so the rise is not in it. It is shown beside the study as one table, with no reading and no label.

**Windows, fixed here (they apply only if the owner chooses to have it described).** The main-stem rise: the app's hourly runs from 2026-11-28 12:00 UTC to 2026-11-30 12:00 UTC, plus the three runs before the window that Y1 needs; about 52 rows. The end was moved 12 hours later after the audit, so that the crest and at least 12 falling hours are surely inside (on falling water CEF equals P and YE lies below "Little Falls now"; those hours belong in a fair picture). For balance, the creek-fed rise of 26 to 27 November goes into the same table: the runs from 2026-11-26 12:00 UTC to 2026-11-27 18:00 UTC. It is the case the Edwards Ferry numbers are known to get wrong, and its log rows were already read by the creek look (`analysis/creek_look_2026-11-27/data/tick_log_event.csv`), so it costs no new rows.

**Data.** (1) The rows of the app's own log (`tick_log`) for the main-stem window, by one read-only query, saved as a file together with the text of the query; for the creek-fed window the creek look's file. (2) Public USGS readings of Little Falls, Edwards Ferry and Difficult Run from 2026-11-25 00:00 UTC to 2026-11-30 18:00 UTC, fetched once by a script kept in the folder (public service, no key, no custom header), not before 2026-11-30 20:00 UTC. All of them are provisional. **Rules of reading:** a gauge value at an exact time is read as the creek look read its event (linear between readings, no gap over 60 minutes bridged, nothing beyond the last reading); the time of an estimate is the run's own time, and the age of its reading is that time minus the reading's time; the exponent of the law comes from the temperature in the log row.

**What is shown, run by run.** From the log: the shown number (P), the number before the cap (N), the Little Falls reading held and its time. Computed from them and from the readings that were in hand at the run: Y0, Y1, YE, CEF, C125 and F0. Against yardstick 1 and yardstick 2 at the three clocks: the error of each number. No average over the event; counts only. Every row whose yardstick `CHECK.md` had already seen (to about 23:30 UTC on 28 November) is marked.

**What it is not.** Not a test: once it is described here, this rise cannot count in the later check of any candidate. Not general: two rises, one of each kind. Not the replay: the live readings are fresher. The log rows are from the period reserved for the later check of the half-and-half mix; they are recorded as read in `TODO.md`, as the creek look and the version review did.

**Who computes it.** Both analysts, as one more output file, from frozen input files; the third auditor sees it.

## 19. (new in 3) Open points for the auditor

(Answered in `PLAN_AUDIT_v3.md`, section 3; the rulings are in section 21. The list is kept as it was put.)

1. Hold the early lag at 12,050 cfs, or let the law run to 20,000 cfs? Which is fairer to the rule and which is the more honest "rule as it could have been written at the end of 2019"?
2. `S2` at `t - a - lag` instead of the fresh look's `t - lag`: right?
3. Should ρ carry an upper bound (the cap study bounded its looser rules at 2.0 × L)? Should hours with an iced or faulty Edwards Ferry gauge be treated apart?
4. Is group 12 with "badly off" the right place and the right measure for C1? Does it favour either side? Is the bar "any cell" for "lets through more" and "all twelve cells" for "rescues more" even-handed?
5. Is R7 (b) enough to take the built-in advantage out of the Edwards Ferry estimate? What else would?
6. Three candidates under R4: too many chances of a lucky pass, given the rule of all twelve cells?
7. The yardstick's clock comes from the all-years fit while the rule's lag comes from the early fit. Does that spoil the later years as a test of the lag?
8. The event of section 18: is the window fair, given that readings up to about 02:00 UTC on 29 November have already been seen? Should the creek-fed rise of 26 to 27 November (rows already read by the creek look) be shown in the same table for balance?
9. Anything in version 3 that undoes a ruling of section 14 or a note of section 16.

## 20. (new in 3) Order of work from here, and roles

1. Independent audit of version 3 (done: `PLAN_AUDIT_v3.md`). 2. Rulings on it (done: section 21). 3. The owner's ok (given before the audit, section 22; the audit's changes and the choice of section 18 go back to him). 4. Specification version 1.1: the 19 open points of version 1.0 ruled on (section 23), the new parts added; section 18 is left out until the owner has chosen. 5. Independent review of the specification in two passes. 6. Two analysts who cannot see each other (Python standard library, base R), the compare tool. 7. A third auditor with his own implementation and at least five readings against USGS. 8. The report.

Orchestrator: plan, rulings, report. Sonnet: the specification, the two analysts, the compare tool, the fetch script for section 18. Opus: this audit, the specification review, the third audit.

## 21. Rulings on the audit of version 3 (`PLAN_AUDIT_v3.md`): all 18 accepted, one with a refinement

| # | Finding | Ruling |
|---|---|---|
| 1 | MAJOR. R6 on "badly off" alone leans toward CEF (it is blind to a higher number where P was already badly high) | Accepted. "Holds up where it acts" needs both the "badly off" interval and the absolute-error interval wholly below zero in all twelve cells (upper end below zero, no margin: on the hours where it acts CEF must be nearer on average). The table gives the count of group 12 hours on which P was already badly high (section 7). |
| 2 | MAJOR. R7 (b) cannot tell "Edwards Ferry adds" from "aims ahead"; the fair rival is Y1 | Accepted, with a refinement. R7 (c), YE against Y1, is now the reading for "Edwards Ferry adds"; (b) stays as "beats Little Falls now" and is marked largely known and partly forced. Refinement by the orchestrator: (c) carries a label on Little Falls rising hours only. On all hours it is shown without one, because Y1 can never go below "Little Falls now" and YE can, which would favour YE on falling water for a reason that is not the upstream gauge. |
| 3 | MAJOR. "Only the lag is out of sample" has almost no content | Accepted. Section 0 point 6 rewritten: the new numbers are in effect in sample. The sentence given to the owner on 2026-11-29 ("the later years test that lag on rises it has not seen") is withdrawn (section 22). |
| 4 | MAJOR. Section 18 spends the rise of 28 to 29 November for the later check of every candidate | Accepted. The owner's ok to the log rows was given without this cost, so it is not treated as his decision. Section 18 is suspended; the choice goes to him with the cost stated; the orchestrator recommends keeping the rise for the later check. |
| 5 | MAJOR. "Lets through more" in any one cell closes CEF; the short clock tilts against any looser number | Accepted. The closing label needs the interval wholly above zero at the central clock in both periods against yardstick 2. Harm at one end of the clock only reads "unclear, harm at the named end" (sections 7 and 11). |
| 6 | MAJOR. "The app's law" was a fork, and the file named was wrong | Accepted; checked against the code by the orchestrator. `k` from the replay's `tempC`; the fallback also when a stage is outside 2.5 to 20.0 ft; source `scheduled-update.js` lines 1041 to 1045 (sections 2 and 3). Within that stage range the app's flow limits (500 to 500,000 cfs) cannot bind (orchestrator's arithmetic: about 1,200 to 200,000 cfs). |
| 7 | Minor. Check (d) tests the first look's reader, not the study's own ρ | Accepted. The specification lists the first look's choices; check (e) with six hand-worked hours; three identities that stop the run (section 8). |
| 8 | Minor. Group 14 and outcome 9 left forks | Accepted. Group 14 per yardstick and clock; the share "still below" is taken within group 12; outcome 9 at the central clock, each yardstick, both periods; its second half marked largely known. |
| 9 | Minor. Outcomes 7 and 8 not checkable | Accepted; rewritten with measures and cells (section 9). |
| 10 | Minor. Fallback hours dilute R7 | Accepted. R7 is read on the hours with a valid ρ; all hours beside it. R4 and R6 stay on all hours of their groups: there the fallback is how the cap would behave. |
| 11 | Minor. Section 8 paired figures that are not comparable | Accepted; reworded (5.5% against 8.6% on the same hours; 10.7% for scale only). |
| 12 | Minor. YE_all and CEF_all can be dropped | Accepted. Replaced by YE_run and CEF_run (the early law run on instead of held) on the two high-flow groups only, as description: the hold is the orchestrator's choice and acts exactly on the large rises, so its effect is shown. |
| 13 | Minor. "Cancels the level error" overstates | Accepted; reworded. |
| 14 | Minor. "13 rises"; "the lag the fresh look used" | Accepted; both corrected (sections 0 and 2). |
| 15 | Minor. Section 18 needs its reading rules and a later end | Accepted (window to 2026-11-30 12:00 UTC, fetch not before 20:00 UTC, the creek look's event rule, the run's own time, the log's temperature, rows already seen marked). Applies only if the owner chooses the description. |
| 16 | Minor. Ruling 18 of version 2 reversed without being listed | Accepted; listed in section 17, with the third candidate under R4. |
| 17 | Minor. ρ without an upper bound: count the wild hours | Accepted. No bound; counts of hours with ρ above 1.5 and above 2 per period; one description row of YE without them. |
| 18 | Minor. Wording the owner could misread (four places) | Accepted; all four changed. |

**The nine open points of section 19.** (1) Hold the lag at 12,050 cfs: kept; the later years' own lag points must not decide it. (2) `S2` at `t - a - lag`: kept; an hour with no age follows the specification's rule for Y1. (3) No bound on ρ; the app's stage range; one count of ice-plausible hours, none removed. (4) Group 12 is the right place; the measure and the bars are changed as in findings 1 and 5; group 12 is also shown split by Little Falls rising and not. (5) R7 (b) is not enough; R7 (c) added. (6) Three candidates are acceptable; "k of 3 qualified", never ranked. (7) The all-years clock leaks nothing; the wording of section 0 is changed. (8) The event: window end moved; the creek-fed rise of 26 to 27 November is added to the same table if the event is described at all. (9) Version 3 undid nothing of section 7 or of the notes; the four weak spots the auditor names are closed by findings 2, 4, 8 and 16.

## 22. The owner's ok to version 3 (2026-11-29, 12:14 PM Eastern, 17:14 UTC), and what goes back to him

Told at about 12:13 PM Eastern what he would be asked next ("ok to the added method, and ok to read about 40 rows of the app's log for Saturday's rise. Those rows are in the period reserved for the later mix check and would be recorded as read"), the owner answered before the audit was back: **"ok to both"**. The orchestrator replied that a change by the audit to a rule he had agreed to would be brought to him.

What his ok covers: the two new numbers, the groups 12 to 14, CEF as a third candidate, and the readings R6 and R7 as version 3 had them.

What it does not cover, and goes back to him before any analyst starts:
1. **R6 as changed:** two conditions to hold up; closed only on harm at the central clock.
2. **R7 as changed:** "Edwards Ferry adds" is now judged against "Little Falls now plus its rise", on rising hours with a valid ratio.
3. **A sentence he was given is withdrawn:** "the later years test that lag on rises it has not seen". The new numbers are in effect in sample.
4. **The choice of section 18.** His ok to the log rows was given without the cost the audit found. The orchestrator does not treat it as a decision.

**His answer, 2026-11-29, 12:38 PM Eastern (17:38 UTC).** At 12:27 PM he was given the three changes above ("Say so if you object to any of the three. Otherwise they stand"), the withdrawn sentence, and the choice of section 18 with its cost: "(a) Describe it now. You see the whole night soon. It can then never count as a test. (b) Keep it sealed. It becomes the first real test, scored once the rules are fixed. You wait for the picture of that night", with the orchestrator's recommendation of (b). He answered: **"b it is"**. So: the rise of 28 to 29 November stays sealed (section 18); he raised no objection to points 1 to 3, which stand as written in section 7.

**After the report, 2026-11-30, about 10:34 AM Eastern (15:34 UTC).** The report (`REPORT.md`) closed with no candidate left. The owner was given two choices in plain words at about 9:40 AM ("Choice 1: Saturday's rise. Open it or keep it closed?" and "Choice 2: Is too low worse than too high?", with the note that a looser cap fixes one too-low hour and causes about six too-high hours). He answered: **"1. open 2. both equally; well too high is actually slightly worse."** So: (1) the sealed rise is to be opened, with the rule written first (section 18); (2) a too-low and a too-high hour weigh the same, with too high slightly worse, so the readings of section 7 stand as weighted, and a looser cap is not pursued.

## 23. Rulings on the 19 open points of specification version 1.0 (its section 15)

All are technical; none changes a rule of section 7. "As written" means the option the specification marked provisional.

| # | Point | Ruling |
|---|---|---|
| 1 | Two wordings for the band label | The strings of section 7 ("the cap holds back a number that was nearer", "the cap was nearer"). Note 4 of section 16 used a shorthand. |
| 2 | Check (c) per hour or through the falls columns | As written: through the falls columns of check (a) and the seven listed hours. The report says that this is strong evidence and not a proof. |
| 3 | "In range" for yardstick 2 | As written: the range applies to yardstick 1; yardstick 2 must be above zero (the creek look's rule). |
| 4 | Creek hours at each clock or at the central one | As written: at each clock, as section 5 says ("at the yardstick's time"). |
| 5 | Creek-heavy rises and "the rest" | (a) and (b) as written. (c) changed: "the rest" is the rises with a usable volume and a Difficult Run share below 10%. The limbs of the 8 rises without a usable volume belong to neither side and are counted in the row accounting. A side-by-side of "heavy" against "light or unknown" would blur the contrast. |
| 6 | "Not Little Falls rising" | As written: the complement, so that the two groups add up to all hours. |
| 7 | R3 across the six cells, and the placebo set | As written. |
| 8 | R5 details (a) to (g) | As written. |
| 9 | R4 margin and strictness | As written: 0.10 percentage points, strict; the 15% line only; a blank interval fails. |
| 10 | The sensitivity period | As written, with CEF and YE added to the numbers that get paired intervals there. |
| 11 | The names `design` and `test` in the files | As written. The report says "earlier years" and "later years", and for the new numbers it says that the later years are no test (section 0, point 6). |
| 12 | Band by a quotient, other rules by a product | As written. |
| 13 | The count of old-reading hours | The report quotes the counts of this study's set (273, 140 and 210 hours at the three clocks), not the 871 of section 5, which is a count over all estimate hours. |
| 14 | Hard flags of the NEW file | As written: the OLD file's flags only; P_NEW is a bracket row. |
| 15 | The per-year table | As written: every group, at the main line. |
| 16 | Y1 on the long and short clocks | As written; the same holds for YE and CEF (section 4). |
| 17 | Tolerance of the stopping checks | As written: counts exact; six-decimal values equal as strings or at most 1e-6 apart. |
| 18 | Number of draws | As written: all 10,000. Version 4 has about 5,900 paired intervals; the longer run time is accepted. |
| 19 | The counts are the writer's own | Noted. The specification review and the analysts' count checks are their test; the new groups and the fallback hours get expected counts in the same way. |

## 24. Rulings on the specification review, pass 1 (`SPEC_REVIEW_v1.1.md`, 2026-11-29): all 17 accepted

The review of specification version 1.1: ready after changes; 1 blocker, 1 major, 15 minor. The reviewer recounted every new count with code of his own and redid all 11 hand-worked hours; all matched.

| # | Finding | Ruling |
|---|---|---|
| 1 | BLOCKER. The ids of the nine accounting checks could be written two ways | Accepted; the id carries the name of the step. |
| 2 | MAJOR. The specification let CEF become a candidate on R4 alone; this plan (section 11) needs R4 and R6 together | Accepted. A new row states it; the report may call CEF a candidate only when that row says yes. |
| 3 | Minor, but material. The time given to the water of the Little Falls reading | The rule is kept and named: the stamp of the hourly value is taken as the time of the reading, as Y1 does. So YE and Y1 both aim about 22 minutes past the central yardstick and stay like for like in R7 (c). Read the other way, the group "Edwards Ferry says a front is arriving" would hold about 13% fewer hours. The report states this as a limit. |
| 4 to 8 | Minor. What is written on a fallback hour; element-wise minimum and maximum in R; the period of a rise; an empty set; the check file after a stop | Accepted as worded by the reviewer. |
| 9 | Minor. Groups 4 to 6 of section 5 are not fixed at the hour: they come from the rise list, which was built knowing the whole rise | Accepted. The heading of section 5 overstates on this point. No reading uses these groups; the report may not call them fixed at the hour. |
| 10 to 12 | Minor. The limits of section 10 in the report; YE is not a candidate; the written guesses 8 and 9 may be checked | Accepted. |
| 13 | Minor. The specification does not give every number on every group (section 6) | Accepted with the reviewer's small addition: C125 and F0 are also shown on the two Edwards Ferry groups, as description, never to rank the candidates. The other old numbers are not shown on the new groups; the count of paired intervals is 5,472 (the specification's exact count), not about 5,900. |
| 14, 15 | Minor. A count of the hours where the two caps round to the same number (the reviewer's count: 6); one more identity that stops the run | Accepted. |
| 16, 17 | Minor. Wording; numbering | Accepted. |

**The 13 open points of specification version 1.1 (its section 16):** all confirmed as written, with the reviewer's agreement on each. In short: the plan's groups 12 to 14 carry the ids G15 to G17 and five helper groups are added; fallback hours get their own row in R5b; a ratio of exactly 1 is valid and group 12 uses "above 1" strictly; the order of the R6 rules; five labels for R7; three new output files so that the files of version 1.0 keep their shape; which pairs get intervals; a temperature is "known" when the replay has one (it has none before 2020, so the cold-water exponent never applies in the earlier years; a stated limit); the hand-worked hours were worked by program and redone independently; the accounting of the creek split; the identities run over all base rows; "still below" is strict. **Point 14 (finding 3):** confirmed as above.
