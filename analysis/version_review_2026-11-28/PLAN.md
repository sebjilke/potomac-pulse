# Plan: what changed in November? The versions, the USGS numbers, the learning

Plan version 2, 2026-11-28. Version 1 is kept as `PLAN_v1.md`. The independent audit is `PLAN_AUDIT.md` (verdict "proceed after changes": 3 blockers, 8 major, 3 minor). Section 9 holds the ruling on each. Nothing more is run before the owner's confirmation (section 10).

On the owner's word of 2026-11-28: the app did a much better job before November; many small explanations, none convincing; review the version change history and its effects on the app. Facts: `FACTS.md` (release table, code history) as re-checked by the plan audit (`PLAN_AUDIT.md`, part A).

## 0. What the owner should know first

- **The code question is settled.** The plan auditor ran the server's estimate code as it stood from 2 September to 9 November (v37.20) and as it stands today (v39.16) on the same river data: 126,042 hours from 2011 to 9 November, with no corrections and with the live corrections of 10 November. **Not one hour differs.** A reading of every release since June line by line, and the earlier study's byte comparison of the mid-November versions, say the same. So version 1's main question is answered, and a second "the code did not change" would not convince anyone by itself.
- **What this plan now tests is "what did change".** The estimate depends on three things: the code (unchanged), the readings it is given, and the corrections it has learned. On 13 November USGS rewrote five weeks of Point of Rocks readings; the job saw its main input go from 1,420 to 1,780 cfs (+25%) between two runs. The test: replay October and November with today's code twice, once with the Point of Rocks numbers as the app saw them and once as if the corrected numbers had been there all along. If the bad fortnight is absent in the second replay, the step in the data caused it. If it is still there, it did not.
- **And why it lasted ten days:** the path of the learned correction after the step, cell by cell.
- **What the two November releases of the rules did** (v37.21 on 9 November, v39.0 on 10 November) is small and is measured exactly on November's own scored estimates. A correction of version 1 and of what the owner was told: the estimates that used to be thrown out were not "the worst misses"; they were those far from their cell's usual error, and 21 of 35 were off by less than 15%. "16 of 24" were the checks of 14 to 18 October, the recession after the flood; counting every check left out during the whole flood would have moved the accuracy line by 0.17 points.
- **The weak spots, stated first:**
  - There is no hourly record of the app's own numbers before 10 November. October can only be replayed, and a replay is not the live app (hourly values, readings one to two hours old, an hourly scoring grid, corrections learned since 2011 and not since 6 May).
  - "As if the corrected numbers had been there all along" is a world that never existed. USGS's corrected record is itself provisional.
  - What the owner saw on his own screen was never logged. The browser changed on 10, 12 and 17 November in ways that can alter the number on screen; this plan lists those changes from the code and cannot test them.
- **Nothing in the app changes.** Analysis only.

## 1. Questions

1. **The code.** Settled (section 0). The auditor's comparison is saved in this folder and re-run by a second party, so that the result does not rest on one run.
2. **The step.** With today's code, what does the app show from 8 October to 28 November under (S) the Point of Rocks numbers as the app saw them and (R) the corrected numbers all along?
3. **The ten days.** After the step, how did the correction move in each cell, how many scored estimates did each cell get, and what did the outage of 16 and 17 November cost?
4. **The rules.** Put through the rules of before November, what would have happened to the scored estimates the live job logged from 11 to 28 November: how many left out, what correction, what number shown?
5. **The screen.** Which releases changed the number on screen or how it reads, as facts from the code.

Not in this plan (offered, run only on the owner's wish): the old rules against today's over the whole 15 years. Their live effect so far is close to zero (no estimate had been learned through the new outlier rule by 22 November).

## 2. Data

- **As the app saw it (S):** the hourly record on hand (`analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`, fetched 10 November, so it holds the Point of Rocks numbers from before the correction, to 9 November); from 10 November the readings the job logged hour by hour (`tick_log`), which carry the old numbers until the run of 13 November 19:00 UTC and the corrected ones after.
- **Corrected all along (R):** the same, with Point of Rocks from 8 October taken from USGS's corrected record (the earlier study's frozen pulls to about 22 November; a new read-only pull from the public USGS service for the days after, and for the other gauges from 10 November on, with no key and nothing but gauge numbers, parameter codes and dates in the request).
- **The job's log:** `tick_log`, `validation_log`, `bin_snapshot` to the hour of the export, by read-only queries saved with the files.
- All input files get checksums; every built file has its script.

