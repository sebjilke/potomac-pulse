# Review of ANALYSIS_SPEC.md version 1.0 (creek look)

Independent reviewer, 2026-11-28. Reviewed file: `ANALYSIS_SPEC.md`, 566 lines, SHA-256 `bc44d04a57f19310fea3e79303ebdcf984fd011915bb3f6db3fcdee752a46373` (checked). Authority: `PLAN.md` version 2 (sections 2, 3, 4, 10, 11, 12), `PLAN_AUDIT.md` (F8), `FACTS.md` (5, 6, 7), the clock build's specification 1.2 with C1 and C2. Scratch scripts (standard library Python, run with `python3 -I`): `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/creek_spec_review/` (`ev.py`, `ev2.py`, `ut.py`, `rec.py`, `tk.py`).

## Verdict: READY AFTER CHANGES

No blocker. Every hand-checked unit test value is right, every structural count recounts exactly, every input hash and size matches, and the rules are defined tightly enough that two analysts will mostly agree byte for byte. Six major findings remain. Two are departures from the plan's words (the number before the cap is missing from the reading rule; B2 is missing from the placebos). Four are places where the report could mislead the owner even though the arithmetic is right: the event refutation rule counts gauge noise; the "small" branch of the label rests on a scenario the event check will very likely refute; the Dead Run view is refuted almost by construction; the refuted mark is missing from the files that carry the headline. Fix the majors before the analysts start. The minors can be handled by the orchestrator in a clarifications file.

## A. Findings

### Major

