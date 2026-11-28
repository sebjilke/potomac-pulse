# Plan (version 1): the simple rule built on Little Falls, judged against two truths

2026-11-28. Analysis only. Nothing in the app changes, and no result of this study leads straight to a build. Written by the orchestrator from the fact sheet `FACTS.md` (same folder). Not yet audited. Nothing is computed before the independent audit, the rulings on it, and the owner's yes to the method.

The owner's words (2026-11-28): "2. go ahead and study it" (the rule "Little Falls now plus its rise of the last three hours", to be judged against both yardsticks), and on the cap: "I still wanna adjust the 120% cap. lay out my oprtions and the evidence so far. I feel it supresses a unvioased estimate of GF". Part A below is covered by his first sentence. **Part B (the cap settings and a floor) is in this plan only as a proposal and runs only on his word.**

## 0. What the owner should know first

1. **This is not a clean test, and it cannot be made one on this record.** The rule's numbers against Little Falls are already known for every year of the record (clock build, section 7 of its report). What is new here is the second yardstick, the too-high side, the signed error, and the cap and floor variants. A design that came out of this would still need rises the record has not seen (the app's own log from 10 November on, under its own plan).
2. **There is no gauge at Great Falls.** Both yardsticks are Little Falls later, one of them minus the measured Difficult Run water. A rule that reads Little Falls now is scored on the same gauge a few hours later. That is partly real skill (a river changes slowly over 2 to 6 hours) and partly a built-in advantage. This study can take the measured creek water out of the advantage. It cannot take out the rest.
3. **The replay is unkind to the rule in one way and kind in another.** Its Little Falls reading is about an hour old, the live job's 10 to 70 minutes (unkind). Its truth is the same gauge (kind).
4. **Expected outcome, written now:** against the flow at the falls the rule looks worse than against Little Falls, because it overshoots and the falls yardstick is lower. See section 9.

## 1. The questions

**Part A (approved).**
- A1. Against each of the two truths, on the same hours: how do the app's number, "Little Falls now" and "Little Falls now plus its rise" compare, with the too-low and the too-high hours in separate columns?
- A2. How much of the rule's gain against Little Falls is still there against the flow at the falls? How much is creek water in the yardstick?
- A3. Where is the app closer than the rule? In particular: the hours when the river at the falls is already rising and Little Falls does not show it yet, which is what the upstream model is for.

