# Report: creek-fed rises and the truth at Little Falls

2026-11-28. Analysis only; nothing in the app was changed and no result here is a proposal for a change. Plan: `PLAN.md` (version 2, the owner's yes in section 12). Verified: plan audit, specification with two review passes (`ANALYSIS_SPEC.md` 1.2, three clarifications), two analysts whose twenty output files are identical byte for byte (`py/`, `r/`), and a third auditor who rebuilt the main tables with his own code, checked the log extract on all 64 runs and matched 62 readings against the public USGS service (`RESULTS_AUDIT.md`: pass with notes). Record numbers are for the test years 2020-01-01 to 2026-11-09 unless said.

## In one paragraph

On a creek-fed rise a real part of the water at Little Falls never passed Great Falls. Measured at Difficult Run alone, it was about a quarter of the first day's rise on 26 and 27 November, and at the worst hour 37% of the whole Little Falls flow. How much the creeks without a gauge added cannot be said: scaling Difficult Run up by area gave a river at the falls that is impossible, and those cases were thrown out. Against the river at the falls the app's record on rising water looks somewhat better: about a quarter of its too-low readings are creek water in the yardstick, mostly the mild ones; the bad misses are real. And the picture has a second side: on the evening of 26 November the number on the card, held by the cap at 120% of Little Falls, stood 40 to 100% above the flow at the falls for about four hours.

## The weak spot (read first)

1. **There is no gauge at Great Falls.** The flow at the falls is taken as Little Falls minus the creek water that joined below the falls. Of the land that drains there (at most about 130 square miles), only Difficult Run (57.8) and tiny Dead Run (2.05) have a flow gauge.
2. **Only the measured creek is trusted here.** The "floor" case takes off Difficult Run as measured and nothing else. It is the least the below-falls water can be, if its timing is right. Every result below is from this case unless said.
3. **The scaled-up cases are refuted for the event and are not used.** Scaling Difficult Run to all the land below the falls (about 116 or 130 square miles) puts the flow at the falls below the 1,640 cfs the river carried before the storm for 4 to 13 hours, with lows of 497 to 1,171 cfs, at every clock, while every creek above the falls was rising. With the shape of Dead Run the flow at the falls even goes below zero. This refutes scaling by area with this timing on this storm. It does not measure the ungauged creeks, and it does not prove they gave less than Difficult Run.
4. **The timing rests on the measured clock** (the travel time from the clock study, its long and short end). Which clock is right on a creek-fed event is not known.
5. **The event's readings are provisional.** None had been revised between the pull and the audit.

## 1. The checks that can fail, and how they came out

- **The rule that refutes a case on the event** (more than 60 minutes below the flow before the storm): the floor case has 50 minutes, the same at all three clocks. All ten points lie between 7:03 and 9:10 am Eastern on 26 November, before the storm reached Little Falls; on seven or eight of them Little Falls itself was below the reference, which is one high 5-minute reading in an hour that ranged from 1,450 to 1,730 cfs. During the storm the floor case never comes near the line (its lowest flow at the falls after 10 am is about 1,770 cfs). The central and ceiling cases are refuted at every clock (260 to 760 minutes).
- **The volume check on 48 rises of the test years:** the floor case breaks it on none; the central case on 2, the ceiling on 4 or 5.
- **The two placebos** (the creek's own base flow; the creek's flow of two weeks earlier) produce 15 to 25% of what looks like "explained by creek water". Every share below is given net of the larger placebo where it matters.
- **The per-row floor** filtered almost nothing (3 of 294 candidate hours).
- The direction of every comparison "against Little Falls" and "against the falls" is fixed in advance, because creek water is never negative. Only the sizes carry information.

## 2. The event, 26 and 27 November (floor case, central clock; times Eastern)

| When | Creek water as share of Little Falls | The number on the card against Little Falls | Against the flow at the falls |
|---|---|---|---|
| 4 am to 2 pm, 26 Nov | 1 to 17% | 17 to 43% too low | 16 to 38% too low |
| 3 pm | 27% | 20% too low | 9% too high |
| 4 pm to 7 pm | 33 to 37% | within 13% | **51 to 76% too high** (41 to 98% across the three clocks) |
| 8 pm to 11 pm | 12 to 28% | within 5% | 13 to 35% too high (7 to 77% across the clocks) |
| midnight to 10 am, 27 Nov | 2 to 9% | within 9% | 2 to 11% too high |

- **The first ten hours were a real miss.** The app was 16 to 38% too low against the river at the falls as well. Taking the measured creek off changes those hours by a few points only.
- **From 3 pm on 26 November to 10 am on 27 November the cap held the card** (20 hourly runs). In those hours the card shows 120% of the latest Little Falls reading, and Little Falls carried the creek water. So the card stood well above the river at the falls through the evening.
- **The model before the cap was far too high:** 65 to 219% above the flow at the falls from 4 pm to 11 pm (and 68 to 130% above Little Falls from 5 pm on). Nothing can be said about the model from the capped hours beyond that.
- **By volume:** of the rise at Little Falls up to 7 am on 27 November, 24% was Difficult Run water (24 to 26% across the clocks). Up to 7 pm that day, when the water from upstream had arrived, 11%.
- **On the app's own clock** the card reads 16 to 63% too low on every run from 10 pm on 25 November to 5 am on 27 November. That is the long clock of the app's own scoring (clock study), not the river.

## 3. How common is this (the record)

- **On most hours the creek water is small:** half a percent of Little Falls at the median; 10% or more on 1% of all hours.
- **On hours when Little Falls is rising:** 10% or more on one hour in ten, 20% or more on 3%.
- **On the rising limbs of the large creek-fed rises:** 3.5% at the median, 10% or more on a quarter of the hours.
- **Rise by rise:** Difficult Run alone made up at least 10% of the volume of the rise on 14 of 48 rises, and at least 25% on 8. In 2012 to 2019: 3 of 30, and none.
- **The long-run level:** about 0.7% of Little Falls by volume. It is mostly base flow, and the app's learned corrections already carry it.

## 4. Judging the app against the river at the falls (rising water, test years, central clock)

| | Against Little Falls | Against the flow at the falls | Change |
|---|---|---|---|
| The card reads 15% or more too low | 21.3% of hours | 14.7% | −6.7 points (interval −8.7 to −5.0) |
| The card reads 15% or more too high | 3.1% | 6.0% | +2.9 points (interval +1.9 to +4.1) |

- **Of the 953 hours that read badly low against Little Falls:** 656 stay badly low (69%), 291 come within 15% (31%), 3 come within 15% but fail the floor check, 3 turn badly high. Net of the placebos the share that comes within 15% is 26 points on the central clock, and 24 and 21 on the long and short clock.
- **It is mostly the mild misses that go away.** 170 of the 291 were between 15 and 20% low. Of the 128 hours that were 40% or more too low, 9 are explained.
- **And 128 hours that were fine against Little Falls turn badly high** (3.8% of them).
- **The number before the cap** gives the same picture (badly low 19.8% against 13.2%).

**The reading fixed before the numbers: "in between".** The rule asked for a net share of at least 25% in the floor case on all three clocks to call the effect large. It is 25.8, 24.0 and 21.1. On the central clock alone, and with fixed lags of 1 and 3 hours, it would read "large"; with a 5 hour lag, "in between". The label sits on a knife edge and should not be quoted without these numbers. (The rule's "small" branch rests on a refuted case; that does not change the label.) Year by year the net share runs from 12 to 35.

## 5. What this means for the open lead (a rule built on the Little Falls reading and its recent rise)

- Such a rule follows Little Falls, and on a creek-fed rise Little Falls carries water that never passed the falls. Judged only against Little Falls, the rule is partly scored on that water. On the evening of 26 November any number tied to Little Falls stood far above the river at the falls.
- So that lead has to be tested against both truths, on the same hours, with its too-high hours in their own row and its gain reported separately on creek-heavy rises.
- This look does not say the rule is wrong: 69% of the too-low rising hours stay too low against the falls, so most of the problem is real. It also does not say how much of the rule's gain is creek water; that needs its own test.

## 6. Expectations written before the run that did not hold

The central creek water at its peak was 73 to 78% of Little Falls, not a third to a half (that case is refuted). "The app's early misses shrink strongly" held only in the refuted case; in the floor case they barely move. In 2012 to 2019 the median share is 0.9%, just under the 1 to 2% expected. Held: the share on rising hours below 6,000 cfs; the peak of the creek water around midnight UTC; some hours turning too high; the reading "in between", by a hair.

## 7. What may not be said from this look

Any result or range from the scaled-up cases; any amount for the creeks without a gauge; that the measured-creek case was nearly refuted; that the app's too-low readings are mostly creek water; that the app was right about the falls on 26 November; that the effect is "large" or "moderate" as a finding; any judgement of the model from hours when the cap held; that one of the clocks is the right one on the event; anything about creek water that enters above the falls; any scaling, lag or share as a change to the app.

## 8. Where this leaves the open decisions (the orchestrator's reading)

- **Step 2 of the clock plan** (a log-only release, the change, or nothing): the clock is still not the cure for the too-low readings, and this look adds nothing for or against it. If a log-only release is chosen, it should also store Difficult Run beside the truth, so that both truths can be read from the live record.
- **The simple rule built on Little Falls:** worth its own study, with the two truths side by side. Not to be built on what is known today.
- **The cap on a creek-fed rise:** on the evening of 26 November it kept the card within 13% of Little Falls and 40 to 100% above the river at the falls. That is one event with provisional readings and a floor case; it is a reason to look, not a finding about the cap.
- **Scoring the app against "Little Falls minus Difficult Run"** (TODO row A5) is a separate decision with its own plan. This look gives its size: about a quarter of the too-low readings on rising water, mostly the mild ones.
