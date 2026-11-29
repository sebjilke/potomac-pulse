# Plan (version 3): the simple rule built on Little Falls, the cap, and a cap that also reads Edwards Ferry, judged against two yardsticks

2026-11-29. Analysis only. Nothing in the app changes, and no result of this study leads to a build. Version 2 (`PLAN_v2.md`) had the owner's yes on 2026-11-28 (section 16). **Version 3 adds two numbers on the owner's word of 2026-11-29: a cap that also reads Edwards Ferry, and the plain Edwards Ferry estimate scored beside it** (alternatives A and B of the fresh look, `analysis/cap_first_principles_2026-11-28/MEMO.md`, checked independently in `CHECK.md` of that folder). Everything of version 2 stays. What is new is marked **(new in 3)** and listed in section 17. **Nothing is computed before this version has been audited and the owner has said ok to the changes (section 13).**

The owner's words. 2026-11-28: "2. go ahead and study it" (the rule "Little Falls now plus its rise of the last three hours", against both yardsticks), and on the cap: "I still wanna adjust the 120% cap. lay out my oprtions and the evidence so far. I feel it supresses a unvioased estimate of GF". 2026-11-28, about 3:55 pm Eastern, with Edwards Ferry at 18,707 cfs beside a card held at 14,880 by the cap: "Your way of exmining the problem is not leading to resutls. wE need otg e tback tot he starting point. span ioff an entirely new agent to think whetehr the cap really makes sens ein its current form." 2026-11-29, about 11:57 am Eastern, asked "yes or no to a replay of a cap that also reads Edwards Ferry, folded into the study on hold": **"yes, go ahead"**.

Words used here: a **yardstick** is what a number is measured against. Neither yardstick is the real flow at Great Falls; there is no gauge there. A **lower limit** is a rule that keeps the shown number from going below some value (the word "floor" is avoided; it already means two other things in this project). The **lag** is the time water takes from Edwards Ferry to Little Falls; the **clock** is the time from Great Falls to Little Falls.

## 0. What the owner should know first

1. **This is description, not a test.** The rule's numbers against Little Falls are known for every year of the record, and so are the app's against both yardsticks. Both periods are therefore read by the same rule, and a reading counts only if it holds in both. **The only real test is a later check on rises after 2026-11-09 from the app's own log.** By the record's average (86 rises and 21 large rises in about 14 years) the 180 days the log is kept hold about three rises of any size and about one large one. It could be none.
2. **Both yardsticks are built on Little Falls.** A rule that reads Little Falls now is scored on the same gauge a few hours later. Part of that is real skill (a river changes slowly over 2 to 6 hours), part is a built-in advantage. This study takes the measured creek water out of the advantage and cannot take out the rest.
3. **The clocks favour the rule.** The rule carries its rise forward over the measured clock, which is the very moment the main yardstick is read. Today's app learned its corrections against its own, longer clock. So part of any lead of the rule is this mismatch. The app as relearned on the measured clock is shown beside it as a bracket (section 3).
4. **The replay's Little Falls reading is about an hour old; the live job's is 10 to 70 minutes.** That is unkind to the rule.
5. **(new in 3) The Edwards Ferry estimate is built to forecast the main yardstick.** It says: one travel time from now Little Falls will read what it reads now, times the change Edwards Ferry has already shown. Yardstick 1 at the central clock is that very moment. So it starts with a larger built-in advantage than "Little Falls now". Two things take part of it out: the comparison against "Little Falls now" (both lean on the same gauge), and the long and short clocks.
6. **(new in 3) Only the lag is out of sample.** The lag behind both new numbers comes from the 13 rises before 2020, so the later years test it on rises it has not seen. But the form of the rule was chosen on 2026-11-28 by an agent that had the whole record and that evening's rise in front of it, and its first-look numbers on all years are known. The later years are a test of the lag, not of the idea. The real test stays the check on new rises.
7. **(new in 3) The early lag rests on 13 rises and reaches only 12,050 cfs.** Above that flow it is held at its last value (7.05 hours), which is up to 27% longer than the all-years fit gives at 20,000 cfs. The steep fronts the owner cares about are large rises, where the lag is least measured.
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
- C2. Does Edwards Ferry add anything to "Little Falls now"? The Edwards Ferry estimate against "Little Falls now" and against the app, on rising water and over all hours.
- C3. When the cap holds, does the Edwards Ferry ratio sort the hours where the river later was above 120% of Little Falls from those where it was not? (Description.)

