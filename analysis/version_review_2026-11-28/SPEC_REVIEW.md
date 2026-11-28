# Review of ANALYSIS_SPEC.md version 1.0 (the step replay, S against R)

Reviewer: independent (did not write the specification). Date 2026-11-28.
Reviewed file: `ANALYSIS_SPEC.md`, 262 lines, SHA-256 `f2ad61feebe70a75bf1e3bfd7b3024aa7591f336ee6b2f0990c3889e851b8404` (checked).
Authority read: `PLAN.md` v2 sections 3 (Part 5), 4, 5. Rules reused from `analysis/clock_build_2026-11-27/ANALYSIS_SPEC.md` v1.2 checked where marked `[clk n]`.
Scratch scripts (not part of the analysis): `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/version_spec_review/`.

## Verdict: READY AFTER CHANGES

No blocker. The rules compute on the real files: every structural count the specification states comes out, every unit test holds in Python and R, the stopping checks pass, and the fidelity check as defined passes. The weak points are what the owner will be told: the fidelity check is close to unable to fail by construction and does not test the correction, which is the only path by which S and R differ in the fortnight; the replay has no outage, so Table 5 items 6 and 7 do not count what the outage cost; and the "model before correction" rows of Table 2 are equal under S and R almost by construction. Five MAJOR and fourteen MINOR findings follow; each has replacement text that can be applied word for word.

## Findings

### 1. MAJOR. The fidelity check is described as a test of the replay, but it tests only the assembly of its inputs and the code
Quoted (14.1): "The fidelity check first: Table 4 and its `pass`, with the splits. If it fails, say that no conclusion is drawn from Table 2."

Evidence. (a) The as-seen inputs from 10 November are built from the job's own log: Point of Rocks up to 13 November 17:00 is the logged reading (data README, "Files S and R"), and the other gauges come from a pull whose values equal the logged ones (355 of 356 runs after the switch). The code is the same (plan section 0). Agreement of the model before correction is therefore expected whenever the assembly is right; what it can still catch is an assembly error or the replay's lag. (b) The check does not test the correction. In the fortnight the model before correction is the same under S and R (finding 2), so the label is decided by the learned correction alone, and the replay's correction differs from the live job's (corrections learned since 2011 against since 6 May, plan limit 2). (c) The pass reads the median of all runs. A fault limited to the 71 runs before the switch, the period in which S is built from the log, cannot move the median of 425 runs. (d) Nothing tests the replay before 10 November (plan limit 1), and October is where the corrections that matter were learned.

Replacement for 14.1, word for word:
"1. The fidelity check first: Table 4 and its `pass`, with the splits. Say what it tests: whether the replay under S holds the same model before correction as the live job's runs from 10 November 21:00 on, that is, whether the inputs were assembled right and the code is the same. Say what it does not test: the correction (the rows `correction_cfs` and `number_shown` of Table 4 show by how much the replay's correction and number shown differ from the job's; give their medians beside the pass), the replay before 10 November (nothing measures it), and the runs before the switch on their own (give the median of each split beside the pass; the pass reads the split `all` only). If the check fails, say that no conclusion is drawn from the replay (Tables 1 to 3 and items 6 and 7 of Table 5)."

