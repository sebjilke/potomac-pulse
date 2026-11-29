# Report: the simple rule built on Little Falls, the cap, and a cap that also reads Edwards Ferry

2026-11-29. Analysis only; nothing in the app was changed and no release follows. Plan: `PLAN.md` (version 4). Exact arithmetic: `ANALYSIS_SPEC.md` (version 1.3). Results: the fifteen files in `py/` and in `r/`, identical byte for byte. Third audit: `RESULTS_AUDIT.md` (PASS WITH NOTES). Check of this report against the files: `REPORT_CHECK.md` (all 112 numbers right; the wording corrections it asked for are in this text).

**Words.** "Earlier years" are 2012-12-01 to 2019-12-31, "later years" 2020-01-01 to 2026-11-09. "Little Falls later" is Little Falls at the hour of the estimate plus the clock used. The **clock** is the assumed travel time from Great Falls to Little Falls; its long and short ends are 1.23 and 0.30 times it. The **lag** is the travel time from Edwards Ferry to Little Falls. A **range** is a 95% range from resampling whole calendar months. "Badly off" is 15% or more away, on either side. "The cap is acting" means the model's number is above 120% of Little Falls, so the card shows exactly 120%.

## 0. The answer in six lines

1. **The cap that also reads Edwards Ferry did worse than today's cap on the hours where the two differ.** It is closed in this form. Today's cap stays on this record.
2. **The owner's claim, asked directly, is not supported on this record.** When the model said more than 120% of Little Falls, Little Falls a few hours later was typically well below what the model said, and on the typical hour the cap at 120% was nearer than the model's number in every band that could be judged.
3. **None of the three candidates qualified** (the 125% cap, a lower limit at "Little Falls now", the Edwards Ferry cap).
4. **The rule "Little Falls now plus its rise" does not hold up on rising water.** That lead is closed.
5. **The Edwards Ferry estimate is not a lead from this study:** against "Little Falls now plus its rise", the comparison that tells what the upstream gauge adds, the result is unclear. (It also did not beat "Little Falls now"; that comparison says nothing about the upstream gauge.)
6. **None of this is a test.** It is a replay of past years, built with these same years in view, against yardsticks built on Little Falls. The only real test would be a later check on rises after 9 November 2026 from the app's own log. The 180 days the log keeps hold about three rises and one large one on average, and could hold none. No candidate is left for such a check. The rise of 28 to 29 November stays sealed, and one rise alone shows nothing general.

## 1. Weaknesses, first

- **Description, not a test.** The numbers of the old rules were known for these years. The new Edwards Ferry numbers were built with these same years in view, so these years cannot test them: their lag differs from the all-years lag by less than 5% where both are measured, and the idea was formed with the whole record in front of its author. The later years test neither the idea nor, in practice, the lag. The only real test is a later check on rises after 9 November 2026 from the app's own log, which may hold about three rises or none.
- **Neither yardstick is the flow at Great Falls.** There is no gauge there. Yardstick 1 is Little Falls later. Yardstick 2 is the same minus the measured Difficult Run water. A number that reads Little Falls now is scored on the same gauge a few hours later.
- **The clocks favour the simple numbers.** "Little Falls now plus its rise" and the Edwards Ferry estimate both aim at the moment the main yardstick is read. The Edwards Ferry estimate is built to forecast that very moment, so it starts with a larger built-in advantage than "Little Falls now". The app learned against its own, longer clock.
- **A stamp convention.** The second Edwards Ferry reading takes the stamp of the hourly Little Falls value as its time, as the rule does. Both then aim about 22 minutes past the yardstick's moment. Read at the time the hourly value stands for (about 22 minutes after its stamp), the group "Edwards Ferry shows a front" would hold about 13% fewer hours.
- **The replay's Little Falls reading is about an hour old.** The live job's is 10 to 70 minutes old.
- **The Edwards Ferry lag rests on 13 rises** (6 storm rises, 7 small low-water rises; 3 above 6,000 cfs) and is held at 7.05 hours above 12,050 cfs, so above that flow the new numbers look up to about half an hour further ahead than the central clock. Whether the lag above 12,050 cfs is right is unknown. Large rises are where it is least measured. The split of the lag (64 to 36) is an assumption by distance.
- **The Edwards Ferry cap can only show today's number or a higher one.** It could never help where today's cap is too loose, which is on rises fed by creeks below the falls.
- **Not covered:** creeks without a gauge; an iced or faulty Edwards Ferry gauge (no hour was removed for ice, and a faulty stage passes straight into the ratio); flows outside 1,400 to 20,000 cfs, where the clock is held; the live app's fresher readings. The cold-water law never applies in the earlier years, because the replay has no water temperature before 2020.

