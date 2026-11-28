# Plan: did the releases change the app's numbers? A direct test

Plan version 1, 2026-11-28. Draft for the independent audit. Nothing is run before the audit, the rulings on it and the owner's confirmation.

On the owner's word of 2026-11-28: the app did a much better job before November; many small explanations, none convincing; review the version change history and its effects on the app. Facts: `FACTS.md` in this folder (one agent's work; its load-bearing claims are re-checked by the plan auditor, see section 8).

## 0. What the owner should know first

- **The question this plan answers:** is anything the app shows, learns or counts different today from what the code of before November would have produced from the same river data? The answer comes from running both codes on the same data, not from reading release notes.
- **What the fact sheet says so far (one agent's reading of the code history, being re-checked):**
  1. The lines that compute the estimate have not changed since 18 June (v37.0). The exact test values pinned in June have never moved.
  2. Two releases on 9 and 10 November changed the **scoring and the learning**: v37.21 (warm low-water checks are no longer thrown out) and v39.0 (large misses are no longer thrown out; they are counted and learned in limited steps). Before them, 54 of 493 scored estimates had been left out of the accuracy line and of the learning since May, among them 16 of the 24 scored during the October flood.
  3. Several November releases changed **how the browser gets its readings** (10 and 17 November). Before 10 November the browser could show readings that were hours old.
  4. On 13 November USGS rewrote five weeks of Point of Rocks readings in one batch; from one hour to the next the model's main input was 28 to 33% higher.
- **The weak spots, stated first:**
  - The app kept no hourly record of its own numbers before 10 November. "How good was it in October" can only be rebuilt by replay, and the replay is not the live app (hourly values; readings one to two hours old; the scoring moment on an hourly grid).
  - What the owner saw on his own screen was never logged. This plan cannot test it. It can only state what the browser's code did before and after.
  - The test compares the server's code. If the two codes give the same numbers, that settles the server. It does not by itself explain why November felt worse; for that the report must also show the size of the USGS step and of the scoring change in the same units.
- **Nothing in the app changes.** This is analysis only.

## 1. Questions

1. **The estimate.** From the same inputs, does the server code of before November give the same estimate as today's code, hour by hour?
2. **The learning and the scoring.** Replayed over the same record, do the rules of before November (which threw out warm low-water checks and large misses) and today's rules give a different shown number, a different error against the river, and a different accuracy line?
3. **November as it happened.** Fed with the scored estimates the live job actually logged from 11 to 28 November, what would the rules of before November have done: which checks would have been left out, how would the correction have moved, and what would the accuracy line have read?
4. **Sizes, side by side.** How large is each of these in the same units: the effect of the code (questions 1 and 2), the scoring change, and the USGS step of 13 November as the job logged it?

## 2. The code versions compared

Four exports of the server's code (`netlify/functions/`), taken with `git archive` into a scratch folder; nothing is checked out and the working tree is not touched:
- **A, v37.20** (`bfb2da9`): the server code that ran from 2 September to 9 November. This is "before November".
- **B, v37.21** (`573d8eb`, 9 November): the low-water check gated.
- **C, v39.0** (`4dc2ce6`, live 10 November): large misses learned and counted.
- **D, v39.16** (the current code).

The replay tool is the audited one of the clock build (`analysis/clock_build_2026-11-27/tools/replay_clock.mjs`, old clock), pointed at each export. The tool carries its own copy of the validation checks in two forms, "old" and "new"; the audit of this plan must confirm that "old" equals the checks of export A line by line and "new" those of export D, and say what form fits B and C. If an export lacks something the tool needs, the work stops and reports; nothing is patched to make it run.

## 3. What is computed

**Part 1, the estimate (question 1).** Each export's estimate function on every hour of the record (`analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`, 2011-12 to 2026-11-09, the numbers as they stood before USGS's correction), with the corrections switched off, so that only the estimate's own code is compared. Output: for each pair of exports, the number of hours where the raw estimate differs at all, the largest difference, and the first such hour. Expected from the code history: no difference between A, B, C and D.

