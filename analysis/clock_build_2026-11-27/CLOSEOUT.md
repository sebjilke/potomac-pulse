# The clock from Great Falls to Little Falls: closed without a change

2026-11-28. This note is the place to start if the problem comes up again. It states the decision, what stays unfixed, why it was closed, when to reopen it, and how to pick the work up. Nothing in the app was changed by any of this work.

## 1. The decision

The owner, 2026-11-28, about 10:20 am Eastern, in answer to the recommendation "Clock, step 2: do nothing and close it": **"1. ok. make sure its well documented, so we can pick up frm there if that prob comes up again"**.

So step 2 of the build plan (`PLAN.md` section 1) is closed with choice (c), nothing: no log-only release (2a) and no change of the clock (2b). The app keeps today's clock.

## 2. What the problem is, and that it is still there

**Known and accepted, not fixed: the app's clock from Great Falls to Little Falls is too long.**

- That clock sets the moment at which an estimate is compared with Little Falls. It is a 1961 dye measurement times 0.80 with an assumed 25% share for this leg (`TODO.md` row D28).
- On runs where the lookup of the past Point of Rocks reading does not converge (typical on a rise), the clock is computed from that reading's flow of about a day earlier, not from the river's flow now (`TODO.md` row D28 names `scheduled-update.js:953-972`).
- Measured (clock study, `analysis/clock_study_2026-11-27/REPORT.md`, third auditor: pass with notes): Great Falls to Little Falls is at most 6 to 7 hours at 1,500 to 2,000 cfs, 4 to 5 hours at 3,000 to 5,000 cfs, and 3 to 3.5 hours at 7,500 to 10,000 cfs. The app used 10.6 hours (low water), 7.9 hours (rising below 6,000 cfs) and 6.1 hours (6,000 to 12,000 cfs). That is 1.7 to 1.9 times the long end of the measurement.
- Not measured: 12,000 cfs and above. The split of the measured Edwards Ferry to Little Falls time by distance is an assumption.

**What the clock feeds in the app** (the full list with a decision for each is `PLAN.md` section 4): the moment each estimate is scored, and through it the accuracy line, the "reading low" note, and the pairs the corrections learn from; the "Great Falls to Little Falls" line in the header and the inputs panel. The 48 hour forecast uses the same 1961 formula for its own time shift but is not fed by the due time; under the plan it would have kept its old offsets (`PLAN.md` section 4).

## 3. Why it was closed: changing the clock moves little

Step 1 of the plan replayed the app over 15 years with the measured clock (`REPORT.md`; two analysts identical byte for byte; third auditor: pass with notes, `RESULTS_AUDIT.md`). Test years 2020-01-01 to 2026-11-09.

| What | Today's clock | Measured clock |
|---|---|---|
| Badly low (15% or more) while Little Falls is rising, central truth | 21.4% (943 of 4,397) | 20.6% (906) |
| The same, long-end truth | 22.5% | 21.7% |
| The same, short-end truth | 19.0% | 17.3% |
| Scored estimates per day | 3.9 | 6.5 |
| Hours on which the cap holds the number | 4.3% | 3.8% |

- The difference in badly-low readings cannot be told apart from zero on the central and long-end truths (intervals −2.0 to +0.2 and −2.2 to +0.5 points); only on the short-end truth (−3.0 to −0.4).
- The shown number moves by +0.4% on average; 9.5% of hours move by 5% or more.
- The learning stays healthy (all four stop rules pass; the largest ratio is 1.15 against a limit of 1.5).
- Seven of the expectations written before the run did not hold (`REPORT.md` section 8 lists them; `PLAN.md` section 14 says eight, which counts one mixed item of `RESULTS_AUDIT.md` section 7 as well).
- **Reading: the clock is not the cure for readings that are too low on a rise.** The change would be a major version that alters how often the app scores itself (1.67 times as often), for a gain that cannot be told from zero on two of three truths.

## 4. Why not the log-only release (the orchestrator's reason; the owner said "ok" to the recommendation)

A log-only release would have stored and scored each estimate on both clocks. It was not recommended because what it would record can be rebuilt afterwards, closely though not identically:

- Each hourly run already stores, in `tick_log`: the shown number and its time (`final`), the number before the cap (`corr.unc`), the cap limit and whether it held (`ceil`), the raw estimate (`raw`), the readings the run held (`in`; `in.lf` holds the Little Falls value and its reading time), and the due time on today's clock (`due`) (`netlify/functions/scheduled-update.js`, function `buildTickRecord` from line 2798, these fields at lines 2828 and 2864 to 2869).
- Little Falls at any later moment is in USGS's public archive.
- So "how would this estimate have scored on the measured clock" can be computed for any logged hour.