## 3. What is computed

**Part 1, the code (recorded, re-run).** The auditor's comparison script is copied into this folder; a second party runs it again and saves the output: for exports A (`bfb2da9`) and D (current) the number of hours where any returned field differs. Expected: none.

**Part 5, the step (the main part).** The audited replay tool of the clock build (today's code, today's clock), run twice over the whole record, on input files S and R. The two files are identical before 8 October, so both runs share their history and their learned state up to that hour. Output, per day from 8 October to 28 November and per stretch (8 October to 13 November; 14 to 26 November; 27 and 28 November):
- the number shown and the model before correction, as percent of Little Falls at the same hour and against Little Falls at the measured clock's central truth, under S and under R;
- the applied correction and the three low-water cells' learned values over time, under S and under R, with the scored estimates each cell received;
- the number of hourly runs lost in the outage of 16 and 17 November and the scored estimates that fell in it.

**A check that can fail, before any reading:** from 10 November the replay under S is set beside what the live job logged. The model before correction must agree with the logged value within 3% at the median over the logged hours. If it does not, the replay does not describe the live app and no conclusion is drawn from it.

**Part 3, November under the old rules (exact).** The estimates, their timing and their raw errors do not depend on the corrections, so the same estimates would have been scored at the same times under any rules. In order, with the correction cells as they stood at the first snapshot (11 November 03:00 UTC), each scored estimate of the live job is put through the checks and the learning step of export A (the rules of before November) and of export D (today's). Per scored estimate: left out or counted, the correction after it, and the number that would have been shown at every hourly run (from the logged model value, the flow state and the Little Falls reading of that run). Wording fixed now: "the same estimates, scored at the same times; under the old rules this many would have been left out, the correction would have read X, the number shown Y."

**Part 4, the screen (facts, untested).** From the code: v39.1 (before it, a saved copy of the readings was served first and the page refreshed every 15 minutes; after it, fresh readings), v39.7 (the page no longer waits for the learned corrections; if that call takes more than 10 seconds an uncorrected number is shown until it arrives), v39.13 (the browser's readings come through the app's own function); and the changes in how it reads: v39.0 (unusual points drawn solid in the 7-day chart and widening its scale), v39.1 (the age of the readings shown in colour), v39.3 (the cap note prints the model's number before the cap), v39.8 (one notice box).

## 4. How the result will be read (fixed before the numbers)

For the stretch 14 to 26 November, the mean absolute error of the number shown against Little Falls at the same hour, under S and under R:
- **"The step in the USGS numbers caused the bad fortnight"** if the error under R is less than half the error under S, and the fidelity check of Part 5 passes.
- **"The step did not cause it"** if the error under R is at least four fifths of the error under S.
- **In between** otherwise, with the numbers and no stronger label.

Each reading can come out. Part 3 gets no label: its numbers are reported as they are, and its direction for the accuracy line is known in advance (rules that leave estimates out can only make the line read better; only the size is open).

## 5. What can make this wrong

1. The replay is not the live app; the fidelity check measures by how much from 10 November on, and nothing measures it before.
2. The replay's corrections were learned since 2011; the live app's since 6 May. The comparison of S and R holds this equal on both sides, but the level of the error can differ from what the app showed.
3. "Corrected all along" uses a record USGS may revise again.
4. From 10 November the as-seen file takes one logged reading per hour where the record before it holds hourly medians.
5. Part 3 starts from a snapshot of the cells; scored estimates between the snapshot and the first of the series are handled explicitly and counted.
6. The browser is not tested at all.

## 6. Expected outcomes, written before the run (guesses)

- Part 1: no differing hour.
- Part 5: under S the error of the number shown is about 5% before 13 November and 12 to 18% from 14 to 26 November; under R it stays between 4 and 8% throughout, so the reading is "the step caused it". Under S the three low-water cells take about ten days to rise by 350 to 450 cfs, with about two scored estimates a day between them.
- Part 3: under the old rules four to eight of the scored estimates would have been left out (those below 1,500 cfs and those of 27 and 28 November), and the correction would have come back more slowly.
- The fidelity check passes.

## 7. Verification and roles

- **Part 1:** the script re-run by a second party; no analysts.
- **Part 5:** one agent builds the two input files and runs the tool; an independent auditor checks the assembly (the hour of the switch, the checksums of every source, that S and R differ only in Point of Rocks from 8 October, that the tool is the audited one and its run on the existing input reproduces the existing replay byte for byte) and at least five of the newly pulled readings against the public USGS service. The daily tables are computed twice, blind, in Python and R, from a short specification with its own review.
- **Part 3:** computed by a script that calls the functions of the two exports directly; recomputed by hand for at least five scored estimates by the third auditor.
- Orchestrator: plan, rulings, log extracts, synthesis. Builders and analysts: Sonnet. Auditors and reviewer: Opus.

## 8. What this plan does not do

It does not change the app. It does not test the browser. It does not show what October looked like on the owner's screen. It does not compare the rules over 15 years.

## 9. Rulings on the audit (`PLAN_AUDIT.md`)

| Finding | Ruling | Where |
|---|---|---|
| Part A (the facts): the estimate's code unchanged, shown by running four exports on 126,042 hours; the pinned values unchanged; what v37.21 and v39.0 changed; the browser before 10 November; "54 of 493" right, "16 of 24" wrong as used | **Taken over as the auditor found them.** The direct run replaces the pinned values as the evidence | 0, 1, 3 |
| F1 (blocker): the tool cannot run the old exports, and old checks on today's tree are a hybrid | **Accepted.** No old export is run through the tool. Part 1 is the direct comparison; Part 3 calls the exports' own functions; the 15-year comparison of the rules is not in this plan | 1, 3 |
| F2 (blocker): the plan answered a settled question and left out what changed | **Accepted.** The step replay is the main part; the learning path is reported | 0, 1, 3 |
| F3 (blocker): "16 of 24" has the wrong window | **Accepted,** and corrected to the owner | 0 |
| F4: most effort went to rules that have hardly acted live | **Accepted.** That part is dropped from this plan and offered separately | 1 |
| F5: exports B and C add nothing | **Accepted.** A and D only | 3 |
| F6: Part 3 can be exact; say what is exact; give the source of the scored estimates | **Accepted** | 2, 3 |
| F7: the reading rules | **Accepted.** New rules on the step replay; no label on Part 3; the one-sided direction stated | 4 |
| F8: the browser and display changes as facts | **Accepted** | 3 (Part 4) |
| F9: the size of the step | **Accepted.** 1,420 to 1,780 cfs between two runs (+25%); the correction of the 10 to 13 November readings was 28 to 33% | 0 |
| F10: the outage and the one-cell reset | **Accepted.** The outage's cost is counted; the reset of 10 November touched a cell far above November's flows | 3 |
| F11: verification oversized in the wrong place | **Accepted.** Effort goes to the input assembly; analysts only re-compute the daily tables; a read-only pull allows the USGS spot check | 7 |
| F12: the tool's copy of the checks | **Noted;** the tool's checks are not used for old rules here | 3 |

The auditor's strongest argument (the code question is closed; ask the owner which number he compared; run the step replay if he wants it) is followed: the owner has been asked, and this plan is the step replay.

## 10. For the owner to confirm before anything more is run

1. **The main test:** October and November replayed with today's code, once with the Point of Rocks numbers as the app saw them and once with the corrected numbers all along; read by the rule of section 4.
2. **The small exact test:** November's own scored estimates under the rules of before November.
3. **A read-only pull from the public USGS service** for the days since 22 November.
4. **Not now:** the old rules against today's over 15 years.

A plain yes confirms all four as written.

## 11. The owner's confirmation (2026-11-28, about 8:20 am Eastern; recorded 8:34 am)

The owner's words on the four points of section 10: "1. yes". Asked which number had looked better before November (the Great Falls number on the card, the accuracy line and chart, or both), he answered: "the GF number".

- The four points are confirmed as written: the step replay read by the rule of section 4; November's scored estimates under the rules of before November; a read-only pull from the public USGS service; and, not now, the old rules over 15 years.
- Because it was the number on the card: the card uses the same estimate code and the server's learned corrections, so the step replay speaks to it. What the replay cannot show is how fresh the readings on the owner's device were before 10 November (Part 4 lists the browser changes as facts).
- The work started at once: the job's log was exported read-only and frozen with checksums, and two builders were started (the inputs and the two replays; the code comparison and the old rules).