**F1. MAJOR. The reading rule judges only the shown number; the plan asks for both numbers everywhere.**
- Text (8.1): "number `shown`"; open point 11: "The reading uses what the page shows (`shown`)".
- Evidence: PLAN 11 point 4, confirmed by the owner ("Both numbers are judged: what the app showed, and what it would have shown without the cap"); PLAN 10, F7 ruling: "Both numbers throughout". On the record the auditor counted 79 capped hours among the 953 badly low rising test hours (PLAN_AUDIT D). On those hours the shown number is 120% of Little Falls and says nothing about the model.
- Keep the label on `shown` (the plan's question 3 is about what the app shows), but compute the same rows for `precap` and report its label in the same sentence, as for the fixed lags.
- Replacement for 8.1, first sentence: "For a case (a main case or a fixed-lag case), each number (`shown`, then `precap`) and each source (`real`, `p1`, `p2`): the hours of the group `lf_rising`, period `test`, in the set of the case (5.1); `n_bl` = hours with `e_lf <= -15.0` for that number; `n_expl` = those that are `explained` (7.5) for that number."
- Replacement for 8.2: "Column `number` (`shown`, `precap`) is added after `row_type`. `case_main` rows: 9 for `shown`, then 9 for `precap`. `case_lag` rows: 6 for `shown`, then 6 for `precap`. `label` rows: `main`, `L1`, `L3`, `L5` for `shown`, then the same four for `precap`. `label_differs` compares each label with the `main` label of the same number; one more information column, `label_differs_number`, on the `precap` `label` rows, is 1 if the label differs from the `shown` label of the same case id. Total 2 x (9 + 6 + 4) = 38 rows. Key columns in 12: `row_type,number,clock,scenario`." Add to 8.3: "The label that the report states first is the `shown` label of `main`; the `precap` label of `main` is stated in the same sentence."
- B11 then reads: "for the nine main cases and both numbers ...".

**F2. MAJOR. The placebos leave out B2, although the plan says "the same tables".**
- Text (7.10, open point 12): "They are the rows with source `p1` and `p2` of `B1_share.csv` (7.1), `B3_transition.csv` (7.5) and `B4_level.csv` (7.6) ... B2 is not repeated".
- Evidence: PLAN 3 B6: "the same tables with Difficult Run replaced"; the specification's own preface: "drops none that it names". B2's `d_low`, `d_high`, `d_bias` are exactly the creek effects a reader will read as creek water; plan 3 B6 says the placebos are there "to show how much of any share is not creek water at all". Spec 13 item 3 asks for "the placebo rows ... beside every share that is read as creek water", which the B2 rows then lack. Cost: 504 rows.
- Replacement for 7.2: "Per source (`real`, `p1`, `p2`), period, group (seven), number, clock, scenario ... Columns: `source, period, group, number, clock, scenario, note_id, ...`. Order: source, period, group, number, clock, scenario. 3 x 252 = 756 rows." Keep 7.3 (envelope) and 7.4 (intervals) on source `real` only and say so: "`B2_envelope.csv` and `B2_intervals.csv` use the rows with source `real` only." Update 9.2 item 11, the key list of 12 (`source,period,group,number,clock,scenario`) and 7.10 (add `B2_errors.csv`). B5 needs no placebo (it counts rises, it is not a share table).

**F3. MAJOR. The event refutation rule counts gauge noise before the storm, and its reference is one noisy reading.**
- Text (6.5): "`P0 = LFev(x0)`"; "`n_below` = evaluated points with `T_falls < P0` (strict)".
- Evidence (my numbers, section C): Little Falls swung between 1,410 and 1,640 cfs in the six hours before 12:00 on 26 November (median 1,480), and P0 is the highest of those readings. In the floor scenario 10 of 721 points lie below P0 (50 minutes, 2 points from refutation); all of them have truth times from 12:03 to 14:10 on 26 November, where `B` is 12 to 14 cfs, and 7 of the 10 lie below P0 even with `B = 0`. On a grid of truth times (clock read at Little Falls at the truth time, the rule of A2) the floor scenario has exactly 12 points, 60 minutes, and survives only by the strict `>`. The rule therefore can refute a scenario on noise, and the floor scenario sits at the line. It does not change any outcome on this pull (section C), but nobody reading `A5_refuted.csv` could see that.
- The plan's words fix P0 and the 60 minutes; keep the rule. Add the two counts that let the report tell noise from creek water (the event equivalent of `n_break_lf_also_below`, which the writer added for the record).
- Replacement, add to 6.5 after the `n_below` item: "`n_below_lf_alone` = evaluated points with `T_LF < P0` (the same points; the count of points that lie below P0 with no creek water taken off). `n_below_truthgrid` = for the main view and the dead-shape view, on the grid of truth times `x_i = x0 + 300000.0 * i`, `i = 0, ..., 432`, with `Q = LFev(x_i)`, `c` from 2.5, `T_LF = LFev(x_i)`, `B` at `x_i` by 2.5, the number of points with `T_falls < P0` (points with a missing value are skipped). Both are information; `refuted` is decided by `n_below` alone." Columns of A5 become `view, clock, scenario, n_outside, n_missing, n_eval, n_below, minutes_below, n_below_lf_alone, n_below_truthgrid, p0, min_tf, min_tau, refuted`. Add to 13 item 3: "For each case the report gives `minutes_below` beside `5 * n_below_lf_alone`, and says 'near the line' for any case whose `minutes_below` or `5 * n_below_truthgrid` lies between 45 and 75 minutes."

**F4. MAJOR. The "small" branch of the label rests on the central scenario, which the event check will very likely refute; the report order does not say so, and refuted cases are not marked in B3 or the reading rule.**
- Text (8.3): "else **small** if `net(c, central)` is defined and `mic < 10000000` for all three clocks"; 4.6 item 4: "a refuted case is part of no range"; 13 item 7 says nothing about refutation.
- Evidence: under the rule as written the central and ceiling scenarios are refuted for the event at all three clocks (section C). The plan's label rule is fixed and the label is a record statistic, so the rule stays. But a reader shown "small" would not know that the only scenario that can produce it is one the look itself calls impossible on the event; and `B3_transition.csv` and `reading_rule.csv` carry no mark that a row's case is refuted, so "reported as refuted in every place" depends on the orchestrator remembering.
- Replacement, add to 7.5 and 8.2: a column `refuted_event` (I), the `refuted` of `A5_refuted.csv` with `view = main` and the same clock and scenario; blank on rows that are not a main case (fixed-lag rows, label rows). Add the same column to `B2_errors.csv` (7.2). Replacement for 13 item 7, add: "The sentence that states the label also says, for each of the two branches (`large`: floor scenario; `small`: central scenario), whether the scenario it rests on is refuted for the event at any clock, and the value of B12."

**F5. MAJOR. The Dead Run view is refuted almost by construction, and the report could read it as more evidence.**
- Text (6.2): "`Ndead(x) = DR0 + s * max(0.0, DEADev(x) - Dead0)`".
- Evidence (my numbers, section C): `s` is about 31; Dead Run's peak excess of about 154 cfs becomes about 4,770 cfs of ungauged water, three times Difficult Run's own peak, from 2 square miles scaled to 58. Every dead-shape case gives a flow at the falls far below zero (the lowest values lie between about minus 855 and minus 3,280 cfs). The view follows the plan (PLAN 2, F4 ruling) and is computed correctly. But its refutation says that a flashy 2 square mile shape cannot stand for 58 square miles of many creeks with different timing; it says nothing about whether the main view's timing is right.
- No change to the computation. Replacement, add to 13 item 4 after "the Dead Run shape as the second view": "The report says that this view scales a 2 square mile hydrograph about thirtyfold by volume, that its peak is then far above Difficult Run's, and that a refutation of this view is a refutation of the shape, not further evidence against the main view; rows with state `impossible` are named as such."

**F6. MAJOR. The `app` clock rows compute creek water and a flow at the falls that the plan does not ask for and that no check covers.**
- Text (6.1): "the lags `lagDR`, `lagN` follow 2.5 from the `c` of the row" (for all four clocks).
- Evidence: PLAN 3 A1 asks only for "the truth the app's own clock (`due`) would use". With `c` near 12 hours the `app` rows read Difficult Run about 9.6 hours before `due`, a timing nobody proposed; A5 does not evaluate the `app` clock, so these `T_falls` values are never tested for refutation, yet they sit in the same file as the tested ones.
- Replacement, add to 6.1: "On rows with `clock = app` only `tick, clock, c_hours, tau, lf_q, lf_age_min, lf_at_t, lf_rising, dr_q, t_lf, shown, precap, ceil_lim, capped, e_shown_lf, e_precap_lf` are written; `dr_part`, `n_part`, `m24` and every `b_`, `share_`, `tf_`, `state_` and `e_*_falls_` column is blank. The same holds in `A1_deadshape_rows.csv` (only `tick, clock, c_hours, tau, t_lf` written)."

### Minor (divergence risks and wording)

**F7. MINOR. `m24` of A1 beyond the end of the pull.** Text (6.1): "`t_lf = LFev(tau)`; `m24` (the event rule of 2.6)" with "blank wherever a needed value is missing". `m24` needs no `t_lf`, so one analyst may write a minimum over a truncated window (readings stop at 01:50 on 28 November) and the other a blank. Replacement: "`m24` is blank when `tau > r_last` of s9 (the window is then incomplete) or when `t_lf` is missing."

**F8. MINOR. Row order of `checks.csv` is not stated.** Section 11 gives an order of WORK (E08 needs the A1 rows, B04 to B12 come after the tables) and a table order; `checks.csv` is compared exactly. Replacement, add to 11: "`checks.csv` holds its rows in the order of the table of this section (U01 to U24, S01 to S28, E01 to E09, G01 to G14, B01 to B12, I01 to I03, M01 to M09), whatever the order of work."

**F9. MINOR. M01 and M02 do not say what is counted.** Text: "pairs (hour, number, truth) over the nine real main cases". The `T_LF` pair is the same for the three scenarios of one clock; one analyst may count it once, the other three times. Replacement: "the number of (case, hour, number, truth) quadruples, summed over the nine real main cases: for each case each hour of its set (group `all`) gives four values, `e_lf` and `e_falls` for `shown` and for `precap`."

**F10. MINOR. U21 tests "a toy list" that is not given.** A test with an analyst-chosen input cannot fail in a way the two analysts share. Replacement: "five points with `x0 = 0`, end `= 100`: (Q missing, tau 50) missing; (tau -1, all present) outside; (T_LF missing, tau 150) missing (missing is tested first); (tau 101, all present) outside; (tau 50, all present, `T_falls = P0`) evaluated and not below. Expected `n_outside 2, n_missing 2, n_eval 1, n_below 0`."

**F11. MINOR. "a number" in S15 and S17 is not defined.** Python `float` accepts `nan`, `inf`, `1e3`, spaces; R `as.numeric` accepts `NaN`, `Inf`, `0x1A`. Replacement: "a number = a field matching `^-?[0-9]+(\.[0-9]+)?$`".

**F12. MINOR. The R `sum()` caveat of the clock build was dropped.** Text (2.2): "or `sum()` on a plain double vector in that order". The clock build says this holds only on arm64 macOS, where R's `sum()` accumulates in plain doubles. This machine is arm64, so it holds here. Replacement: add "(this holds on arm64 macOS, where R's `sum()` accumulates in plain doubles; on another machine use the loop)".

