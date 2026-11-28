# The 120% cap: the owner's options and the evidence so far

2026-11-28. The owner: "I still wanna adjust the 120% cap. lay out my oprtions and the evidence so far. I feel it supresses a unvioased estimate of GF".

**Nothing new was computed for this sheet.** Every number is read from a report or from an output file of two blind analysts that passed its independent audit, or is a plain sum of such numbers and marked "(sum)". Each number names its yardstick. Nothing in the app was changed.

**Version 2, checked twice.** An independent check of version 1 found two wrong statements and ten that needed a qualifier, and pointed to tables the first version had missed (the average signed error with and without the cap, and a ladder of cap settings from 110 to 175%). All are taken up here. The second pass found no wrong number and six sentences that said a little more than the numbers support; they are corrected.

**Three things differ between the sources and are named with every figure:**
- **The clock.** "App's clock" is the app's own travel time, later measured to be 1.7 to 1.9 times the long end of the measurement. "Measured clock" is the clock study's.
- **The app.** The cap study and the creek look score today's app. The clock build's cap table scores the app with its corrections relearned on the measured clock.
- **"Rising".** In the cap study "rising" is the app's own flow state (9,059 hours in 2020 to 2026). In the clock build and the creek look "Little Falls rising" means the Little Falls reading is at least 10% above the one six hours earlier (about 4,400 to 4,500 hours). The cap study has a third, wider group of its own called Little Falls rising (10,302 hours).

## 0. In short

**1. The owner's claim, read off the tables: the average signed error with the cap and without it.** Minus is too low. Test years 2020-01-01 to 2026-11-09, today's app.

| Hours | Yardstick | With the cap | Without the cap |
|---|---|---|---|
| all hours (59,448) | Little Falls, app's clock | −0.4% | +0.4% |
| rising by the app's flow state (9,059) | Little Falls, app's clock | −1.4% | +1.7% |
| Little Falls rising, cap study's group (10,302) | Little Falls, app's clock | −4.4% | −2.0% |
| Little Falls rising (4,464) | Little Falls, measured clock | −5.8% | −1.3% |
| Little Falls rising (4,464) | the flow at the falls, measured clock | −2.5% | +2.3% |
| **the hours on which the cap holds (2,511)** | Little Falls, app's clock | **+0.9%** | **+19.3%** |