**Part B (proposal, only on the owner's word).**
- B1. The cap ladder on today's app (110, 120, 125, 130, 140%, none, and a cap on "Little Falls now plus its rise"), on the measured clock and against both truths, with the average signed error and the size of the misses in separate columns.
- B2. A floor under the app's number ("never below Little Falls now"; "never below Little Falls now plus its rise"), with the cap kept.

## 2. Data (all on disk; nothing is fetched)

- **The app's numbers:** the replay of today's app, `analysis/onset_correction_2026-11-25/replay_L/shadow_L.csv` (the "OLD" file of the clock build; `FACTS.md` 4.2). Today's app is the right subject, because the clock was closed without a change on 2026-11-28. Per hour: the number before the cap `u = rawUnc - corrUsed`, the Little Falls reading the run held `L = lfCap`, its age, the shown number, the flags.
- **Little Falls at exact times:** `analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`, read by the clock build's rule (`FACTS.md` 1.2).
- **Difficult Run, hourly:** `analysis/clock_study_2026-11-27/data/difficult_run_hourly.csv` (`FACTS.md` 3.2). No gap is filled; an hour without a creek value is dropped from the falls comparisons and counted.
- **Rises and creek shares:** the rise list and `units.csv` as in the clock build (`FACTS.md` 1.5).
- **Periods:** 2012-12-01 to 2019-12-31 ("earlier years") and 2020-01-01 to 2026-11-09 ("later years"), as in the clock build. Both are reported; the later years are the stated main period. Neither is unseen for the rule against Little Falls (point 0.1).

## 3. The numbers compared (per hour)

| Name | What it is |
|---|---|
| P | the app as shown (with the 120% cap) |
| N | the app before the cap |
| Y0 | Little Falls now: `floor(L + 0.5)` |
| Y1 | Little Falls now plus its rise, exactly as in the clock build (`FACTS.md` 1.1): `floor(L + max(0, ((L - L3) / 3.0) * (clock + a)) + 0.5)`, with `L3` the reading held three hours of rows earlier, `a` the age of the reading, `clock` the measured central clock. Never below Y0. No cap. |

Part B adds, all built from the same `u`, `L` and Y1:

| Name | What it is |
|---|---|
| C110, C125, C130, C140 | `min(u, f × L)` with f = 1.10, 1.25, 1.30, 1.40 (C120 is P; none is N) |
| CY | `min(u, 1.2 × Y1)`: the cap follows Little Falls' rise |
| F0 | `max(P, Y0)`: the app, never below Little Falls now |
| F1 | `max(P, Y1)`: the app, never below Little Falls now plus its rise |

No other variant is computed. No constant is tuned.

## 4. The two truths and the clock

- **Truth 1, Little Falls later:** Little Falls at the exact time `t + c`, with `c` the measured clock (central), and its long end (1.23 × c) and short end (0.30 × c) as two further readings (`FACTS.md` 1.2).
- **Truth 2, the flow at the falls:** Truth 1 minus the Difficult Run flow read earlier by its share of the clock, the "floor" case of the creek look, at the same three clocks (`FACTS.md` 3.1). Only the measured creek is taken off. The scaled-up cases of the creek look are refuted and are not used.
- Valid hours, the hard flags, the rounding and the reading of a value at an exact time are taken word for word from the two earlier specifications, so that the rows of this study can be checked against theirs.

## 5. Groups of hours (fixed here)

From the clock build, unchanged: all hours; Little Falls rising (10% above six hours earlier); the rising limbs of all rises; the rising limbs of the large rises, and their creek-fed and not creek-fed parts; low water; 12,000 to 20,000 cfs; 20,000 cfs and above.

Added:
- **Creek hours:** the creek look's group (Difficult Run at least 5% of Little Falls at the truth time). Every table on it carries the sentence that the change is large by construction.
- **Not rising:** all hours that are not Little Falls rising. A rule that never goes below the reading can only err high on a recession; this group shows the price.
- **Falls ahead (A3):** hours where Little Falls is not rising by the rule above, and Truth 1 at the central clock is at least 10% above the reading the run held. This group is picked on the outcome, so "Little Falls now" is low on it by construction. It is reported as description only, for one purpose: to see whether the app is closer there, and by how much.

## 6. Measures

For every number of section 3, on every group, period, truth and clock:
- the mean absolute error, the average signed error, the shares badly low (15% or more below), badly high (15% or more above) and badly off (either);
- for every comparison against P, the paired difference per hour of the absolute error and of "badly off", with an interval from resampling calendar months (the clock build's method and its fixed draws);
- A2: the rule's gain over the app against Truth 1 minus its gain against Truth 2, as points and as a share of the first, on Little Falls rising hours and on the rising limbs of the rises.

One-sided shares (badly low alone, badly high alone) are reported and never read as a benefit or a harm of a rule that can only raise or only lower the number.

## 7. Readings fixed before the numbers

All on the later years, on the two-sided measure "badly off", with the paired interval.

- **R1, the rule on rising water.** "Holds up" if Y1 is badly off less often than P against Truth 2 on Little Falls rising hours, with the whole interval below zero, at all three clocks. "Does not hold up" if at any clock the whole interval is above zero. Otherwise "unclear".
- **R2, the rule over all hours.** The same reading on all hours, for Y0 and for Y1.
- **R3, the creek part.** The share of A2 on Little Falls rising hours: "mostly creek water" if 50% or more at all three clocks, "mostly real" if under 25% at all three, otherwise "in between". If the gain against Truth 1 is not above zero at a clock, R3 is "not defined" there.
- **R4 (Part B), a cap setting or a floor.** A variant "qualifies" if, against BOTH truths at the central clock, it is not worse than P on all hours (the interval of the difference in mean absolute error does not lie wholly above zero) and is better than P on Little Falls rising hours on "badly off" (whole interval below zero). A variant that qualifies in the later years but not in the earlier years is reported as "later years only". Qualifying means "worth a check on new rises", never "build it".
- **R5, the owner's claim about the cap.** Reported as the table of average signed errors of P and N on all hours, on Little Falls rising hours and on capped hours, against both truths at three clocks. No label; the numbers answer it.

## 8. Checks that can fail

- **Rows against the earlier studies.** P, N, Y0 and Y1 against Truth 1 must reproduce the creek look's rows for the shown number and the number before the cap (`B2_errors.csv`) and, for Y0 and Y1, the hour counts of the clock build. A mismatch stops the work.
- **The falls truth** must equal the creek look's on every common hour.
- **Placebo for A2 and R3:** the creek look's second placebo (Difficult Run of 336 hours earlier in place of the real one). R3 is reported net of what the placebo produces.
- **Volume and floor checks of the creek look** stay as they are; this study adds no new scenario.
- **A fixed order of work:** specification with an independent review in two passes; two analysts who cannot see each other (Python standard library, base R); a compare tool; a third auditor with his own implementation and at least five readings against USGS; then the report.

## 9. Expected outcomes, written before the run

1. Against Truth 2 every number that leans on Little Falls looks worse than against Truth 1, and Y1 loses more than Y0 (it overshoots most where creeks run).
2. R1: "unclear" or "does not hold up" on Little Falls rising hours; on the rising limbs of the rises Y1 stays closer than the app at the central and short clocks.
3. R2: Y0 and Y1 are badly off less often than the app over all hours, against both truths.
4. R3: "in between".
5. Falls ahead: the app is closer than Y0; Y1 is not clearly closer than the app.
6. Part B: no fixed cap setting qualifies; F0 qualifies or comes close; F1 does not (it inherits Y1's overshoot).
7. R5: with the cap the average is lower than without it by 3 to 5 points on rising hours; on capped hours the number before the cap is far too high against both truths.

## 10. What this study cannot show

- Whether any of these numbers is close to the real flow at Great Falls. Both truths are built on Little Falls.
- Anything about creeks without a gauge.
- How the rule would do on the live job's fresher readings.
- Anything above 20,000 cfs or below 1,400 cfs about the clock (it is held at its limits there).
- That a variant should be built. The rises of this record were known when the variants were written down; the list of large rises ends on 2026-11-09.

## 11. What follows from each outcome

- Whatever comes out: a report to the owner with the tables of sections 6 and 7 and what may not be said.
- If R1 or R4 names something worth pursuing: a separate, short plan for a check on rises after 2026-11-09 from the app's own log. That plan has to deal with the log rows already read (`TODO.md`, the dated row on the half-and-half mix) and with the 180 days the log is kept.
- No release follows from this study.

## 12. Open points for the auditor and the owner

1. Is "Falls ahead" a fair group, given that it is picked on the outcome? Is there a better way to show where the upstream model earns its keep?
2. Should Part B hold fewer variants? Each added variant is one more chance of a lucky pass.
3. Should the rise of 26 to 28 November be scored from the app's own log as a description of one event with fresh readings? It needs log rows of the period reserved for the mix check and a new pull of public USGS readings, so it is left out of version 1.
4. Is R4's use of both truths at the central clock only the right bar, or should it ask for all three clocks?
5. Y1 as defined cannot go below the reading, so it errs high on every recession. A two-way form (the fall carried forward as well) is a different rule. It is not in this plan.

## 13. Roles and cost

Orchestrator: plan, rulings, report. Sonnet: specification, the two analysts, the compare tool. Opus: plan audit, specification review, third audit. About the size of the creek look.