**F13. MINOR. A1 lacks the time of the Difficult Run reading the run held.** PLAN 2 lists "`in.dr.q` and its time". Replacement: add `dr_age_min = (t - float(dr_t)) / 60000.0` (D) after `dr_q` in 6.1 and 9.2 item 1 (38 columns).

**F14. MINOR. The A5 clock is "the same rule as in A1", but it is not quite.** A1 uses `lf_q` (the reading the run held, about 11 minutes old); A5 uses `LFev(t_j)`, the reading at the estimate time. Replacement in 6.5: "The clock is set by the Little Falls reading at the estimate time itself (in A1 it is the reading the run held, about 11 minutes older)".

**F15. MINOR. The B3 row `within_breaks_floor` mixes breaks caused by `B` with breaks of a falling river.** The writer's extra column exists only in `floor_check.csv`. My count (section C): on badly low rising test hours no truth lies below `m24` at any clock, so this does not bite the reading rule; it can bite on `creek_hours` and `falls_rising`. Replacement: add `n_within_breaks_floor_lf_below` (I) to B3 (hours of `within_breaks_floor` with `T_LF < m24`), and `lf_also_below` (I, 0 or 1; blank for kind `impossible`) to `listing_rows.csv`.

**F16. MINOR. Placebo rows use their own sets.** 8.1 "Each source uses its own `n_bl`". Because `e_lf` does not depend on `B`, the three sources differ only in the hours dropped at step 5. Replacement, add check `I04_placebo_sets` (information): "hours of the set of `real_<case>` (group `lf_rising`, period `test`) that are not in the set of `p1_<case>` or of `p2_<case>`, summed over the nine main and six fixed-lag cases, `<p1>:<p2>`". The check total becomes 100.