**Part 2, the rules (question 2).** Two full replays with learning: export A with the "old" checks, export D with the "new" checks; same record, same settings. Compared on the same hours:
- the shown number: D minus A in percent (mean, median, 5th and 95th percentile, share of hours moving 5% or more), over all hours and on hours when Little Falls is rising;
- the error of each against the river on common truths: the measured clock's central truth and the truth at the app's own clock (both as defined in the clock build's specification); mean absolute error, share badly low, share badly high; with intervals from resampling calendar months for the differences;
- **the accuracy line each rule set would have shown:** the average error over the scored estimates that each rule set counts, and the number it leaves out, per year and for 6 May to 9 November 2026 (to set beside the live line, which read 7.28% on 9 November);
- the same for the stretch 8 to 21 October 2026 (the October flood), where the old rules left out 16 of 24.

**Part 3, November as it happened (question 3).** The 32 scored estimates of the live job from 11 to 28 November (`validation_log`), in order, with the correction cells as they stood on 11 November (`bin_snapshot`): put through the checks and the learning step of export A and of export D. Output per scored estimate: left out or counted under each rule set, the correction after it, and the accuracy line. This part is small enough to be checked by hand.

**Part 4, sizes side by side (question 4).** One table in percent of Little Falls: the largest effect of the code from Parts 1 and 2; the effect of the scoring rules on the accuracy line; and the step in the model before correction on 13 and 14 November as the job logged it (from `tick_log`, daily medians, with the Point of Rocks reading and the Little Falls reading beside it).

## 4. How the result will be read (fixed before the numbers)

- **"The estimate did not change"** if Part 1 finds no differing hour. If it finds any, the report lists them and their size; there is no tolerance.
- **"The rules changed what is shown"** only if, in Part 2, the shown number differs by 2% or more on average on some group of hours, or the share of badly-low readings on rising hours differs with an interval that excludes zero. Otherwise: "the rules changed what is counted, not what is shown", with the numbers.
- **"The accuracy line reads differently for the same performance"** if the two counting rules give lines that differ by half a point or more on the same replay.
- Each reading can come out either way. The report gives the numbers whatever the label.

## 5. What can make this wrong

1. The replay is not the live app (hourly medians, readings one to two hours old, an hourly scoring grid; the browser is not replayed at all).
2. The tool's copy of the checks could differ from an export's real checks. That is why the audit compares them line by line, and why Part 3 runs the exports' own functions where they can be called directly.
3. The record used in Parts 1 and 2 ends on 9 November and holds the Point of Rocks numbers from before USGS's correction. That is right for comparing codes (the code does not know the date), and it means Parts 1 and 2 say nothing about the correction itself.
4. Part 3 has 32 scored estimates. It shows what the old rules would have done with them, not what the river would have done.
5. Old code may not run under the current tool without change. If so the plan stops there and reports.
6. A difference found in Part 2 between A and D mixes two releases (v37.21 and v39.0); the replays of B and C in Part 1 do not separate their learning. If Part 2 finds a difference that matters, a follow-up separates them.

## 6. Expected outcomes, written before the run (guesses)

- Part 1: no differing hour between any two exports.
- Part 2: the shown number differs little on most hours (well under 1% on average), more after large misses; the accuracy line under the old counting reads about one point better than under the new on the same replay.
- Part 3: under the old rules four to six of the 32 scored estimates would have been left out (the low-water ones below 1,500 cfs and the two of 27 and 28 November), and the correction would have come back more slowly after 13 November.
- Part 4: the USGS step is about 30 points of the model before correction; the code's effect is zero; the counting rules move the line by about a point.

## 7. Data

All on hand: the hourly record; the replay tool; the job's log since 10 November (`tick_log`, `validation_log`, `bin_snapshot`; read-only, saved with their queries and checksums as in the creek look); the code history in git.

## 8. Verification and roles

- **The plan audit** also re-checks, in git and by its own reading, the three claims of the fact sheet this plan leans on: no change to the estimate's code since v37.0; the pinned test values unchanged since June; what v37.21 and v39.0 changed in the checks and the learning step.
- **The tool:** one agent sets up the exports and the runs; an independent auditor confirms that each run really used the export it claims (checksums of the loaded files), that the checks match the export's code line by line, and that the run of export D reproduces the existing replay of today's code byte for byte.
- **The analysis:** a specification, its review, two analysts who cannot see each other (Python, R), a compare tool, and a third auditor who recomputes Part 3 by hand and Part 4 from the log.
- Orchestrator: plan, rulings, log extracts, synthesis. Tool setup, specification, analysts: Sonnet. Auditors and reviewer: Opus.

## 9. Questions put to the plan auditor

1. Are the three claims of the fact sheet true (section 8)? Re-derive them from git yourself.
2. Is "four exports through the same tool" a sound way to compare the code? What in the tool itself is code of today that would mask a difference (for example a function the tool imports from the export against one it carries itself)?
3. Does the tool's "old" set of checks equal export A's, and "new" export D's? What about B and C?
4. Is the record before 9 November the right data for Parts 1 and 2? Should the weeks after 9 November be added, and from which source?
5. Part 3: is it sound to put 32 logged scored estimates through the old rules, given that under the old rules the corrections, and so the later estimates, would themselves have been different? How should the report say this?
6. Section 4: can each reading come out either way? Are 2%, half a point and "no tolerance" sensible?
7. What does this plan leave out that the owner needs in order to be convinced: the browser, the USGS step, the outage of 16 and 17 November, something else? Is there a smaller test that settles the main question?
8. The strongest argument against doing this at all.
