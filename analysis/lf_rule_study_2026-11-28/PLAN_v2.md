# Plan (version 2): the simple rule built on Little Falls, and the cap, judged against two yardsticks

2026-11-28. Analysis only. Nothing in the app changes, and no result of this study leads to a build. Version 1 (`PLAN_v1.md`) was audited independently (`PLAN_AUDIT.md`: ready after changes; 1 blocker, 7 major, 12 minor findings). All 20 findings are accepted; the rulings are in section 14. **Nothing is computed before the owner's yes to this method (section 13).**

The owner's words (2026-11-28): "2. go ahead and study it" (the rule "Little Falls now plus its rise of the last three hours", against both yardsticks), and on the cap: "I still wanna adjust the 120% cap. lay out my oprtions and the evidence so far. I feel it supresses a unvioased estimate of GF". Part A is covered by the first sentence. **Part B (the cap) runs only on his word.**

Words used here: a **yardstick** is what a number is measured against. Neither yardstick is the real flow at Great Falls; there is no gauge there. A **lower limit** is a rule that keeps the shown number from going below some value (the word "floor" is avoided; it already means two other things in this project).

## 0. What the owner should know first

1. **This is description, not a test.** The rule's numbers against Little Falls are known for every year of the record, and so are the app's against both yardsticks. Both periods are therefore read by the same rule, and a reading counts only if it holds in both. **The only real test is a later check on rises after 2026-11-09 from the app's own log.** By the record's average (86 rises and 21 large rises in about 14 years) the 180 days the log is kept hold about three rises of any size and about one large one. It could be none.
2. **Both yardsticks are built on Little Falls.** A rule that reads Little Falls now is scored on the same gauge a few hours later. Part of that is real skill (a river changes slowly over 2 to 6 hours), part is a built-in advantage. This study takes the measured creek water out of the advantage and cannot take out the rest.
3. **The clocks favour the rule.** The rule carries its rise forward over the measured clock, which is the very moment the main yardstick is read. Today's app learned its corrections against its own, longer clock. So part of any lead of the rule is this mismatch. The app as relearned on the measured clock is shown beside it as a bracket (section 3).
4. **The replay's Little Falls reading is about an hour old; the live job's is 10 to 70 minutes.** That is unkind to the rule.

## 1. The questions

**Part A (approved).**
- A1. On the same hours, against each yardstick: how do the app, "Little Falls now" and "Little Falls now plus its rise" compare, with the too-low and the too-high hours in separate columns?
- A2. How much of the rule's lead against Little Falls is creek water in the yardstick? (A size; its direction is forced, section 8.)
- A3. Where does the upstream model earn its keep? On hours when upstream says the river is rising and Little Falls does not show it yet, is the app closer than the rule?

**Part B (only on the owner's word).**
- B1. **The owner's claim, asked directly:** when the model says more than 120% of Little Falls, is the river later really that high?
- B2. Two candidates against today's cap: one looser setting that the owner names (125% if he names none), and a lower limit at "Little Falls now" with the cap kept.

## 2. Data (all on disk; nothing is fetched)

- **Today's app:** `analysis/onset_correction_2026-11-25/replay_L/shadow_L.csv` (the OLD file). Per hour: the number before the cap `u = rawUnc - corrUsed`; the Little Falls reading the run held `L = lfCap`; its age; the shown number; the flow state; the flags. The clock is computed from `lfCap` of this file (it has no `clockQ`; the clock build's check I03 shows the two are equal).
- **The app relearned on the measured clock (bracket only):** `analysis/clock_build_2026-11-27/replay_NEW/shadow_L.csv`.
- **Little Falls at exact times:** `analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`, read by the clock build's rule.
- **Difficult Run, hourly:** `analysis/clock_study_2026-11-27/data/difficult_run_hourly.csv`. No gap is filled.
- **Rises:** the rise list and `units.csv` of the clock build; Difficult Run's share of each rise from the creek look's volume table.
- **Periods:** earlier years 2012-12-01 to 2019-12-31, later years 2020-01-01 to 2026-11-09. A sensitivity row cuts the later years at 2026-06-14, after which the readings are provisional.

**One set of hours (audit finding 1).** An hour is in the study at a given clock when: it has an estimate in the OLD file; both yardsticks are present and in range at that clock; yardstick 2 is above zero; and the hour is not hard-flagged in the OLD file. Every table of this study uses this set, so "the same hours" holds for both yardsticks. The specification states the expected count of every group before the analysts start.