**F17. MINOR. P1 includes the hour of the look-up.** Plan: "its median over the 30 days before". Spec 4.4 puts the look-up hour inside the 720. One value in 720 barely moves a median; keep it, but say it is a departure in 14 point 12.

**F18. MINOR. The fixed-lag label is compared with a three-clock label.** A one-clock label differs from a three-clock label for reasons that have nothing to do with the lag. Replacement, add one information `label` row `main_central` (the main rule at the central clock only, same tests as the lag rows with `central_floor` and `central_central`), and `label_differs_central` on the `L` rows. The report keeps `label_differs` as the plan's test.

**F19. MINOR. The creek-hours note is missing from B1.** On `creek_hours` the floor share is at least 5% on every hour by construction. Add `note_id` to B1 (7.1, 9.2 item 10), `creek_by_construction` on the `creek_hours` rows.

**F20. MINOR. Report notes that the specification should carry (13).**
- `falls_rising` is picked on the falls truth itself (central scenario), so the errors against `T_falls` on it lean low by selection; say so beside every `falls_rising` table.
- When only the floor scenario is unrefuted, the `_unrefuted` range of `B2_envelope.csv` is a range over clocks only; the report then says so.
- Open point 14's sentence "a case that is refuted for the event is not thereby wrong on the record" should read: "the event check does not test the record; the record's own checks (floor per row, volume per rise) do".
- B04, B06, B07, B08 and B11 pass by construction in correct code; they are consistency checks, and the report does not cite them as the checks that can fail.

**F21. MINOR. Departures that are acceptable, listed so they are on record.** The envelope covers the B2 statistics only (plan: "each reported statistic"); B3's shares appear per case and the reading rule per clock, so nothing is lost; state the restriction in 7.3. The listing of floor breaks is limited to `lf_rising` hours that would otherwise be explained (plan: "counted, listed"); a full listing would hold every falling-river hour; state the restriction in 4.6 item 1.

## B. Fidelity to the plan, item by item

| Plan item | Spec | Status |
|---|---|---|
| 2, `B` in two parts, `N` = DR on the record, Dead Run shape on the event | 2.5, 6.2 | as plan |
| 2, timing `7.3/9.1` and `2.3/9.1` of `c` | 2.5 | as plan |
| 2, `k` 1.0, 2.0, 2.25 as scenarios of area | 2.5, preface | as plan |
| 2, three clocks, exact times | 2.5 | as plan |
| 2, fixed lag 1, 3, 5 at central clock, `k` 1 and 2 | 2.5, 4.5, 8 | as plan |
| 2, placement at the hour plus 22.5 minutes, one-neighbour rule; event linear | 2.3, 2.4 | as plan; the 60 minute gap rule is an addition, harmless |
| 2, two truths | 2.6 | as plan |
| 2, floor per row; floor event; volume per rise; impossible rows | 2.6, 6.5, 7.8, 4.2 | as plan; listing restricted (F21); event rule noise (F3) |
| 2, the app's numbers (record and event fields) | 2.6, 6.1 | `in.dr.q` time missing (F13) |
| 2, errors, classes | 2.6 | as plan |
| 2, groups (all, LF rising, falls rising, creek hours, large rises split) | 3.2 | as plan; the eighth input is needed |
| 2, paired difference at one clock; envelope over nine cases | 5.1, 7.3 | as plan; envelope only on B2 (F21) |
| A1 | 6.1 | as plan, plus `app`-clock creek columns that should go (F6) |
| A2 | 6.3 | as plan, with a clock dimension the timing needs |
| A3 | 6.4 | as plan |
| A4 | 6.4 | as plan |
| A5 | 6.5 | as plan; see F3, F5 |
| B1 | 7.1 | as plan |
| B2 and intervals | 7.2 to 7.4 | as plan; placebo missing (F2) |
| B3 | 7.5 | as plan, with the creek-hours line |
| B4 | 7.6 | as plan; `ratio_of_means` added, harmless |
| B5 | 7.7 | as plan |
| B6 | 4.4, 7.10 | B2 left out (F2); the missing-value rule is the writer's, needed |
| 4, reading rule | 8 | `shown` only (F1); order of tests, written strings, lag label as plan |
| 11, both numbers judged | throughout | missing in 8 (F1) |
| 12, analysis only | preface, 13 | as plan |