## 2. What was asked and how it was done

The owner asked for the rule "Little Falls now plus its rise of the last three hours" to be studied against two yardsticks (2026-11-28), said the 120% cap "supresses a unvioased estimate of GF", and, after a fresh agent's memo on the cap, said "yes, go ahead" (2026-11-29) to a replay of a cap that also reads Edwards Ferry.

Every number is computed per hour from the replay of today's app and the hourly gauge record, on one declared set of hours (118,737 at the central clock: 59,487 in the earlier years and 59,250 in the later years). Each number is scored against both yardsticks at three clocks. Every reading rule was fixed before any number was computed, uses "badly off" with its range, and holds only if it holds in both periods and at all three clocks.

**Verification.** Plan audited independently twice (`PLAN_AUDIT.md`, `PLAN_AUDIT_v3.md`); specification reviewed independently in two passes (`SPEC_REVIEW_v1.1.md`, `SPEC_REVIEW_v1.2.md`), with the reviewer's own recount of every new hour count; two analysts who could not see each other (Python, R): 15 of 15 files identical byte for byte, 539 checks passed, none failed; a third auditor with his own program in a third language reproduced all 26,491 result rows exactly and derived every label himself; 9 of 9 hourly values checked against USGS agree (5 Little Falls flows, 4 Edwards Ferry stages, 2013 to 2026).

## 3. Results

### 3.1 The cap that also reads Edwards Ferry (reading R6): closed in this form

The two caps show a different number only when today's cap is acting and Edwards Ferry shows some rise (a ratio above 1): 1,841 hours in the earlier years and 1,993 in the later years (central clock). On every other hour they are the same.

On those hours, against yardstick 2 at the central clock:

| | Earlier years | Later years |
|---|---|---|
| Hours today's card was already badly high (a higher number cannot help there) | 703 | 816 |
| Hours the Edwards Ferry cap let through (today's card within 15%, the new one badly off) | 582 | 551 |
| Hours it rescued (today's card badly off, the new one within 15%) | 31 | 56 |
| Badly off: Edwards Ferry cap minus today's cap, hours in every 100 (plus means worse; 95% range) | +29.9 (25.6 to 34.2) | +24.8 (19.9 to 29.8) |
| Mean absolute error: Edwards Ferry cap minus today's cap, points (plus means worse; 95% range) | +6.4 (5.3 to 7.4) | +6.2 (4.9 to 7.6) |

Both measures have the whole range above zero in all twelve cells (two yardsticks, two periods, three clocks), the long clock included. Label: **"lets through more than it rescues"**. By the plan the Edwards Ferry cap is closed in this form. It did not qualify under R4 either. Source: `readings_ef.csv` rows `R6`; `paired_ef.csv`, group `caps_differ`, pair `CEF-P`.

Description of the same hours (central clock, yardstick 1; `cells_ef.csv`, group `caps_differ`). On these hours the model's number is above 120% of Little Falls, so today's card shows exactly 120%, and Edwards Ferry shows some rise. Today's card was on average 8.1% and 8.2% above Little Falls later, and missed it by 12.4% and 13.3% on average (either side). The Edwards Ferry cap missed by 18.2% and 18.9%, the model's number with no cap by 31.7% and 33.0%. Today's card was already badly high on 568 and 651 of these hours against yardstick 1, and on 703 and 816 against yardstick 2. Today's card was above Little Falls later on average in all twelve cells. This is description; the reading is R6.

### 3.2 The owner's claim (reading R5): "the cap does its job" on this record

The hours were sorted by what the model claimed (its number before the cap divided by Little Falls now). For each band above 1.2 the question was whether Little Falls later was nearer to the model's claim or to the cap. Central clock, Little Falls rising hours, yardstick 1 (`bands.csv`):

| The model claimed | Hours (earlier, later) | Median claim | Little Falls later, median, as a multiple of Little Falls now | Share of hours with Little Falls later above 120% of Little Falls now |
|---|---|---|---|---|
| 120 to 130% | 319, 259 | 1.24, 1.24 | 1.11, 1.13 | 14%, 19% |
| 130 to 150% | 249, 263 | 1.38, 1.38 | 1.17, 1.15 | 40%, 29% |
| 150 to 200% | 173, 186 | 1.69, 1.61 | 1.20, 1.18 | 49%, 45% |
| 200% and above | 100, 65 | 2.53, 2.35 | not judged (too few hours in the later years) | |

In each judged band, in all twelve cells, the median of Little Falls later lay nearer to the cap than to the model's claim: **"the cap was nearer"**. The same holds on hours when Little Falls is not rising; there Little Falls later stood at about 103 to 107% of Little Falls now (medians). Overall label on both: **"the cap does its job"**. Source: `readings.csv` rows `R5`.

What the table also shows, and should be said. In the band 150 to 200%, Little Falls later was above 120% of Little Falls now on 49% and 45% of the hours against yardstick 1, and on 33% and 38% against yardstick 2. On those hours the shown number was below the yardstick, as it must be whenever the yardstick is above the cap. These hours are picked on the outcome, so they cannot show whether a looser cap would be better. On the typical hour Little Falls later stood at about 120% of Little Falls now (medians 1.20 and 1.18), far below the model's claim of 1.69 and 1.61.

### 3.3 The three candidates (reading R4): 0 of 3 qualified

The 125% cap does not qualify (it fails in all twelve cells). The lower limit at "Little Falls now" does not qualify. The Edwards Ferry cap does not qualify, and its own reading R6 says closed. The candidates are not ranked. Source: `readings.csv` and `readings_ef.csv`, rows `R4`.

### 3.4 "Little Falls now plus its rise" (readings R1, R2, R3)

- **R1, on Little Falls rising hours: "does not hold up".** In the later years it was badly off more often than today's app at all three clocks against yardstick 2 (central clock: 10.5 more hours in every 100, range 6.2 to 14.9). In the earlier years there was no clear difference at the central and long clocks, and at the short clock the rule was badly off less often than today's app (3.2 fewer hours in 100, range 0.7 to 5.6). The lead of 2026-11-28 is closed.
- **R2, over all hours: "holds up"**, for "Little Falls now" and for the rule. This was largely known, and the yardstick is the same gauge a few hours later.
- **R3, the creek part: "not defined".** In the later years the rule's lead on rising hours against yardstick 1 is near zero at the central clock and below zero at the long clock, so there is no lead to take a share of. No size may be quoted.

### 3.5 The Edwards Ferry estimate (reading R7): not a lead

All of this is about forecasting Little Falls a few hours ahead, not about Great Falls now, on the hours with a valid Edwards Ferry ratio.

- Against today's app: "unclear" on rising hours; "holds up" over all hours.
- Against "Little Falls now": **"does not beat Little Falls now"**, on rising hours and over all hours. The label is set by the short clock, where the estimate was clearly worse in both periods. The plan had called the opposite outcome "largely known"; that was wrong. This comparison says nothing about what the upstream gauge adds.
- Against "Little Falls now plus its rise" on rising hours, the comparison that tells what the upstream gauge adds: **"unclear"**. The estimate was clearly better at all three clocks in the later years, and in the earlier years only at the long clock. The later years are no test of the Edwards Ferry numbers, and the clocks favour this estimate here more than the rule.

Source: `readings_ef.csv` rows `R7`; `paired_ef.csv`, group `lf_rising_valid_rho`.

### 3.6 Hours when upstream says rising and Little Falls not yet (question A3, description only)

On hours when the app's upstream reading says rising and Little Falls does not show a rise yet (6,801 and 7,030 hours), at the central clock against yardstick 2, the mean absolute error was 7.4% and 8.2% for today's app, 3.1% and 3.8% for "Little Falls now", and 2.9% and 3.9% for the rule (`cells.csv`, group `upstream_rising`). The plan had guessed the app would be closer there. It was further than both simple numbers, in all twelve cells. This is a description on yardsticks built on Little Falls; no reading rests on it.

## 4. The guesses written before the run (plan section 9)

| # | Guess | Outcome |
|---|---|---|
| 1 | R1 "unclear" or "does not hold up"; on the rising limbs of the rises the rule stays closer than the app at the central and short clocks | Came true ("does not hold up"). The second half came true as description: on the rising limbs the rule was badly off less often than the app in all eight cells (central and short clocks); the rising limbs are picked knowing the whole rise, so this is not a reading. |
| 2 | R3 "in between" | Wrong: not defined. |
| 3 | The app is closer than the simple numbers where upstream says rising and Little Falls not yet; the app's claim that the falls are ahead comes true less than half the time | First half wrong (3.6). Second half: the files give medians by band only; from them it came true in 9 of 12 cells and cannot be settled in 3 (later years, where the top band has a median above 1.10). |
| 4 | The 125% cap does not qualify; the lower limit qualifies or comes close | First half true. The lower limit does not qualify; "close" is not a category of the rule. |
| 5 | R5 "mixed, by band" | Wrong: "the cap does its job" in every judged band. The part "every band from 1.3 up: the cap was nearer" came true. |
| 6 | The Edwards Ferry estimate holds up against the app, beats "Little Falls now", and adds on rising hours | Mostly wrong: unclear, does not beat, unclear; it holds up against the app over all hours only. |
| 7 | R6 "unclear", with the Edwards Ferry cap nearer at the long clock against yardstick 1 | Wrong on the label (harm in all twelve cells, long-clock cells included). The parts "not below zero at the short clock against yardstick 2", "the absolute error difference is not wholly below zero everywhere" and "the Edwards Ferry cap does not qualify" came true. |
| 8 | The share of hours with Little Falls later above 120% rises from band to band of the Edwards Ferry ratio and stays below one half | Did not come true (not strictly rising; 52% in the top band in the earlier years against yardstick 1). |
| 9 | Fewer than half of the hours where the cap's assumption failed lie where the two caps differ; on more than half of those the new cap is still below the yardstick | First half true (33 to 45%). Second half wrong (26 to 42%). |

In guesses 4 to 7 the guesses were kinder to the new or looser options than the record was.

## 5. What may not be said

That a looser or a tighter cap "is better"; any ranking of the three candidates, also not that one "came close"; that this is a test, or that the later years test the Edwards Ferry numbers; that either yardstick is the flow at Great Falls; that the Edwards Ferry estimate improves the estimate of Great Falls, or what the upstream gauge adds from the comparison with "Little Falls now"; that the Edwards Ferry cap or estimate catches creek-fed overshoots; any size of the creek part; the forced directions as findings (the Edwards Ferry cap is never below today's, so its average and its too-high share are higher by construction); anything about the live app's cap; "adjust now", a build, or a new warning on the card; anything from a single cell; anything general from one rise.

## 6. What follows

- **The cap:** by the plan (section 11), R5 "the cap does its job" with no candidate qualifying means: keep the cap; the question is answered on this record. No release follows.
- **The Edwards Ferry cap:** closed in this form.
- **"Little Falls now plus its rise":** closed.
- **The sealed rise of 28 to 29 November:** it was kept as the first case of a later check of the candidates. No candidate is left. What happens to the seal is the owner's decision. Whatever is done with it, one rise shows nothing general.
- **Not examined here:** the other side the fresh look named, a cap that is too loose on rises fed by creeks below the falls.

## 7. Files

`PLAN.md` (version 4; versions 1 to 3 kept), `PLAN_AUDIT.md`, `PLAN_AUDIT_v3.md`, `ANALYSIS_SPEC.md` (version 1.3, SHA-256 da93a17c56e6f8552185d58528dc59d1e8f5d5577fb2c58aa3ceb4560d1ef757; versions 1.0 to 1.2 kept), `SPEC_REVIEW_v1.1.md`, `SPEC_REVIEW_v1.2.md`, `py/` and `r/` (drivers, reports, the fifteen output files each), `RESULTS_AUDIT.md`, `REPORT_CHECK.md`, `FACTS.md`. One command rebuilds each set: `python3 -I py/run_all.py` and `Rscript --vanilla r/run_all.R`, from this folder.