**Four limits of that rebuild:**
1. `tick_log` rows are kept 180 days (`LOG_RETENTION_DAYS`, `scheduled-update.js:2369`). A rebuild reaches back 180 days unless the rows were exported earlier. The log starts on 2026-11-10 21:00 UTC. One export already exists: the 452 rows from 10 to 28 November in `analysis/version_review_2026-11-28/data/raw/supabase/tick_log.json`.
2. USGS revises its archive (the batch rewrite of Point of Rocks on 2026-11-13; three Little Falls values adjusted by about 1% in the cap study's audit). A later rebuild scores against the revised values, not against what a live release would have seen at the time.
3. The live job scores at the first hourly run after the due time, with the latest reading it holds then (`TOOL_AUDIT.md`). A rebuild reads the truth at the exact time. The two are close, not identical.
4. What the corrections would have learned on the measured clock in live operation is not in any log. That needs the replay tool (section 6).

## 5. When to reopen (the orchestrator's reading, not the owner's words)

1. **A new rule is to be accepted or rejected on the app's own scoring on rising water** (the accuracy line, the `validation_log` pairs). The too-long clock distorts exactly those.
2. **The accuracy line or the "reading low" note is questioned on a rise again.**
3. **A release touches the due time for another reason.** Then the measured clock can ride along at little extra cost.
4. **A measurement at 12,000 cfs and above, or below 1,400 cfs, becomes available.** The clock is held at its limits there.
5. **The Little Falls rule study (started 2026-11-28, `analysis/lf_rule_study_2026-11-28/`) leads to a design.** A rule that leans on Little Falls is judged by the timing of the truth; its plan takes the clock from here.

## 6. How to pick up

1. **Read first:** `REPORT.md` (all ten sections), then `PLAN.md` sections 2 (the clock as it would be built), 4 (everything the due time feeds), 5 (the code change) and 6 (what the plan cannot settle).
2. **The clock itself:** due time = the estimate's time plus `98.2 × Qc^−0.3935` hours, where `Qc` is the Little Falls reading the run holds, limited to the range 1,400 to 20,000 cfs. By that formula: about 5.7 hours at 1,400 cfs, 4.2 at 3,000, 3.2 at 6,000, 2.4 at 12,000 and 2.0 at 20,000 and above (arithmetic from the formula). Its long and short ends are in `ANALYSIS_SPEC.md`. Its source is the clock study.
3. **The replay tool:** `tools/replay_clock.mjs` with `--clock=old` or `--clock=new` (SHA-256 `65d012d3d4f6d202a4201d716be234115adfeb04c935dcc2f077dcdbe53a8e8c`; its diff against the onset study's tool is `tools/replay_clock.diff`; its audit is `TOOL_AUDIT.md`). The exact command, the input file (`analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv`) and the checksums of the input and of every output file are in `replay_NEW/README.md`. The tool's own checksum, given here, was computed on 2026-11-28; the file has not changed since its audit. The large replay files are not in git (`.gitignore`); the command rebuilds them byte for byte.
4. **The tables:** `ANALYSIS_SPEC.md` version 1.2 (SHA-256 `19c979f2fa575a4fc349047b374a95ceade0fa5e37589f9f892f264b6bd90bf9`) with `ANALYSIS_SPEC_CLARIFICATIONS.md`; the two analysts' scripts and outputs in `py/` and `r/`; `tools/compare_analysts.py`; the third audit `RESULTS_AUDIT.md`.
5. **The code change, if it is ever wanted:** `PLAN.md` section 5 lists the files, the new function, the tests to add and the tests that change on purpose. The due time is set at `netlify/functions/scheduled-update.js:1117` (`validationDue`, checked on v39.16). `FACTS.md` sections 2 to 6 list what the due time feeds in production, the tests that pin the travel time, and the stored state that carries the old clock. It would be a major version; the learned corrections are neither reset nor edited. It follows the project's protocol for code changes and ships only on the owner's explicit word.

## 7. What a new attempt must not repeat

- **Reading the comparison truths on the replay's hourly grid.** It shifts every scoring moment by up to 49 minutes (`TOOL_AUDIT.md`, finding F1). The common truths are read at exact times.
- **Taking the replay as proof that the measured clock is better.** It cannot show that (`REPORT.md`, "What this replay cannot show"). The case for the measured clock is the clock study.
- **Saying the cap protects against reading low.** It can only lower the number (`REPORT.md` section 6).
- **The count "all but 109 hours" of `PLAN.md` section 0.** It was made before the clock was held at 2.0 hours above 20,000 cfs and is corrected in section 13.
- **Anything in `REPORT.md` section 9** ("What may not be said from this replay").

## 8. What this work did not cover

Flows above 20,000 cfs and below 1,400 cfs; creek-fed rises as such (see `analysis/creek_look_2026-11-27/REPORT.md`); the fresher readings of the live job (the replay's readings are one to two hours old); the real rule of the "reading low" note (not replayed).

## 9. Related records

- `analysis/clock_first_look_2026-11-27/README.md`: how the question arose.
- `analysis/clock_study_2026-11-27/REPORT.md`: the measurement.
- `analysis/creek_look_2026-11-27/REPORT.md`: creek water in the truth.
- `analysis/cap_study_2026-11-26/REPORT.md`: its two notes of 2026-11-27 on the clock.
- `TODO.md` row D28.