Added and needed: the rise list as input (`events`), `groups.csv`, `row_accounting.csv`, `listing_rows.csv`, `n_break_lf_also_below`, the `_unrefuted` envelope columns, the P1 half rule. Added and harmless: `rl_large_shareunk`, `ratio_of_means`, `n_bl_capped`, `lf_age_min`, `lf_at_t`. Added and should go: the creek columns on `app` rows (F6).

## C. Numbers seen by the reviewer (not findings of the analysis)

Single-hand, standard library Python, from the rule text of the specification; for the reviewer's purpose only. Not to be written into the specification or quoted as results.

Event refutation rule (6.5) as written (estimate grid, 721 points, P0 = 1,640 cfs):

| View | Clock | Scenario | n_outside | n_missing | n_eval | n_below | minutes | min T_falls (cfs) | refuted |
|---|---|---|---|---|---|---|---|---|---|
| main | central | floor | 244 | 10 | 467 | 10 | 50 | 1,562 at 26 Nov 12:13 | 0 |
| main | central | central | 244 | 10 | 467 | 57 | 285 | 1,038 at 27 Nov 01:29 | 1 |
| main | central | ceiling | 244 | 10 | 467 | 74 | 370 | 636 at 27 Nov 01:29 | 1 |
| main | long | floor | 229 | 17 | 475 | 10 | 50 | 1,549 | 0 |
| main | long | central | 229 | 17 | 475 | 52 | 260 | 1,171 | 1 |
| main | long | ceiling | 229 | 17 | 475 | 70 | 350 | 777 | 1 |
| main | short | floor | 279 | 0 | 442 | 10 | 50 | 1,563 | 0 |
| main | short | central | 279 | 0 | 442 | 97 | 485 | 899 | 1 |
| main | short | ceiling | 279 | 0 | 442 | 152 | 760 | 497 | 1 |
| dead_shape | central, long, short | central | | | | 114 to 128 | 570 to 640 | about -855 to -2,094 | 1 |
| dead_shape | central, long, short | ceiling | | | | 129 to 133 | 645 to 665 | about -2,035 to -3,280 | 1 |

- The floor scenario is not refuted; central and ceiling are refuted at every clock in both views.
- The floor scenario's points below P0 all have truth times between 12:03 and 14:10 on 26 November, with `B` of 12 to 14 cfs; with `B = 0` the same grid has 7 or 8 points below P0. They are pre-storm gauge noise (Little Falls read 1,480 at 11:30, 1,640 at 12:00, 1,560 at 12:15).
- Does the outcome hinge on the grid or the clock choice? Not on this pull. Truth-time grid (clock read at Little Falls at the truth time): floor 12 points (60 minutes, exactly at the line, not refuted under `>`), central 49 to 100 points, ceiling 64 to 150. P0 replaced by neighbouring readings (11:45, 11:55, 12:05, 12:10, 12:15) or by the 06:00 to 12:00 median: floor 0 to 6 points. Reference P0 minus Difficult Run at 12:00 (1,620): floor 6 to 9 points, central and ceiling still refuted. So the refutation of central and ceiling is robust; the floor's survival is robust to every variant tried but sits at the line on one.
- A1 at the central clock, runs 21:00 to 22:01 UTC on 26 November: floor flow at the falls about 2,670 to 2,700 cfs; central about 1,090 to 1,110 cfs (below P0). From 20:01 on 26 November to 15:01 on 27 November the cap holds; the number before the cap is 3,539 to 14,037 cfs against shown values of 3,300 to 10,524.
- Dead Run scale `s` = 31.01; excess per square mile, 26 Nov 00:00 to 28 Nov 00:00: Difficult Run 301.5, Dead Run 274.1 cfs-hours.

Record, rising test hours (central clock, shown number): 4,467 with a truth, 953 badly low; on none of the 953 does `T_LF` lie below `m24`, at any of the three clocks (F15). Impossible rows at the central clock: 0 in all three scenarios. Hours with `B` missing at the central clock, test years: 0 (design: 509 floor, 578 central).

## D. Rulings on the open points (section 14)