- **Where the owner is right.** The cap can only lower the number, so it pulls the average down: by 0.8 points over all hours, by about 2.5 to 5 points on rising water. When Little Falls is rising, the number before the cap is on average nearer to Little Falls than the capped number (−1.3% against −5.8% on the measured clock).
- **Where the evidence goes against him.** On the hours where the cap actually changes the number, the number before the cap reads 19% too high on average and the capped number 1% too high. Against the flow at the falls the two are equally far from zero, on opposite sides (−2.5% and +2.3%).
- **How both can be true (the orchestrator's reading).** The hours without the cap holding are the same in both columns. So, on the app's clock, the near-zero average of the uncapped number on rising water is two errors that cancel: on the rising hours the cap does not touch it reads about 2% low on average, and on the capped rising hours about 24% high (2% high with the cap). The cap removes the second error and leaves the first one in view. On the measured clock this split was not computed.
- **A limit.** The capped hours are picked by "the number before the cap is more than 120% of Little Falls now", so part of its being too high on them is built into the selection.

**2. Closer with the cap than without it.** Mean absolute error with the cap against without, same rows: all hours 5.5% against 5.9%; rising by flow state 8.6% against 10.6%; capped hours 15.0% against 24.4%. On the measured clock, with the corrections relearned (4,397 Little Falls rising hours): 10.7% against 13.5%. In the years 2020 to 2026 the cap is closer on every group of hours checked, on both clocks. In 2012 to 2019 it is closer on most groups and unclear on some (the large rises on the app's clock; low water and one part of the large rises on the measured clock).

**3. A ladder of cap settings already exists** (section 2a): each step looser raises the average on rising water (it must: a looser cap can only raise the number; the average crosses zero near 135 to 140%) and raises the error. On the hours where today's cap holds, 120% is the setting nearest to zero average error (110%: −7.5%; 120%: +0.9%; 125%: +4.4%). All on the app's clock; description only; the hours are picked by today's 120% line.

**4. Most low readings on a rise are not the cap's doing.** Of the rising hours that read badly low (15% or more), the cap holds on 185 of 926 on the app's clock, and on 79 of 953 on the measured clock (109 of 999 and 14 of 858 at its long and short end). No looser setting can raise the others.

**5. So the choice is about what the card should be:** the closest number (the cap as it is), or a number whose average sits nearer to Little Falls when Little Falls is rising, at the price of larger misses and of reading far too high on the hours the cap now holds.

**6. Not computed anywhere:** any cap setting other than "on" and "off" against the flow at the falls; any setting other than "on" and "off" on the measured clock; the signed error on capped hours on the measured clock.

## 1. What the cap is

- The shown number is the smaller of the corrected estimate and 120% of the latest Little Falls reading: `CEILING_RATIO = 1.20` (`src/model/constants.js:136`, `netlify/functions/shared/model.js:502`), applied in `applyGFCorrection` after the learned correction.
- It only lowers. There is no floor.
- The learning does not see it: the corrections learn the raw estimate minus Little Falls (`netlify/functions/scheduled-update.js:1245`; `TODO.md` row A4b; `analysis/cap-mechanism-map-2026-11-10.md`).
- When it holds, the card says so and shows the model's own number (v39.3).
- How often it holds: about 4% of hours in the 15-year replay (cap study section 3; in the clock build's replay of today's clock 4.3% in 2020 to 2026 and 3.7% in 2012 to 2019). In the live job from 14 to 26 November, after USGS rewrote the Point of Rocks readings: 31% of hours (version review). On 26 and 27 November: 20 hourly runs in a row (creek look).

## 2. The evidence, by source

### 2a. The cap study: today's app, Little Falls on the app's own clock (`analysis/cap_study_2026-11-26/REPORT.md`, `py/rule_tables.csv`, `RESULTS_AUDIT.md`: pass with notes)

On a steep rise a truth taken too late is higher, which favours every looser rule. The app's clock is too long, so these figures are, if anything, kind to loosening.

**The ladder, 2020 to 2026** (`py/rule_tables.csv`, arm L, test). The 110, 125, 130, 140 and 175% settings were computed as description and were never candidates.

| Setting | Rising hours (9,059): average | mean abs. error | badly low | badly high | Hours where today's cap holds (2,511): average | mean abs. error |
|---|---|---|---|---|---|---|
| 110% | −3.2% | 8.2% | 11.9% | 2.1% | −7.5% | 14.0% |
| **120% (today)** | −1.4% | 8.6% | 10.2% | 6.4% | +0.9% | 15.0% |
| 125% | −0.9% | 8.9% | 9.8% | 7.8% | +4.4% | 16.2% |
| 130% | −0.5% | 9.0% | 9.7% | 8.9% | +6.9% | 17.2% |
| 135% | −0.1% | 9.2% | 9.4% | 9.6% | +8.8% | 18.0% |
| 140% | +0.1% | 9.3% | 9.2% | 10.1% | +10.2% | 18.6% |
| 150% | +0.5% | 9.5% | 9.0% | 10.5% | +12.3% | 19.5% |
| 175% | +1.0% | 9.9% | 8.9% | 11.0% | +15.1% | 21.0% |
| no cap | +1.7% | 10.6% | 8.8% | 11.4% | +19.3% | 24.4% |

- The two rules that follow Little Falls' own rise of the last 3 or 6 hours are about level with 125 to 130% on rising hours: average −0.4%, mean absolute error 8.9%, badly low 9.3%, badly high 8.6%.
- The years 2012 to 2019 show the same pattern (capped hours: +1.1% with the cap, +20.1% without; rising hours: −1.3% and +1.4%).
- **The ten candidate rules** (fixed caps of 135, 150 and 200%; the two that follow Little Falls' rise; one by the model's own rise; one by the rise at Point of Rocks; none while rising; only from November to March; none at all): each has a higher overall error and more badly-off hours on rising water than today's cap, in both periods (2020 to 2026: +1.2 to +3.5 points, every interval above 0). None qualified. This includes both of the owner's earlier ideas.
- **The 2,511 capped hours by class** (description; the cap study's auditor rules that the one-sided counts of this table may not be read as a benefit or a harm, because a looser rule can only raise the number):

| Without the cap | With the cap | Hours |
|---|---|---|
| within 15% | within 15% | 855 |
| badly high | within 15% | 627 |
| badly high | badly high | 575 |
| within 15% | badly low | 215 |
| badly low | badly low | 163 |
| badly high | badly low | 76 |

  Badly off on either side: 1,029 hours with the cap, 1,441 without (sums). The 215 hours are the owner's case, in the report's words: hours the cap makes read low.
- **The rising limbs of the 13 large rises since 2020 (452 hours):** with the cap the mean error is 21.1%, on average 16.5% too low, badly low on 43.1% of hours and badly high on 3.5%. Without it: 35.6%, on average 11.7% too high, 26.5% and 30.3%. A mild loosening (125 to 135%, or the rule that follows the 3 hour rise) is close to a wash on these hours. See 2b for these hours on the measured clock.
- **The timing of the truth:** with the truth one hour earlier every looser rule is worse by more; one hour later, by less; two hours later the two rules that follow Little Falls' rise come out slightly ahead (−0.33 points). The measured clock is shorter than the app's, which is the "earlier" direction.
- **One rise the other way:** on the single Little-Falls-led large rise (October 2026, 37 hours, on readings USGS has since revised) the looser rules score better than the cap. One rise; no numbers quoted (auditor's ruling).

### 2b. The clock build: the app relearned on the measured clock, Little Falls on the measured clock (`analysis/clock_build_2026-11-27/REPORT.md` section 6, `py/new_cap_yardsticks.csv`, `RESULTS_AUDIT.md`: pass with notes)

Only "cap on" against "cap off" was computed. Test years, central truth:

| Hours | Mean absolute error with the cap | Without | Badly low with | Without |
|---|---|---|---|---|
| all (59,368) | 4.8% | 5.5% | 2,166 | 2,044 |
| Little Falls rising (4,397) | 10.7% | 13.5% | 906 | 840 |
| rising limbs of all rises (2,948) | 11.2% | 18.2% | 488 | 435 |
| rising limbs of the large rises (452) | 14.5% | 43.3% | 114 | 87 |

- The cap is closer on all ten groups of the test years, on all three truths (central, long end, short end), and on eight of ten groups in 2012 to 2019.
- **The cap's cost:** 66 more badly-low rising hours (906 against 840). It can never remove a low reading.
- On the measured clock the large-rise limbs read badly low on 25% of hours with the cap (114 of 452), not 43%. The cap study's large-rise figures were too pessimistic about the cap, as its two notes of 2026-11-27 expected.
- Not in this table: badly-high counts, the signed error, any other setting.

### 2c. The creek look: today's app, scored at the measured clock, against Little Falls and against the flow at the falls (`analysis/creek_look_2026-11-27/REPORT.md`, `py/B2_errors.csv`, `py/B3_transition.csv`, `RESULTS_AUDIT.md`: pass with notes)

The flow at the falls is Little Falls minus the measured Difficult Run water (the "floor" case). It is the nearest thing to a truth for Great Falls that exists, and it is a floor: creeks without a gauge are not taken off. Little Falls rising hours of the test years; the cap holds on 778 of them. Share of hours badly low and badly high, and the average signed error:

| Clock | Number | Against Little Falls: low / high / average | Against the falls: low / high / average |
|---|---|---|---|
| central (4,464) | with the cap | 21.3% / 3.1% / −5.8% | 14.7% / 6.0% / −2.5% |
| central | before the cap | 19.8% / 11.7% / −1.3% | 13.2% / 13.8% / +2.3% |
| long (4,476) | with the cap | 22.3% / 2.6% / −6.5% | 15.6% / 5.3% / −3.2% |
| long | before the cap | 20.2% / 10.0% / −2.2% | 13.7% / 12.2% / +1.4% |
| short (4,470) | with the cap | 19.2% / 6.7% / −3.3% | 13.6% / 13.3% / +0.3% |
| short | before the cap | 19.0% / 16.6% / +1.7% | 13.4% / 20.0% / +5.6% |

- **It depends on the clock.** On the central and long clocks the capped number leans low against the falls and the uncapped number is about balanced. On the short clock it is the other way round: the capped number is balanced and the uncapped one leans high.
- Badly off on either side, central clock (sums): against Little Falls 24.4% with the cap and 31.5% without; against the falls 20.7% and 27.0%.
- **The evening of 26 November, central clock:** the card, held by the cap, stood 51 to 76% above the flow at the falls from 4 pm to 7 pm Eastern (41 to 98% across the three clocks). The model before the cap stood 65 to 219% above it from 4 pm to 11 pm. This is one event on provisional readings in the floor case: a reason to look, not a finding about the cap, and nothing can be said about the model from capped hours beyond that it was far too high.
- The first ten hours of that rise the card read 16 to 38% low against the falls. The cap did not hold then; the model itself was low.

### 2d. The live job in November (`analysis/version_review_2026-11-28/REPORT.md`, pass with notes)

After USGS's rewrite of 13 November the model before the cap stood 20 to 35% above Little Falls at steady low water, where Little Falls and Great Falls carry nearly the same flow. The cap held the card at 120%.

## 3. The options

| | Option | What the evidence says |
|---|---|---|
| A | **Keep 120%.** | Closer to Little Falls than no cap on every group of hours checked in 2020 to 2026, on both clocks. On the hours it holds, the setting with the smallest average error. It pulls the average on rising water down by about 2.5 to 5 points. |
| B | **Loosen to a fixed setting, 125 to 140%.** | The ladder of 2a is the price list, on the app's clock: 125% moves the rising-water average from −1.4% to −0.9%, costs 0.2 points of mean error on rising hours and 1.0 point more badly-off rising hours, and reads +4.4% high on the hours where today's cap holds. 140% brings the rising-water average to zero, costs 0.7 points and 2.7 points on rising hours, and reads +10% high on the hours where today's cap holds. Not computed on the measured clock or against the falls. |
| B2 | **A cap that follows Little Falls' own rise.** | The mildest of the ten rules tested, about level with 125 to 130%. One of the owner's earlier ideas. Same gaps as B. |
| C | **Tighten (110%).** | Description only: closer on ordinary and rising hours, worse on the large rises, and −7.5% on the hours where today's cap holds. Goes against the owner's wish. |
| D | **Add a floor under the number and leave the cap.** | On the measured clock about eleven in twelve badly-low rising hours are not capped, so no cap setting reaches them. A floor tied to Little Falls would aim at them. It has not been studied, and it is not part of the study started today, which examines a stand-alone rule ("Little Falls now plus its rise", with no cap). `TODO.md` row 36 is an older, related idea at low water. It would be an added arm and needs the owner's word. |
| E | **Put the cap settings (and a floor, if wanted) into the study started today** and decide afterwards: each setting on the same hours, against both yardsticks, on the measured clock, with the average and the size of the misses in separate columns. | Closes the three gaps of point 6. Analysis only. |

**The orchestrator's recommendation: E, with the ladder of B, B2 and a floor arm (D) inside it. No change to the cap on today's evidence.** If the owner wants to act without waiting, the mildest step the existing tables support is 125% or the rule that follows Little Falls' rise, at the price given in B, and untested on the measured clock and against the falls. The orchestrator's expectation, not a result: both would look somewhat worse there, because an earlier truth made every looser rule look worse in the cap study.

Any change of the cap is a change to the shown number and follows the project's protocol for code changes; it ships only on the owner's explicit word.

## 4. What may not be said from this sheet

- That a tighter or a looser cap "is better". No setting other than the ten candidates was tested with a rule fixed in advance; the ladder is description.
- That the cap causes the app to read low on rises (most badly-low rising hours are not capped).
- That the model before the cap is unbiased, or biased, as a general statement. Its average depends on the group of hours, the clock and the yardstick (the table of point 1).
- The one-sided counts (badly low only, or badly high only) or the class table as a benefit or a harm of any setting.
- That the flow at the falls is known (only the measured creek is taken off).
- Anything about a setting other than on and off against the falls or on the measured clock (not computed).
- Anything from the single rise of October 2026, or about the cap from the evening of 26 November.
- Anything about the live app's cap from the replays (their Little Falls reading is one to two hours old; the live one is fresher).