(A stricter pass, for example the median of every split at most 3%, would be a change of the plan's rule and is for the owner, not for this specification.)

### 2. MAJOR. Section 14.2 leaves out what the owner must hear with the label
Quoted (14.2): "Then Table 2 with its label and its limits (plan section 5): the replay is not the live app (...); its corrections were learned since 2011, the live app's since 6 May; ... the browser is not tested."

Evidence. (a) S and R inputs are identical from 13 November 18:00 on (data README, "S against R"); in the fortnight the two runs differ only through the learned corrections and the Point of Rocks history the model looks back on (up to about two days). The rows `raw` of Table 2 are therefore close to 1 by construction and say nothing about the cause; a reader can take a raw ratio near 1 as "did not cause it". (b) The number shown is capped at 120% of a Little Falls reading. Against Little Falls at the same hour this limits how far an overestimate can be off; the run with more overestimates gains most from it, which pulls the ratio R over S toward 1, that is, against "caused". (c) Plan limit 2 has a second half ("the level of the error can differ from what the app showed") and plan limit 1 has "nothing measures it before"; both are missing. (d) Rows 2 to 4 of Table 2 carry no label but a reader will read one into them.

Replacement for 14.2, word for word:
"2. Then Table 2 with its label and its limits (plan section 5). The label is computed from row 1 only (the number shown against Little Falls at the same hour); rows 2 to 4 carry no label, and if the ratio of row 2 falls in another band than row 1, say so without a label. Say with the label: from 13 November 18:00 the inputs of S and R are the same, so in 14 to 26 November the runs differ only through the corrections they learned before and the Point of Rocks history the model looks back on; the rows `raw` are near 1 by construction and say nothing about the cause. The number shown is capped at 120% of a Little Falls reading, which limits the error of an overestimate against Little Falls at the same hour and pulls the ratio toward 1. The replay is not the live app (hourly values, readings one to two hours old, an hourly scoring grid); nothing measures it before 10 November. Its corrections were learned since 2011, the live app's since 6 May: the comparison of S and R holds this equal on both sides, but the level of the error can differ from what the app showed. The corrected record is provisional and may be revised. From 10 November the as-seen file takes one logged reading per hour where the record before holds hourly medians, and 28 hours have no logged reading and carry the last value. The label rests on one stretch, one yardstick and a ratio of two means. The browser is not tested."

### 3. MAJOR. The replay has no outage; Table 5 items 6 and 7 do not count what the outage cost
Quoted (8): "6. `scored_in_window_S`: rows of learn_S with `outcome == "learned"` and `valHourTs >= ...`" and (14.3) "the scored estimates they received, and the outage."

Evidence. The hourly file S takes Point of Rocks from the pull after 13 November 18:00 and every hour of 16 and 17 November has a row; the replay estimates every hour of the window (Table 1 day rows of 16 and 17 November have 24 estimate hours). So items 6 and 7 count what a job without the outage would have scored in the window, not what the live job lost. The plan's "the scored estimates that fell in it" can be read either way; the owner must not take the replay count as the live loss. Also, 25 failed runs cost only the hours without any predicted run (retries succeeded in the other hours); the report must lead with the hours.

Replacement for item 6 of section 8, word for word:
"6. `scored_in_window_S`: rows of learn_S with `outcome == "learned"` and `valHourTs >= "2026-11-16T18:00:00.000Z"` and `valHourTs <= "2026-11-17T16:00:00.000Z"` (any cell). The replay has no outage (it estimates every hour of the window), so this is the number of scored estimates a job without the outage would have had in the window, not a count of what the live job lost."
Replacement for 14.3, word for word:
"3. Then the learning path (Tables 3 and 5): how the three low-water cells moved day by day under S and R, and the scored estimates they received. Then the outage: first `hours_without_predicted_run` (hours in which no run of the live job finished), then `runs_failed` (failed runs, retries included). Say that the replay has no outage and that items 6 and 7 are the scored estimates a job without the outage would have had in the window."

### 4. MAJOR. The format rule does not say which columns are text, so `key` and `stretch` fall under "All other numbers `%.6f`"
Quoted (12.1): "Integer columns: `n_hours, n_y1, n_y2, ...`, and `value` of Table 5. All other numbers `%.6f`." and (12.2 item 4) "every numeric cell empty or `^-?[0-9]+(\.[0-9]{6})?$`".

Evidence. `key` holds `1`, `2`, `3` on stretch rows and `stretch` holds `1`, `2`, `3` in Tables 1 and 3; neither is in the integer list, so the literal rule writes `1.000000`, while sections 4 and 7 say `1`. The compare script (12.2 item 4) needs to know which cells are numeric and cannot find that in the specification (`got` holds `888:888`, a SHA, a label text).

Replacement: append to 12.1 after "All other numbers `%.6f`.", word for word:
"Text columns (written as given, never as numbers): `scope, key, stretch, run, measure, yardstick, label, day, cell, split, variable, item, id, description, expected, got, result, condition`. `stretch` and `key` hold `1`, `2`, `3` as text. The format guard of 12.2 item 4 applies to every column that is neither a text column nor empty."

### 5. MAJOR. The join of the fidelity table to the replay is not checked
Quoted (6): "Source: the fidelity table only."

Evidence. The `replay_*` columns of the fidelity table were copied from `replay_S/shadow_L.csv` by the builder's script; the pass rests on that copy and nothing in the specification checks it. (The reviewer checked it: the 450 rows with a replay row have `replay_predTs` equal to the run hour and `rawUnc`, `corrUsed`, `predictedCFS`, `lfCap`, `porQ`, `lfQ` equal as text to the shadow row; the log columns equal `tick_log.json`. The check should still be in the run.)

Replacement, word for word:
- In 1.3, the shadow line becomes: "- Shadow: `predTs, predictedCFS, rawUnc, corrUsed, lfCap, porQ` (text for `predTs`, numbers for the rest; `porQ` only for B03). Each name exactly once. For E01 and E02 every line is compared as raw text (all 87 fields): R reads both shadow files also with `readLines`; Python splits the file text on `\n` and drops the empty element after the final newline."
- Add to the table of 13, after B02: "| B03_fidelity_join | fidelity rows with `replay_predTs` non-blank where `replay_predTs` is not `run_hour` with the space replaced by `T` and `:00.000Z` appended, or where any of `replay_rawUnc, replay_corrUsed, replay_predictedCFS, replay_lfCap, replay_porQ` differs as text from `rawUnc, corrUsed, predictedCFS, lfCap, porQ` of the shadow S row of that `predTs`; plus fidelity rows with `replay_predTs` blank whose hour has an estimate hour in shadow S; violations | 0 |"
- The count line of 13 becomes: "Count: U 8, S 10 + 4, B 3, E 2, G 5, T 6, F 5 = 43."; in 13 "The 42 rows, in this order" becomes "The 43 rows, in this order"; item 7 of 10 becomes "7. `checks.csv` (13): 43 rows after a complete run."

### 6. MINOR. A failing check should stop conclusions from the whole replay, not from Table 2 only
Covered by the replacement of finding 1 ("no conclusion is drawn from the replay (Tables 1 to 3 and items 6 and 7 of Table 5)"). Plan section 3: "no conclusion is drawn from it", where "it" is the replay.

### 7. MINOR. The percent difference of the correction should go
Quoted (6): "`correction` (`replay_corrUsed`, `log_corr_c`)". Evidence: the plan names no correction row; the specification itself says a percent difference of a correction near zero is nearly meaningless (15.6); on the real file its maximum is in the tens of thousands of percent, a number that will be quoted. `correction_cfs` says the same thing honestly.
Replacement, word for word:
- In 6, the variables sentence becomes: "**Variables**, in this order, as (replay column, log column): `model_before_correction` (`replay_rawUnc`, `log_raw_cfs`); `little_falls_held` (`replay_lfCap`, `log_in_lf_q`); `point_of_rocks` (`replay_porQ`, `log_in_por_q`); `number_shown` (`replay_predictedCFS`, `log_final_cfs`); `correction_cfs` (`replay_corrUsed`, `log_corr_c`, difference in cfs)."
- In 6, "Columns: `split,variable,n,median,p90,max,pass`; 24 rows" becomes "Columns: `split,variable,n,median,p90,max,pass`; 20 rows".
- Item 5 of 10 becomes "5. `table4_fidelity.csv` (6): 20 rows."
- In 15.6, "so an extra row `correction_cfs` (difference in cfs, not in the brief) is added" becomes "so the correction is compared in cfs only (`correction_cfs`, not in the brief)".

### 8. MINOR. B01 does not enforce the equal `lfCap` on which `n_S = n_R` rests
Quoted (3): "Both runs hold the same `lfCap`, so `Y2` is the same for both." and (5): "B01 requires S and R to have the same estimate hours, so `n_S = n_R`". Evidence: Y2 is computed per run from that run's `lfCap`; no check compares them (they are equal on every row of the real files).
Replacement for the B01 row of 13, word for word: "| B01_est_sets_equal | rows (all dates) that are estimate hours in one shadow file and not in the other, plus estimate hours whose `lfCap` differs as text between the two files | 0 |"

### 9. MINOR. The reason given for not using hard flags is not right, and it departs from [clk 4] without saying so
Quoted (3): "Hard flags are not used (the plan names none; they depend on the run's own estimate)." Evidence: the clock build excluded an hour hard-flagged in either file, symmetrically; the flags come from stage and ice checks at the run's own validation hour, not from the estimate. On the real files no estimate hour from 2026-10-01 is hard-flagged in either run, so the choice changes nothing here.
Replacement, word for word: "Hard flags are not used: the plan names none. (The clock build dropped an hour hard-flagged in either run; this specification does not.)"

### 10. MINOR. Section 15 cites words that are not in the authority
Quoted (15.8): "the plan's 'any other cell' read that way"; 15.1, 15.6, 15.10, 15.11 cite "the brief". `PLAN.md` has no "any other cell", no "whole UTC days" and no "percent error"; the header names `PLAN.md` as the only authority.
Replacement for the second sentence of the header, word for word: "Authority: `PLAN.md` (version 2), section 3 Part 5 and sections 4 and 5, and the orchestrator's brief for this specification where section 15 names it."
Replacement for 15.8: "8. Cell list: the union over S and R of cells with a bins row from 8 October (14 expected). The plan names the three low-water cells; the others are added so that no cell's learning is hidden (the brief)."

### 11. MINOR. "the runs differ only from 8 October 21:00"
Quoted (15.10). The inputs differ from 21:00; the shadow lines first differ later (the model reads Point of Rocks one to two hours late), which E02 reports.
Replacement: "10. Stretch 1 starts at 00:00 on 8 October although the inputs differ only from 8 October 21:00 and the shadow lines later still (E02); the brief's 'whole UTC days'."

### 12. MINOR. Blank ratio rule misses a blank `mape_R`
Quoted (5): "blank when `mape_S` is blank or `0.0`". Replacement: "blank when `mape_S` or `mape_R` is blank, or `mape_S` is `0.0`."

### 13. MINOR. Row accounting step 1 of `fidelity` has a name and no condition
Quoted (11): "1 `before_2026-11-10_21:00`". Replacement: "1 `before_2026-11-10_21:00` (`run_hour < "2026-11-10 21:00"`)".

### 14. MINOR. S11 cannot check the hourly columns "by name exactly once" because 1.3 takes them by position
Replacement for the S11 row of 13: "| S11_headers | each name of 1.3 occurs exactly once in its file's header; the hourly headers S and R are exactly the header of 1.1; shadow S and R have 87 fields in the header and in every line (`count.fields`); violations | 0 |"

### 15. MINOR. The order and uniqueness of the bins files is asserted in 7 and not checked
Quoted (7): "(file order, which is `ts` order, with no duplicate `(ts, cell)`)". Replacement for the S13 row of 13: "| S13_grid | `predTs` of every shadow row has the form of 2.1 and its `K` is the previous row's plus 1, first row `367421`, last `498851`, both files; plus, in each bins file, rows whose `ts` is less than the previous row's and `(ts, cell)` pairs that occur more than once; violations | 0 |"

### 16. MINOR. Table 2 compared as text can give a spurious DIFFER on the `raw` rows
Quoted (12.2 item 3): "`checks.csv`, `row_accounting.csv`, `table2_reading.csv` and `table5_outage.csv` must be equal as text". The `raw` rows use `rawUnc`, which R can parse one unit in the last place away from Python (1.0, parsing note).
Replacement for 12.2 item 3, first sentence: "`checks.csv`, `row_accounting.csv` and `table5_outage.csv` must be equal as text, and in `table2_reading.csv` the columns `measure, yardstick, n_S, n_R, fidelity_pass, label`, or the result is `DIFFER`; the decimal columns of `table2_reading.csv` are compared like the other files." (F02 in `checks.csv` rests on `rawUnc` too; a last-digit difference there is an accepted risk and shows as DIFFER, never silently.)

### 17. MINOR. U06 does not exercise the two one-neighbour branches
Replacement for the U06 row of 13: "| U06_truth | map `{0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}`: `truth(2250000) = 1250`; `truth(1350000) = 1000`; `truth(5400000) = 2000`; `truth(8100000) = 2000` (only the lower neighbour); `truth(8550000) = 4000` (only the upper neighbour, `cHi - tau` equal to one hour); `truth(19350005)` is missing (neither neighbour present); range: `500.0` in, `499.9` out, `500000.0` in, `500000.1` out | 0 |"
(Recomputed in Python and R: 2000 and 4000.)

### 18. MINOR. Counting each run departs from the plan's "over the logged hours"
Quoted (6): "two runs of one hour share one replay row, and each run counts". Plan section 3: "within 3% at the median over the logged hours". Keeping each run is defensible (each is a logged estimate) but the departure must be named.
Replacement for the last sentence of 15.6: "Each logged run counts, also when two runs of one hour share a replay row (retries); the plan says 'over the logged hours', so this is a departure, named here."

### 19. MINOR. Day rows of 1 to 7 October are an addition
The plan asks for days from 8 October. The seven earlier days serve T03 and as a baseline; harmless. No change to the rules; for the header sentence "This file adds nothing the plan does not name, except the checks that keep the machinery sound", append: "and the day rows of 1 to 7 October (a baseline, and check T03)."

## Rulings on the open points of section 15

1. **Label when the check fails.** The specification's reading is right. Plan section 3 says that if the check fails "no conclusion is drawn from it"; "step did not cause it" is a conclusion too. Section 4 attaching the check to the first label only is a narrower statement inside the general rule, not a permission. Keep rule 2 of section 5. (On the real files the check passes, so the point does not change this run.) Extend the consequence to the whole replay (finding 6).
2. **Ratio from unrounded MAPEs, label on the written ratio.** Accepted: it makes the label identical in both languages; the cost is a ratio within 5e-7 of a threshold being put on the other side, which is acceptable.
3. **Yardstick 1 as the hourly stamp value; range; no hard flags.** Accepted. "Little Falls at the same hour" is most literally the hourly value stamped with the estimate's hour; `lfCap` is an older reading the model holds and is a model input, not a yardstick. The in-range rule is harmless (no estimate hour from 1 October has an out-of-range or missing Y1; 2 at the end have no Y2). Not using hard flags is accepted, with the reason corrected (finding 9); no hour in the period is hard-flagged in either run.
4. **Clock from `lfCap`.** Accepted. In the clock build's replay `clockQ` equals `lfCap` on all 129,534 estimate hours (checked).
5. **`rawUnc` against `log_raw_cfs`; `lfCap` against `log_in_lf_q`.** Accepted. The log's `corr.unc` equals `raw.cfs - corr.c` on every base run, so `raw.cfs` is the model before correction; `rawUnc` and the rounded `rawFinalCFS` differ by under 0.5 cfs.
6. **`correction_cfs`; 13 November 20:00 to 23:00 in the middle split; each run counts.** `correction_cfs` accepted, and the percent row dropped (finding 7). The split is right: the log's run of 19:00 holds the old reading of 17:55 and the run of 20:00 the corrected reading of 19:35; the replay's 19:00 row holds Point of Rocks of stamp 17:00 (old) and its 20:00 row stamp 18:00 (corrected), so both sides switch between 19:00 and 20:00. Each run counts: accepted as a named departure (finding 18).
7. **Scored estimate = learn row `learned`, dated by `valHourTs`; learned value = EMA state carried forward.** Accepted. Dating by `valHourTs` is the time the cell received the estimate, which is what the plan asks; in each run the learned rows match the bins rows one to one by `(valHourTs, cell)` and the bins `emaMeanError` equals the learn row's `emaAfter` as text, so T02 reconciles by construction (it still catches code errors). Every one of the 14 cells has a bins row before 8 October, so the blank case never occurs. The EMA state is not the applied correction; `corr_mean` of Table 1 gives the applied one. Keep the sentence of 15.7 that says so, and repeat it in the report.
8. **Cell union.** Accepted (S alone has 13 cells from 8 October; R adds `12000-25000_steady`), with the text corrected (finding 10).
9. **Failed runs from the fidelity table.** Accepted. The fidelity table has one row per `tick_log.json` row (452 against 452), and its `log_out` equals `out` of the JSON on every row (427 `predicted`, 25 `error` with `why` `usgs_fetch_failed`). The reading of the failed runs is right; what items 6 and 7 count is not what the outage cost (finding 3).
10. **Stretch 1 from 00:00 on 8 October.** Accepted: the first hours are identical in both runs, which only dilutes stretch 1 slightly; the label is on stretch 2. Wording corrected (finding 11).
11. **Mean absolute error as percent.** Accepted. The plan's line 41 frames the measures "as percent of Little Falls", and its guesses are in percent.
12. **Applied correction = `corrUsed`.** Accepted: B02 confirms `predictedCFS = floor(min(rawUnc - corrUsed, 1.2 * lfCap) + 0.5)` on every estimate hour.
13. **Stop on B01.** Accepted, extended to `lfCap` (finding 8).

## Unit tests recomputed (Python 3 and R 4.5.2, rules as written, products first)

- U01: `1.2 * 1000.0` is exactly `1200.0` in both; 1200.0 not capped, shown 1200; 1300.0 capped, shown 1200; 1100.4 not capped, shown 1100. Holds.
- U02: ratios 125, 75, 125 and errors 25, -25, 25 exact; mean `108.333333`, median 125, MAPE `25.000000`. Yardsticks 1000 and 800 lie in range. Holds.
- U03: stretches blank, blank, 1, 1, 2, 2, 3, 3; `K(2026-11-09T23) = 498407`, `K(2026-11-28T11) = 498851`. Holds.
- U04: by the rule order, holds for all seven cases.
- U05: 5.676885120152, 5.676885120152, 1.993683361787, 1.993683361787, 3.440066128281; the stated 9-decimal values are within 3e-10. Holds at 1e-9.
- U06: 1250, 1000, 2000, missing (`lo0 = 18000000`, neither 18000000 nor 21600000 in the map). Holds. Note: since `lo0` is a floor, `tau - cLo` is always below one hour and `cHi - tau` at most one hour, so the two "within one hour" conditions never exclude a present neighbour; harmless, the rule is the tool's.
- U07: 2.5, 6, 10, and 9.1 (Python `9.1`, R `9.0999999999999996`, within 1e-9); `d` = 5 and 10 exactly. Holds.
- U08: holds. Both languages write `-0.0000001` and `-0.0` as `-0.000000`; the analysts must apply the rule of 12.1 themselves.
No toy value lies outside its rule's conditions.

## Recounts on the real files (reviewer's own script, rules as written)

All match the specification:
- Hashes and sizes of the 10 inputs: as in 1.1. Shadow 131,431 rows and 87 fields in every line, both files; grid 367421 to 498851 with no gap; learn 23,722 and 23,728; bins 23,685 and 23,691; hourly 130,860 each, `timestamp` and `lf_discharge` equal on every line (S14 = 0); fidelity 452 rows of 29 fields.
- Estimate hours: B01 = 0; B02 = 0 (both files, all dates); `lfCap` never blank on an estimate hour and equal in S and R on every row.
- E01 = 0 violations (passes). E02 = `2026-10-08T23:00:00.000Z`; 1,212 shadow lines differ, the last at `2026-11-28T11:00`.
- G01 to G04: 888:888, 312:312, 36:36, 168:168. Day rows: 59 dates, 24 estimate hours each except 28 November (12). Table 1: 124 rows. T03 = 0.
- Cells: union of 14, in the fixed order (T04 = 0, G05 = 14). Table 3: 52 x 14 x 2 = 1,456 rows; stretch totals 84. Learned rows dated 8 October to 28 November: 125 (S) and 131 (R), equal to the bins rows of those dates; hard-skipped in that span: 0 in both.
- Table 5: 50 runs in the window, 25 `error`, 25 `predicted`, 23 hours all with at least one row, 3 hours without a predicted run; replay S scored 2 estimates in the window, 0 hard-skipped. T05 = 0.
- Row accounting: shadow 131,431, 1,453 without estimate, 130,027 before 1 October, 1,404 left; y1 0 missing, 0 out of range; y2 0 `lfCap` blank, 2 missing, 0 out of range; learn 23,597 before 8 October in both, 0 after 28 November; fidelity 452, 0 before 10 November 21:00, 25 not predicted, 2 without replay estimate, 425 left. 30 rows.
- Fidelity file join: correct (see finding 5); log columns equal `tick_log.json` on all 452 rows.
- Base R: reading a shadow file with `read.csv` and the `colClasses` vector, `count.fields`, and `readLines` of both shadow files for E01 took about 3 seconds together; feasible. The compare contract's keys are unique in every file as specified.

## Numbers seen by the reviewer (not findings of the analysis)

Not to be written into the specification. Computed by the reviewer's script; the analysts' run decides.

- **Fidelity check as defined: passes.** Split `all`, `model_before_correction`: n = 425, median 0.614207%, p90 2.85%, max 26.3%. By split: before the switch 0.78% (n 71), 13 November 20:00 to 26 November 0.57% (n 318), 27 and 28 November 2.18% (n 36). The largest differences fall on the rise of 26 and 27 November, where the replay's readings one to two hours old lag the job's (Point of Rocks held: median 0.93% overall, max 22%). The signed median is about 0, so there is no lean in either direction. Is 3% at the median a fair test of what it is meant to test? For "does the replay's hour hold the same readings and code as the job's run", yes, and generously: the lag alone gives under 1% at the median in this mostly steady water, and a fault confined to the 71 runs before the switch could not fail it. It does not test the correction: `correction_cfs` median 61 cfs (72 cfs in 13 to 26 November), `number_shown` median 2.8% (3.2% in 13 to 26 November, the replay lower than the job's by a signed median of 1.9%).
- Table 2 by the rule: shown on y1 MAPE S 9.684902, R 3.889524, ratio 0.401607 (label "step caused it" with the pass); shown on y2 0.490666 (close to the 0.5 line); raw on y1 1.039537, raw on y2 1.039750 (near 1 by construction, finding 2).
- Not part of the specification: the ratio in cfs is 0.41 on y1 and 0.55 on y2 (so y2 would read "in between" in cfs); without the cap the y1 ratio would be 0.38 (the cap pulls toward 1, as stated in finding 2). The live job's own number shown, set against Little Falls at the same hour over its 314 predicted runs of 14 to 26 November, has a mean absolute percent error of 11.9%, against 9.6% for replay S on the same runs: the replay under S shows most but not all of the live fortnight's error.

## Second pass on version 1.1

Reviewed: `ANALYSIS_SPEC.md` version 1.1, 288 lines, SHA-256 `7dac3a6547840820ab7bb627e415b64c3d925bbedd5a0cfecd0e65b75b07169d` (checked), by a line diff against `ANALYSIS_SPEC_v1.0.md` (SHA-256 `f2ad61fe...`, unchanged). The analysts' folders were not read.

### Verdict: READY, with one clarification for the analysts (below) and one text fix for the orchestrator only

### Status of the 19 findings
| Finding | Status | Where |
|---|---|---|
| 1 | RESOLVED | 14.1, word for word |
| 2 | RESOLVED | 14.2, word for word |
| 3 | RESOLVED | 8 item 6, 14.3 |
| 4 | RESOLVED | 12.1; the text list covers every text column of all 8 files (checked file by file: Table 1 `scope, key, stretch, run`; Table 2 `measure, yardstick, label`; Table 3 path `day, cell, run`; totals `cell, stretch, run`; Table 4 `split, variable`; Table 5 `item`; checks `id, description, expected, got, result`; accounting `scope, condition`); every other column is in the integer list or is a `%.6f` decimal |
| 5 | PARTIAL | 13 B03, 1.3, 10 item 7, count line. B03 reads `replay_predTs`, which is not in the fidelity column list of 1.3 (my replacement text left it out). An analyst who reads only the columns of 1.3 cannot compute B03, and S11 does not check that column. Also B03 compares "as text" while 1.3 says the shadow columns other than `predTs` are numbers, and it does not say what a missing shadow row counts as. Fixed by the clarification below |
| 6 | RESOLVED | 14.1, 15.1 |
| 7 | RESOLVED | 6 (5 variables, 20 rows = 4 splits x 5), 10 item 5, 15.6 |
| 8 | RESOLVED | B01 in 13; 3 now cites B01 |
| 9 | PARTIAL | 3 is corrected, but 15.3 still gives the old reason: "Hard-flagged hours are not excluded in Table 1 (the flag depends on the run's own estimate)." Orchestrator-facing only; replacement: "Hard-flagged hours are not excluded in Table 1: the plan names none (the clock build dropped an hour hard-flagged in either run; this specification does not)." |
| 10 | RESOLVED | header, 15.8 |
| 11 | RESOLVED | 15.10 |
| 12 | RESOLVED | 5 |
| 13 | RESOLVED | 11 |
| 14 | RESOLVED | S11 in 13 |
| 15 | RESOLVED | S13 in 13 |
| 16 | RESOLVED | 12.2 item 3 |
| 17 | RESOLVED | U06 in 13 (2000 and 4000 recomputed again in Python and R) |
| 18 | RESOLVED | 15.6 |
| 19 | RESOLVED | header |

### Status of the rulings on the open points
1 RESOLVED (15.1 now names the whole replay). 2 RESOLVED (no change needed). 3 PARTIAL (the reason in 15.3, see finding 9). 4, 5, 7, 9, 11, 12 RESOLVED (no change needed). 6 RESOLVED (15.6). 8 RESOLVED (15.8). 10 RESOLVED (15.10). 13 RESOLVED (B01).

### Internal consistency of 1.1
- Check list: 34 table rows in 13, one of which stands for S01 to S10, so 43 ids; the order U01 to U08, S01 to S14, B01 to B03, E01, E02, G01 to G05, T01 to T06, F01 to F05 matches the count line "U 8, S 10 + 4, B 3, E 2, G 5, T 6, F 5 = 43", "The 43 rows" of 13 and item 7 of 10.
- Row counts: Table 4 20 rows (6 and 10 agree); the others unchanged (124, 4, 1,456, 84, 7, 30) and consistent with 4, 5, 7, 8, 11. Section 16 states the same totals.
- Section references: 14.1 refers to the rows `correction_cfs` and `number_shown`, both still in Table 4; 3 refers to B01, which now holds the `lfCap` clause; 15.1 refers to 14.1; 16 lists the right sections.
- Sets and orders: the new counts name their sets (B01: estimate hours of all dates, both files; B03: rows of the fidelity file; S13: every row of each bins file). No output file changed its row order; Table 4 keeps "split outer loop, variable inner" with the new variable order of 6.
- Keys of 12.2 item 2 unchanged and still unique.
- No number from the reviewer's "numbers seen" section is in 1.1 (searched for every fidelity value, ratio and MAPE quoted there; none found). The two property sentences of 14.2 (the `raw` rows near 1 by construction; the cap pulls the ratio toward 1) are statements about construction for the owner's report, they name no value and do not say which label comes out; the analysts do not write section 14.
- The writer reports removing a placeholder sentence "Row 7"; no such sentence is in 1.0 or 1.1 and the diff shows no deletion of it. Harmless; noted only because the change log and the diff should agree.
- B03 on the real files: with the clarification below it gives 0 violations (the 450 rows with a replay row join exactly; the 2 rows without one, 28 November 12:00 and 13:00, have no shadow row).

### Clarification for both analysts (send in these words)
"Clarification 1 to the specification version 1.1 (section 1.3 and check B03). (a) Add `replay_predTs` to the fidelity columns of 1.3; it is read as text and is covered by S11 like the other names. (b) In B03 every comparison is of the field text exactly as read from the file, before any conversion to a number, for the fidelity columns and for the shadow S columns `predTs, rawUnc, corrUsed, predictedCFS, lfCap, porQ`. (c) A fidelity row with `replay_predTs` non-blank for which shadow S has no row with that `predTs` counts as one violation of B03. (d) Each fidelity row counts at most once in B03, however many of its fields differ."

Nothing else the analysts need changes.