1. Eighth input file: **accept.** It is the clock build's own file (same hash, checked: `978c6c2f...7cac44`, 24,205 bytes); `units.csv` cannot give the 21 rises; it is read for that rule only.
2. `Q = lfCap`: **accept.** B01 holds on all 129,534 estimate hours (recounted: 0 differences; `lfCap` never blank on an estimate hour).
3. Hard flags not excluded: **accept.** The plan says "all hours with an estimate and both truths"; the flag belongs to the app's own truth hour, not to the truths of this look. I01 counts them (recounted: 99 design, 257 test).
4. One set per case for both truths: **accept.** It is what "the same hours" (plan 2) requires. At the central clock the sets do not even shrink in the test years (no `B` missing, no impossible row).
5. Event refutation rule: **accept as the decision rule**, with the information counts of F3. The estimate grid ties to A1; the truth grid would be equally defensible, and the plan does not choose. Reporting both removes the choice from the reading.
6. Clock flow on arrival-time grids (A2, volume check): **accept.** No estimate time exists there; inverting the clock would be a new rule. Volume sums over hours are insensitive to the small timing shift. The report notes that A5 and A2 read the clock differently (F14).
7. Two bases (A2, volume check): **accept.** Both are the plan's words.
8. Per-row floor on a falling river and the extra column: **accept,** and carry the extra count into B3 and the listing (F15). The direction is conservative (it can only lower "explained").
9. `unknown` not passing: **accept.**
10. Dead Run shape: **accept the definition,** add the report note of F5.
11. Reading rule on `shown`: **accept for the label, reject as the only number;** add `precap` beside (F1).
12. Placebos: **accept** P1 (half rule) and P2; **reject** leaving out B2 (F2). Note P1's inclusion of the look-up hour as a departure (F17).
13. The label: **accept** (net in points, `large` first, undefined nets, lag rows at the central clock with `k` 1 and 2, written strings). Add F4's sentence and, as information, F18.
14. Ranges and refuted cases: **accept,** with the wording of F20 and the `refuted_event` column of F4.
15. Rises of B5: **accept** (86 units of kind `event` or `small`, windows `[a, b]`; the clock study's creek share uses the same windows).
16. Intervals: **accept.**
17. A1 rows without a truth: **accept,** with F7 for `m24`.
18. `lf_rising` on the event: **accept** (all 58 runs have a run 6 positions earlier within 10 minutes of 6 hours; recounted).
19. The app's own clock: **accept** `tau = due`; **reject** the creek columns on those rows (F6).
20. Event reads across gaps: **accept.**
21. Floor on the event from raw readings: **accept.**
22. `creek_hours` with `T_LF` in range: **accept.**
23. Contradictions found: (a) accept, see 5 and 6; (b) accept, see 8; (c) accept, see 1; (d) accept (the one-neighbour rule bridges the 34 blank test hours: 0 test hours lose `B`); (e) accept; (f) accept (`share_lower` as in the clock build).
24. Structural counts: **all confirmed** (section E).

## E. Recounts (own script, from the rule text)

| Item | Spec | Recount |
|---|---|---|
| Input hashes and sizes (8 files), MD5 of `ticks` | table 1.1 | all equal |
| `shadow` rows, fields, first and last key | 130,987, 87, 367421, 498407 | equal |
| estimate hours; design; test; burn-in | 129,534; 60,663; 60,120 | equal; burn-in 8,751 |
| `lfCap` text = `lfQ` text; B02 | 0; 0 | 0; 0 |
| `lf_rising` design, test | 4,428, 4,514 | equal |
| `hourly` rows, absent grid hours | 130,416, 571 | equal |
| `drh` rows, blank before and from 2020, minimum | 130,987, 1102:34, 3.0 | equal |
| `units` kinds; rises by period | 53:33:86:53; 36:50 | equal |
| `events` rows and fields | 87:47 | equal |
| selected rises, creek-fed, not creek-fed, unknown (design:test) | 8:13:5:5:3:8:0:0 | equal |
| `rl_large`, creek-fed, not creek-fed hours (design, test) | 275/452, 167/159, 108/293 | equal; no hour in two limbs |
| `event` readings per series | 1176:395:392:393:1185:1187:394:1182:1175:1175 | equal |
| `ticks` rows, fields; from 18:00 | 64, 32; 58 | equal |
| E01, E02, E03 | 0, 0, info | 0, 0, 1 (the 03:01 run, reading at 02:50 on 28 November) |
| last Little Falls and Difficult Run readings | 01:50, 02:15 | equal |
| Grids: 6.2, A2, A5 | 577, 289:433, 721 | equal |
| Check count | 99 (U 24, S 28, E 9, G 14, B 12, I 3, M 9) | 99 |
| Output files | 20 | 20 |

No expected count exists for `falls_rising` and `creek_hours`; the reviewer's counts are left out on purpose.

## F. Unit tests recomputed

All 24 recomputed; every stated value is right. Notes: U04's `1950.025` comes out as `1950.0249999999999`, inside the stated 1e-9; U12's `14.9` comes out as `14.899999999999999`, inside 1e-9; U13's `1.2 * 1500` is exactly `1800.0`, so `u = 1800` is not capped, as stated; U18's first boot cell is `343638232196`, index 29 for `B = 85` and 28 for `B = 83`, as stated. U21 has no fixed input (F10).

## G. Compare contract

Complete apart from the changes the findings make (new columns in A1, A5, B1, B2, B3, `listing_rows.csv`, `reading_rule.csv`; keys of B2 and the reading rule; 100 checks if F16 is taken). The 20 files, the exact-text list (which includes `A5_refuted.csv`, so refutations must agree exactly), the key columns and the format guard are unambiguous. `listing_rows.csv` keys are unique by construction (one row per kind, case and hour; the within kind is for `shown` only). State in 12 that the compare tool takes the expected keys of `listing_rows.csv` from the two sides, which must agree.

## H. Feasibility (base R, Python standard library)

Feasible. The shadow file parses in about 2 seconds in Python with `csv`; base R `read.csv` with `colClasses` "NULL" for the other 80 columns did the same job in the clock build. The heaviest pieces: P1 (one sort of up to 720 values per hour key, about 131,000 keys, cached by key) and the resampling (168 rows x 2,000 draws x 85 blocks, about 29 million multiply-adds); both run in well under a few minutes in either language. The 5-minute grids are trivial. Nothing needs a function that base R lacks; `pow`, `floor`, `sprintf("%.6f")` and sorting doubles behave identically on this arm64 machine.

## Second pass on version 1.1

Reviewed file: `ANALYSIS_SPEC.md` version 1.1, 599 lines, SHA-256 `b0699864fe08007f43b748d2ae169d58a31ea5cd303598cf511eefc22c5d06bf` (checked); `ANALYSIS_SPEC_v1.0.md` still `bc44d04a...a46373` (checked). Read in full, every change of section 16 traced to its section.

### Verdict: READY AFTER THREE SMALL TEXT CHANGES

Every finding of the first pass is resolved, and two of them have a gap. Three edits are still needed before the analysts start: R1, R2 and R3 below. They are text only and change no definition. Once they are applied word for word, the specification is READY and needs no third pass. R4 is optional.

- **R1 (required; two analysts could write different values).** In 8.3 the values of `label_differs`, `label_differs_central` and `label_differs_number` are not stated for the rows `main_central`, `main` (for `_central`) and the `shown` label rows. `reading_rule.csv` is compared byte for byte, so the gap must be closed. Replace the `label_differs` bullet of 8.3 with: "- On `label` rows: `label_differs` is 0 on `main`, blank on `main_central`, and on `L1`, `L3`, `L5` it is 1 if the label differs from the label of `main` of the same number, else 0. `label_differs_central` is blank on `main` and on `main_central`, and on `L1`, `L3`, `L5` it is 1 if the label differs from the label of `main_central` of the same number, else 0. `label_differs_number` is blank on every `shown` label row, and on every `precap` label row it is 1 if the label differs from the `shown` label of the same case id, else 0."
- **R2 (required; my own first-pass text leaked an expectation into the specification).** Section 13 item 4 says the Dead Run view "scales a 2 square mile hydrograph about thirtyfold by volume" and "its peak is then far above Difficult Run's". Both are numbers I saw, not rules; the analysts read section 13 too. Item 5 says "When only the floor scenario is unrefuted", which hints at which scenarios A5 will refute. Replacements:
  - Item 4, the bracket after "the Dead Run shape as the second view": "(the report states the scale `s` of check E04 and the largest `n_dead` of `A1_deadshape_rows.csv` beside the peak of Difficult Run in `A4_peaks.csv`, and says that a refutation of this view is a refutation of the shape, not further evidence against the main view; rows with state `impossible` are named as such)".
  - Item 5, last sentence: "When all unrefuted cases share one scenario, the `_unrefuted` range of `B2_envelope.csv` is a range over clocks only; the report then says so."
- **R3 (required, wording).** Open point 5 (section 14) still says "the clock set by the Little Falls flow at the estimate time (as in A1)". That contradicts the corrected 6.5 (F14). Replace with: "the clock set by the Little Falls reading at the estimate time itself (A1 uses the reading the run held, about 11 minutes older)".
- **R4 (optional; ruling on gap-fill 1).** The writer's choice is unambiguous and harmless, so it can stay. But it runs against the intent of F6: run properties (`lf_q`, `lf_age_min`, `dr_q`) are written on `app` rows, and only creek-water quantities are blank. `dr_age_min` is a run property. Preferred text in 6.1: add `dr_age_min` after `dr_q` in the list of columns written on `app` rows, and remove it from the blank list.

### Status of the first-pass findings

| Finding | Status | Where |
|---|---|---|
| F1 | RESOLVED. One gap remains in the `label_differs*` values (R1) | 8.1, 8.2, 8.3, 9.2 (18), 11 (B11, B12), 12, 13 (7), 14 (11) |
| F2 | RESOLVED | 7.2, 7.3, 7.10, 9.2 (11), 12, 14 (12) |
| F3 | RESOLVED | 6.5, 9.2 (6), 13 (3) |
| F4 | RESOLVED | 7.2, 7.5, 8.2, 9.2, 13 (7) |
| F5 | PARTIAL. The report note is in, but it carries my numbers (R2) | 13 (4) |
| F6 | RESOLVED (`dr_age_min`, see R4) | 6.1, 6.2 |
| F7 | RESOLVED | 6.1 |
| F8 | RESOLVED | 11 |
| F9 | RESOLVED | 11 (M01, M02) |
| F10 | RESOLVED. U21's fixed input is right: 2 outside, 2 missing, 1 evaluated, 0 below | 11 (U21) |
| F11 | RESOLVED | 11 (S15, S17) |
| F12 | RESOLVED | 2.2 |
| F13 | RESOLVED. 38 columns counted | 6.1, 9.2 (1) |
| F14 | PARTIAL. 6.5 is corrected; open point 5 still has the old wording (R3) | 6.5, 14 (5) |
| F15 | RESOLVED | 7.5, 7.9, 9.2 (9, 14) |
| F16 | RESOLVED. The set of hours is named | 11 (I04), 9.2 (19) |
| F17 | RESOLVED | 14 (12) |
| F18 | RESOLVED. Gap in values (R1) | 8.2, 8.3 |
| F19 | RESOLVED | 7.1, 9.2 (10) |
| F20 | PARTIAL. All four notes are in; one carries a hint (R2) | 13 (3, 5), 14 (14) |
| F21 | RESOLVED | 7.3, 4.6 |

Open-point rulings: all 24 are RESOLVED as ruled.
- 11 and 12 are rewritten in 14 to match F1 and F2.
- 14's wording is changed as asked.
- 19 is now carried by 6.1 and 6.2, which blank the creek columns on `app` rows.
- 5 needs R3.

### Gap-fills and added wording

1. `dr_age_min` blank on `app` rows: unambiguous and acceptable; R4 is preferred.
2. Five label rows per number (`main`, `main_central`, `L1`, `L3`, `L5`), 40 rows: correct. My 38 came from F1 and was written before F18 added `main_central`. 2 x (9 + 6 + 5) = 40 is right. The values of the `label_differs*` columns on the new row are the gap of R1.
3. "for that number" in 8.1: correct, and it is what F1 meant.
4. The sentence on `app` rows in 6.1 and 6.2: correct, and it adds no number.
5. Row order of 8.2 (`row_type`, then `number`, then the cases): stated and consistent with "9 for `shown`, then 9 for `precap`". `refuted_event` blank on every row that is not `case_main`: consistent with 8.2 and with the key list.

### Internal consistency

- **Files:** 20; 9.2 and 12 agree.
- **Checks:** 100. The table holds U01 to U24, S01 to S28, E01 to E09, G01 to G14, B01 to B12, I01 to I04 and M01 to M09, and the count line says U 24, S 28, E 9, G 14, B 12, I 4, M 9. The order sentence of 11 lists I01 to I04.
- **Row counts:** `B2_errors` 3 x 2 x 7 x 2 x 3 x 3 = 756; `reading_rule` 40; A1 232 with 38 columns (counted); `A1_deadshape_rows` 18 columns; `A5_refuted` 15 rows with 14 columns (two new); B1 16 columns; B3 23 columns; `listing_rows` 13 columns.
- **Keys:** B2 `source,period,group,number,clock,scenario`; reading rule `row_type,number,clock,scenario`. Both are unique under the stated orders (`case_main` by `number,clock,scenario`; `case_lag` and `label` by `number,scenario`).
- **Sets and orders:**
  - Every new count names its set: I04 (set of the real case, group `lf_rising`, period `test`); `n_below_lf_alone` (the evaluated points); `n_below_truthgrid` (433 truth-time points, missing skipped); `n_within_breaks_floor_lf_below` (the hours of that row).
  - Every changed file states its full row order (B1, B2, B3, A5, the listing, the reading rule).
  - B12 now reads `<shown>:<precap>`.
- **Section references:** checked; none points to a wrong section.
- **Small point, no change needed:** B3 and B2 write `refuted_event` on the placebo rows too; the rule says so (same clock and scenario), so it is unambiguous.

### Leak check

Apart from R2, none of my "numbers seen by the reviewer" is in version 1.1: no P0 value, no minutes, no minimum flow at the falls, and no statement of which scenario is refuted. The band "between 45 and 75 minutes" in 13 item 3 is symmetric about the plan's 60 and is a report rule, not an expected value.