## 2. Data (all on disk; nothing is fetched, except for the one event of section 18)

- **Today's app:** `analysis/onset_correction_2026-11-25/replay_L/shadow_L.csv` (the OLD file). Per hour: the number before the cap `u = rawUnc - corrUsed`; the Little Falls reading the run held `L = lfCap`; its age `a`; the shown number; the flow state; the flags. The clock is computed from `lfCap` of this file (it has no `clockQ`; the clock build's check I03 shows the two are equal).
- **The app relearned on the measured clock (bracket only):** `analysis/clock_build_2026-11-27/replay_NEW/shadow_L.csv`.
- **Little Falls at exact times:** `analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`, read by the clock build's rule.
- **Difficult Run, hourly:** `analysis/clock_study_2026-11-27/data/difficult_run_hourly.csv`. No gap is filled.
- **Rises:** the rise list and `units.csv` of the clock build; Difficult Run's share of each rise from the creek look's volume table.
- **Periods:** earlier years 2012-12-01 to 2019-12-31, later years 2020-01-01 to 2026-11-09. A sensitivity row cuts the later years at 2026-06-14, after which the readings are provisional.
- **(new in 3) Edwards Ferry stage, hourly:** column `ef_stage` of the same hourly file as Little Falls, read at exact times by the same rule. No gap is filled.
- **(new in 3) The lag fitted on the rises before 2020:** `analysis/clock_study_2026-11-27/py/fits.csv`, row `LOW_P, pre2020`: 13 rises, 1,400 to 12,050 cfs, `A = 5.268869`, `B = -0.352907` (the R file is identical; audited with that study). `lagE = exp(A + B × ln(Qc))` hours, about 194.2 × Qc^-0.353, where `Qc` is `L` held within 1,400 and 12,050 cfs. That is about 15.1 hours at 1,400 cfs, 11.5 at 3,000, 9.0 at 6,000, 7.5 at 10,000 and 7.05 from 12,050 cfs up (orchestrator's arithmetic from the two coefficients; the specification gives the exact formula). **No fit is made in this study.**
- **(new in 3) The all-years lag, for description rows only:** same file, row `LOW_P, all`: 31 rises, `A = 5.608510`, `B = -0.393546` (about 272.7 × Qc^-0.394), `Qc` within 1,400 and 20,000 cfs. This is the lag the fresh look used and the one behind the measured clock.
- **(new in 3) The split:** the water at Great Falls now passed Edwards Ferry 0.64 of the lag ago; the last stretch takes 0.36 of it. This is the clock study's split by distance, an assumption and not a measurement.
- **(new in 3) The app's two Edwards Ferry laws:** flow = 126 × stage^2.46, or 160 × stage^2.36 in cold water. Which one applies in an hour is decided by the app's own rule, quoted in the specification from `netlify/functions/shared/model.js`.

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
| **YE_all, CEF_all (new in 3)** | the same two with the all-years lag | description only, no reading (the lag is in sample) |

**The Edwards Ferry ratio ρ (new in 3).** For the hour `t`, with the reading `L` of age `a` hours and `lag = lagE(L)`:
- `S1` = the Edwards Ferry stage at `t - 0.64 × lag` (the water that is at Great Falls now);
- `S2` = the Edwards Ferry stage at `t - a - lag` (the water of the Little Falls reading the run holds);
- `ρ = (S1 / S2)^k`, with `k` the exponent of the app's law for that hour (2.46, or 2.36 in cold water).

Both stages are at least 4.5 hours old at the hour of the estimate, so both are in hand; nothing from the future is read. Taking the ratio of two readings of one gauge cancels the level error of the law. If either stage is missing or not above zero, `ρ = 1`: CEF then equals P and YE equals Y0, which is what the app does today. Those hours are counted.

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
14. **(new in 3) The cap's assumption failed** (picked on the outcome: the yardstick is above `1.2 × L`). Description only: on these hours any looser cap looks better by construction. It is shown for two counts: the share of these hours that lie in group 12, and the share on which CEF is still below the yardstick.

Groups 12 to 14 are formed, like groups 1 to 10, after the hours with a reading more than 2 hours old are taken out (section 16, note 1).

## 6. Measures

For every number, group, period, yardstick and clock: the mean absolute error; the average signed error; the shares badly low, badly high and badly off at the 15% line; the same shares at 10% and 25% as sensitivity; and one table per year. For every comparison against P: the paired difference per hour in absolute error and in "badly off", with an interval from resampling calendar months (the clock build's method and fixed draws). **(new in 3)** The same paired difference for YE against Y0.

**The count, stated plainly (new in 3):** 15 numbers, 17 groups, 2 yardsticks, 3 clocks, 2 periods: about 3,100 cells with five measures each, and about 6,100 paired intervals (version 2: about 1,800 and 3,400). With so many, single cells mean little; only the readings of section 7 are read as answers.

## 7. Readings fixed before the numbers

Every reading uses "badly off" (either side, 15%) with its paired interval, and holds only if it holds **in both periods and at all three clocks**.

- **R1, the rule on rising water.** Y1 against P on Little Falls rising hours, against yardstick 2. "Holds up": the whole interval below zero everywhere. "Does not hold up": the whole interval above zero in either period at any clock. Otherwise "unclear".
- **R2, over all hours.** The same for Y0 and for Y1 on all hours. (Largely known already; see section 8.)
- **R3, the creek part (a size).** On Little Falls rising hours, lead = share badly off of P minus that of Y1 (in points of hours). Creek part = lead against yardstick 1 minus lead against yardstick 2. The same is computed with the creek look's second placebo (Difficult Run of 336 hours earlier) in place of the real creek. Net share = (creek part, real, minus creek part, placebo) divided by the lead against yardstick 1. "Mostly creek water" at 50% or more, "mostly real" under 25%, else "in between". Not defined where the lead against yardstick 1 is zero or below.
- **R4 (Part B and, new in 3, Part C), the candidates.** C125, F0 **and CEF (new in 3)** each "qualify" only if, against both yardsticks: on Little Falls rising hours the candidate is badly off less often than P with the whole interval below zero; and on all hours its mean absolute error is not worse than P's by a margin, meaning the upper end of the interval of the difference lies below +0.10 points. Qualifying means "a candidate for the check on new rises". It never means "adjust now". Three candidates are three chances of a lucky pass; the rule of all twelve cells (section 16, note 3) is the guard.
- **R5 (Part B), the owner's claim.** The hours are sorted by what the model claims, `r = u / L`, into the bands below 0.9, 0.9 to 1.0, 1.0 to 1.1, 1.1 to 1.2, 1.2 to 1.3, 1.3 to 1.5, 1.5 to 2.0, and 2.0 and above, for Little Falls rising and not rising. Per band: the hours, the mean and the median of `T / L` for each yardstick `T`, and the share of hours with `T > 1.2 × L`. Reading, for each band above 1.2 with at least 100 hours: take the median claim `r̃` of the band and the point halfway between the cap and that claim, `h = (1.2 + r̃) / 2`. If the median of `T / L` is at or above `h`, the model's number was nearer than the cap: **"the cap holds back a number that was nearer"**. If it is below `h`: **"the cap was nearer"**. Over all such bands: "the cap suppresses", "the cap does its job", or "mixed, by band", with the bands named.
- **R5b (new in 3; C3; description, no label).** On the hours where the cap holds (`u > 1.2 × L`), sorted by the Edwards Ferry ratio into the bands below 1.0, 1.0 to 1.05, 1.05 to 1.10, 1.10 to 1.20, and 1.20 and above: the hours, the median of `u / L`, the median of `T / L` and the share with `T > 1.2 × L`, for each yardstick `T`, period and clock.
- **R6 (new in 3; C1), the Edwards Ferry cap where it acts.** CEF against P on group 12 (the two caps differ), against both yardsticks, in twelve cells (two yardsticks, two periods, three clocks). On these hours the difference in "badly off" is the hours CEF lets through (P within 15%, CEF not) minus the hours it rescues (P badly off, CEF not), as a share. **"Rescues more than it lets through"**: the whole interval below zero in all twelve cells. **"Lets through more than it rescues"**: the whole interval above zero in any cell. Otherwise **"unclear"**. The reading is made only if group 12 holds at least 100 hours in both periods at the central clock; else "too few hours". The difference in absolute error is reported beside it without a label.
- **R7 (new in 3; C2), the Edwards Ferry estimate.** On Little Falls rising hours and on all hours, against yardstick 2, in six cells each (the same figures against yardstick 1 beside them without a label): (a) YE against P, read like R1: "holds up", "does not hold up", "unclear"; (b) YE against Y0: **"Edwards Ferry adds"** (the whole interval below zero everywhere), **"Edwards Ferry does not add"** (the whole interval above zero in either period at any clock), otherwise "unclear". Reading (b) is the one that tells what the upstream gauge contributes, because YE and Y0 share the built-in advantage of the same gauge.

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
| R6 (new in 3) | Can fail either way. Not known. |
| R7 (a) (new in 3) | Can fail in principle; likely "holds up" (first look: mean miss 5.5% on rising hours against 10.7% for the app on other hours, yardstick 1, central clock). |
| R7 (b) (new in 3) | Can fail in principle; **largely known** against yardstick 1 from the first look and its check (all years, all-years lag: median miss on rising hours 2.5% against 6.0%, and still ahead at a shorter and a longer clock). Not known: with the early lag, against yardstick 2, in the later years alone. |
| Group 8 and 9 comparisons | Can go either way. |
| Yardstick 2 against yardstick 1: averages, too-high and too-low shares | Forced. Never read as a finding. |
| With the cap the average is lower than without | Forced, and already known (4.5 and 4.8 points on Little Falls rising hours). Not a result of this study. |
| CEF against P: average, too-high share, too-low share (new in 3) | Forced: CEF is never below P. Never read as a finding. Only the mean absolute error and "badly off" can go either way. |
| Group 14, any looser cap against P (new in 3) | Forced by how the hours are picked. Description only. |
| C110, C130, C140, F1, P_NEW, YE_all, CEF_all | Description. A C110 row may not be reported as "a tighter cap is better". |

**Checks that stop the work on a mismatch**, each on its own declared set of hours: (a) P and N must reproduce the creek look's rows of `B2_errors.csv` on the creek look's set; (b) Y0 and Y1 must reproduce the clock build's columns `mae_other` and `n_low_other` of `new_cap_yardsticks.csv` on the clock build's set (which needs the NEW file's hard flags, for this check only); (c) yardstick 2 must equal the creek look's on every common hour; **(d) (new in 3)** with the fresh look's own definitions (hourly file only, a reading 30 minutes old, the all-years lag as its script has it), the counts of `analysis/cap_first_principles_2026-11-28/ef_ratio_results.txt` must come out exactly: 124,456 hours; the yardstick above today's cap on 1,833; above the Edwards Ferry cap on 1,127; the Edwards Ferry cap looser on 39,416, of which 1,297 with the yardstick above 1.2 × Little Falls. Two independent scripts already agree on these counts, so a mismatch means the analyst reads Edwards Ferry or the lag differently.

**Order of work:** specification with an independent review in two passes; two analysts who cannot see each other (Python standard library, base R); a compare tool; a third auditor with his own implementation and at least five readings against USGS; the report.

## 9. Expected outcomes, written before the run

1. R1: "unclear" or "does not hold up". On the rising limbs of the rises Y1 stays closer than the app at the central and short clocks.
2. R3: "in between".
3. Group 8 (upstream says rising, Little Falls not yet): the app is closer than Y0 and Y1. Group 9: the app's claim comes true less than half the time (the median of `T / L` is below 1.10).
4. R4: C125 does not qualify. F0 qualifies or comes close.
5. R5: "mixed, by band": the band 1.2 to 1.3 reads "the cap holds back a number that was nearer" on rising water at the long clock at least; every band from 1.3 up reads "the cap was nearer".
6. **(new in 3)** R7 (b): "Edwards Ferry adds" on Little Falls rising hours; on all hours "adds" or "unclear". R7 (a): "holds up" on both.
7. **(new in 3)** R6: "unclear". CEF is nearer than P at the long clock and against yardstick 1, and not at the short clock against yardstick 2. R4: CEF does not qualify under the rule of all twelve cells. This is a guess; nothing with the model is known.
8. **(new in 3)** R5b: the share of hours with the yardstick above `1.2 × L` rises from band to band of ρ, and stays below one half even in the band 1.20 and above.
9. **(new in 3)** Group 14: fewer than half of the hours where the assumption failed lie in group 12, and on more than half of those CEF is still below the yardstick.

## 10. What this study cannot show

Whether any number is close to the real flow at Great Falls; anything about creeks without a gauge; how the rule does on the live job's fresher readings; anything the clock does not cover (above 20,000 and below 1,400 cfs it is held at its limits); that any variant should be built. **(new in 3)** Whether the 64 to 36 split of the lag is right (nobody has measured the last stretch); how the Edwards Ferry numbers do when that gauge is iced or faulty (no hour is removed for ice; a faulty stage reading passes straight into ρ); whether the lag above 12,050 cfs is right (the early fit has no rise there); whether the idea holds on rises it has not seen (only the lag is out of sample).

## 11. What each outcome means for the owner

- **R5 "the cap does its job" and no candidate qualifies:** keep the cap; the question is answered on this record.
- **R5 "mixed" or "the cap suppresses" in the low bands, or a candidate qualifies:** that candidate goes to the check on new rises, under its own short plan. That plan has to deal with the log rows already read and with the reserved check of the half-and-half mix (`TODO.md`).
- **R1 "holds up":** the rule becomes a candidate for the same check. Otherwise the lead is closed.
- **(new in 3) CEF qualifies under R4 and R6 reads "rescues more than it lets through":** the Edwards Ferry cap goes to the check on new rises as the leading candidate. **R6 "lets through more than it rescues":** the Edwards Ferry cap is closed in this form, and today's cap stays on this record. **"Unclear":** it stays a lead and is said to be one; nothing is built on it.
- **(new in 3) R7 (b) "Edwards Ferry adds":** the Edwards Ferry estimate becomes a lead for a separate question (a number to hold the card against), under its own plan. It is not a candidate for the card from this study.
- No release follows from this study in any case.

## 12. What may not be said (carried over from the earlier audits)

That a tighter or a looser cap "is better"; that the cap causes the low readings on rises; one-sided shares as a benefit or harm; anything from the scaled-up creek cases; anything from the single rise of October 2026; that the yardstick with the creek taken off is the flow at Great Falls; anything about the live app's cap from a replay. Still valid dead ends: judging a rise by the app's own scoring; conditions scored on a yardstick a relearned version learned against; proposing a new warning on the card.

**(new in 3; from `CHECK.md`)** That the cap's assumption fails "about 21 times a year" as a fact about Great Falls (it is a fact about Little Falls later, on an assumed clock, and it includes creek water from below the falls); that the Edwards Ferry cap or estimate catches creek-fed overshoots; that the Edwards Ferry estimate is shown out of sample (only its lag is); anything general from the one rise of 28 to 29 November; that a result on the hours of group 14 shows a looser cap to be better.

## 13. For the owner to confirm before anything is run (version 3)

Version 2 was confirmed on 2026-11-28 (section 16). Two things are new and need his short ok:

1. **The added method:** the two new numbers of section 3, the groups 12 to 14, the readings R6 and R7, and CEF as a third candidate under R4.
2. **The one event (section 18):** describing the rise of 28 to 29 November needs about 40 rows of the app's own log from the period reserved for the later check of the half-and-half mix. Ok to read them and record them as read?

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
1. Two numbers: YE (the Edwards Ferry estimate) and CEF (the cap that reads Edwards Ferry), and the same two with the all-years lag as description (section 3).
2. Data: Edwards Ferry stage from the hourly file; the lag fitted on the rises before 2020, read from the clock study's audited file. No fit is made here (section 2).
3. Three groups: the two caps differ; Edwards Ferry says a front is arriving; the cap's assumption failed (description) (section 5).
4. Readings: CEF as a third candidate under R4; R6 on the hours where the two caps differ; R7 for the Edwards Ferry estimate against the app and against "Little Falls now"; R5b as a description (section 7).
5. A fourth stopping check against the fresh look's own counts (section 8).
6. Expected outcomes 6 to 9 (section 9), limits (section 10), what follows (section 11), what may not be said (section 12).
7. The rise of 28 to 29 November as a description (section 18).

**What is not changed.** Sections 14 to 16 are the record of version 2 and are kept word for word. No rule of version 2 is altered: R1 to R5, the candidates C125 and F0, the yardsticks, the clocks, the periods, the set of hours and the six notes of section 16 stand as confirmed.

**Three choices the orchestrator made, for the auditor to test (section 19):**
1. **The lag is held at the limits of the rises it was fitted on** (1,400 to 12,050 cfs), as the measured clock is held at its limits. The other way would let the law run on to 20,000 cfs.
2. **The age of the Little Falls reading is taken into account** (`S2` at `t - a - lag`). The fresh look's script read `S2` at `t - lag` with a reading 30 minutes old. In the replay the reading is about an hour old, and Y1 already carries its rise over `clock + a`; leaving the age out would make ρ too small on a rise.
3. **ρ has no upper bound.** The fresh look had none. A faulty Edwards Ferry reading can then make YE wild; CEF can at worst show the model's own number.

**Left out, on purpose.** The fresh look's alternative C (cap on Little Falls minus Difficult Run): it was not part of the proposed step, and yardstick 2 already takes the measured creek off. A band around the Edwards Ferry estimate: the check found no support for the claim that it catches creek-fed overshoots, and it would be a new rule with a new constant. Any setting other than 120% inside CEF: no constant is tuned.

## 18. (new in 3) The rise of 28 to 29 November 2026, as a description of one event

**What it is for.** The owner's observation came from this rise. The record of this study ends on 2026-11-09, so the rise is not in it. It is shown beside the study as one table, with no reading and no label.

**Window, fixed here.** The app's hourly runs from 2026-11-28 12:00 UTC to 2026-11-30 00:00 UTC, plus the three runs before the window that Y1 needs. About 40 rows.

**Data.** (1) Those rows of the app's own log (`tick_log`), by one read-only query, saved as a file together with the text of the query. (2) Public USGS readings of Little Falls, Edwards Ferry and Difficult Run from 2026-11-27 00:00 UTC to 2026-11-30 06:00 UTC, fetched once by a script kept in the folder (public service, no key, no custom header), not before 2026-11-30 06:00 UTC. All of them are provisional.

**What is shown, run by run.** From the log: the shown number (P), the number before the cap (N), the Little Falls reading held and its time. Computed from them and from the readings that were in hand at the run: Y0, Y1, YE, CEF, C125, F0, and YE and CEF with the all-years lag. Against yardstick 1 and yardstick 2 at the three clocks: the error of each number. No average over the event; counts only.

**What it is not.** Not a test: the Edwards Ferry rule was proposed while this rise was running, with its readings in view, so this rise can never count as a test of it. Not general: one rise. Not the replay: the live readings are fresher. The log rows are from the period reserved for the later check of the half-and-half mix; they are recorded as read in `TODO.md`, as the creek look and the version review did.

**Who computes it.** Both analysts, as one more output file, from frozen input files; the third auditor sees it.

## 19. (new in 3) Open points for the auditor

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

1. Independent audit of this version (the changes from version 2). 2. Rulings on it, written into this plan. 3. The owner's short ok (section 13). 4. Specification version 1.1: the 19 open points of version 1.0 ruled on, the new parts added. 5. Independent review of the specification in two passes. 6. Two analysts who cannot see each other (Python standard library, base R), the compare tool. 7. A third auditor with his own implementation and at least five readings against USGS. 8. The report.

Orchestrator: plan, rulings, report. Sonnet: the specification, the two analysts, the compare tool, the fetch script for section 18. Opus: this audit, the specification review, the third audit.