## 3. The numbers compared (per hour; all rounded by `floor(x + 0.5)`)

| Name | What it is | Role |
|---|---|---|
| P | today's app as shown (with the 120% cap) | the reference |
| N | today's app before the cap | Part A and B |
| Y0 | Little Falls now | Part A |
| Y1 | Little Falls now plus its rise, exactly as in the clock build: `L + max(0, ((L - L3) / 3.0) × (clock + a))`. Never below Y0. No cap. | Part A |
| P_NEW | the app relearned on the measured clock, as shown | bracket row only; no reading; "it learned against a yardstick next to the central one" |
| C125 (or the setting the owner names) | `min(u, 1.25 × L)` | Part B candidate |
| F0 | `max(P, Y0)`: today's app, never below Little Falls now | Part B candidate |
| C110, C130, C140, F1 = `max(P, Y1)` | | Part B, description only, no reading |

No other variant. No constant is tuned. The two-way form of the rule and the cap that follows Little Falls' rise are left out (section 14).

## 4. The two yardsticks and the clocks

- **Yardstick 1, Little Falls later:** Little Falls at the exact time `t + c`; `c` is the measured clock (central), with its long end (1.23 × c) and short end (0.30 × c) as two further readings.
- **Yardstick 2, Little Falls later minus the measured creek:** yardstick 1 minus the Difficult Run flow read earlier by its share of the clock (the creek look's "floor" case), at the same three clocks. Only the measured creek is taken off. The creek look's scaled-up cases are refuted and are not used.
- Yardstick 2 is below yardstick 1 on every hour. So against it every number's average is higher, its too-high share higher and its too-low share lower. Only the mean absolute error and "badly off" can go either way.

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

## 6. Measures

For every number, group, period, yardstick and clock: the mean absolute error; the average signed error; the shares badly low, badly high and badly off at the 15% line; the same shares at 10% and 25% as sensitivity; and one table per year. For every comparison against P: the paired difference per hour in absolute error and in "badly off", with an interval from resampling calendar months (the clock build's method and fixed draws).

**The count, stated plainly:** 11 numbers, 14 groups, 2 yardsticks, 3 clocks, 2 periods: about 1,800 cells with five measures each, and about 3,400 paired intervals. With so many, single cells mean little; only the readings of section 7 are read as answers.

## 7. Readings fixed before the numbers

Every reading uses "badly off" (either side, 15%) with its paired interval, and holds only if it holds **in both periods and at all three clocks**.

- **R1, the rule on rising water.** Y1 against P on Little Falls rising hours, against yardstick 2. "Holds up": the whole interval below zero everywhere. "Does not hold up": the whole interval above zero in either period at any clock. Otherwise "unclear".
- **R2, over all hours.** The same for Y0 and for Y1 on all hours. (Largely known already; see section 8.)
- **R3, the creek part (a size).** On Little Falls rising hours, lead = share badly off of P minus that of Y1 (in points of hours). Creek part = lead against yardstick 1 minus lead against yardstick 2. The same is computed with the creek look's second placebo (Difficult Run of 336 hours earlier) in place of the real creek. Net share = (creek part, real, minus creek part, placebo) divided by the lead against yardstick 1. "Mostly creek water" at 50% or more, "mostly real" under 25%, else "in between". Not defined where the lead against yardstick 1 is zero or below.
- **R4 (Part B), the two candidates.** C125 (or the named setting) and F0 each "qualify" only if, against both yardsticks: on Little Falls rising hours the candidate is badly off less often than P with the whole interval below zero; and on all hours its mean absolute error is not worse than P's by a margin, meaning the upper end of the interval of the difference lies below +0.10 points. Qualifying means "a candidate for the check on new rises". It never means "adjust now".
- **R5 (Part B), the owner's claim.** The hours are sorted by what the model claims, `r = u / L`, into the bands below 0.9, 0.9 to 1.0, 1.0 to 1.1, 1.1 to 1.2, 1.2 to 1.3, 1.3 to 1.5, 1.5 to 2.0, and 2.0 and above, for Little Falls rising and not rising. Per band: the hours, the mean and the median of `T / L` for each yardstick `T`, and the share of hours with `T > 1.2 × L`. Reading, for each band above 1.2 with at least 100 hours: take the median claim `r̃` of the band and the point halfway between the cap and that claim, `h = (1.2 + r̃) / 2`. If the median of `T / L` is at or above `h`, the model's number was nearer than the cap: **"the cap holds back a number that was nearer"**. If it is below `h`: **"the cap was nearer"**. Over all such bands: "the cap suppresses", "the cap does its job", or "mixed, by band", with the bands named.

## 8. What can fail, what is forced, what is already known

| Item | Status |
|---|---|
| R1 | Can fail either way. |
| R2 | Can fail in principle; largely known (both yardsticks differ on few hours, and against Little Falls both simple numbers already beat the app over all hours). |
| R3 | Direction forced (the creek part is positive where Y1 is above P). Only its size is read. |
| R4, C125 | Can fail; likely to fail (every looser cap was worse on rising water on the app's clock, and the measured clock is the direction that made them worse). |
| R4, F0 | Can fail either way. Not known. |
| R5 | Can fail either way in the bands just above 1.2. In the high bands "the cap was nearer" is likely (on capped hours as a whole the capped number read 1% high and the uncapped 19% high, app's clock). |
| Group 8 and 9 comparisons | Can go either way. |
| Yardstick 2 against yardstick 1: averages, too-high and too-low shares | Forced. Never read as a finding. |
| With the cap the average is lower than without | Forced, and already known (4.5 and 4.8 points on Little Falls rising hours). Not a result of this study. |
| C110, C130, C140, F1, P_NEW | Description. A C110 row may not be reported as "a tighter cap is better". |

**Checks that stop the work on a mismatch**, each on its own declared set of hours: (a) P and N must reproduce the creek look's rows of `B2_errors.csv` on the creek look's set; (b) Y0 and Y1 must reproduce the clock build's columns `mae_other` and `n_low_other` of `new_cap_yardsticks.csv` on the clock build's set (which needs the NEW file's hard flags, for this check only); (c) yardstick 2 must equal the creek look's on every common hour.

**Order of work:** specification with an independent review in two passes; two analysts who cannot see each other (Python standard library, base R); a compare tool; a third auditor with his own implementation and at least five readings against USGS; the report.

## 9. Expected outcomes, written before the run

1. R1: "unclear" or "does not hold up". On the rising limbs of the rises Y1 stays closer than the app at the central and short clocks.
2. R3: "in between".
3. Group 8 (upstream says rising, Little Falls not yet): the app is closer than Y0 and Y1. Group 9: the app's claim comes true less than half the time (the median of `T / L` is below 1.10).
4. R4: C125 does not qualify. F0 qualifies or comes close.
5. R5: "mixed, by band": the band 1.2 to 1.3 reads "the cap holds back a number that was nearer" on rising water at the long clock at least; every band from 1.3 up reads "the cap was nearer".

## 10. What this study cannot show

Whether any number is close to the real flow at Great Falls; anything about creeks without a gauge; how the rule does on the live job's fresher readings; anything the clock does not cover (above 20,000 and below 1,400 cfs it is held at its limits); that any variant should be built.

## 11. What each outcome means for the owner

- **R5 "the cap does its job" and no candidate qualifies:** keep the cap; the question is answered on this record.
- **R5 "mixed" or "the cap suppresses" in the low bands, or a candidate qualifies:** that candidate goes to the check on new rises, under its own short plan. That plan has to deal with the log rows already read and with the reserved check of the half-and-half mix (`TODO.md`).
- **R1 "holds up":** the rule becomes a candidate for the same check. Otherwise the lead is closed.
- No release follows from this study in any case.

## 12. What may not be said (carried over from the earlier audits)

That a tighter or a looser cap "is better"; that the cap causes the low readings on rises; one-sided shares as a benefit or harm; anything from the scaled-up creek cases; anything from the single rise of October 2026; that the yardstick with the creek taken off is the flow at Great Falls; anything about the live app's cap from a replay. Still valid dead ends: judging a rise by the app's own scoring; conditions scored on a yardstick a relearned version learned against; proposing a new warning on the card.

## 13. For the owner to confirm before anything is run

1. **The method** of sections 2 to 8.
2. **Part B: in or out?** If in, which looser setting is the candidate (125% unless he names another)?
3. **Does a too-high reading cost the same as a too-low one?** The readings above weigh them the same. If not, the rule changes before the run, not after.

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
