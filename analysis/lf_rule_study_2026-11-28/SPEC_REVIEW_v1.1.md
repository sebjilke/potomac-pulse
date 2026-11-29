# Review of the analysis specification, version 1.1

2026-11-29. Independent review of `ANALYSIS_SPEC.md` version 1.1 (1,100 lines, SHA-256 `577e3be37fe9fcb77bfa4082628eb0e7f6c71a26cca35107c82b4f1023470f1b`, checked), against `PLAN.md` version 4, `PLAN_AUDIT_v3.md`, the app's code and the input files. Read-only, except this file. I wrote my own counting code (Python standard library, `python3 -I`, scripts in my scratch folder `spec_review_v11/`) and did not open the writer's scripts. I computed no error, no share badly off, no mean of a number against a yardstick, and no comparison of a number of this study with a yardstick. The only result-like figures here are counts of hours and the values of rho, YE and CEF on the eleven named hours, which the task allows. I did not count group G17 (it is picked by comparing a yardstick with 1.2 x L) and did not open any sealed data.

## 1. Verdict

**Ready after changes.** One blocker, one major, sixteen minor findings.

The specification is careful and mostly complete. Every count I recounted matches the file exactly, all eleven hand-worked hours match to every digit, and the wording of check (d) reproduces the first look's five counts exactly when coded from the text alone. The blocker is a check id that two analysts can spell in two ways. The major finding is that one consequence rule of the plan (section 11: the Edwards Ferry cap becomes a candidate only if R4 qualifies AND R6 holds up) is not carried, and the text as written says the opposite for CEF. The rest are wording gaps, one convention that should be named (the time of the second Edwards Ferry stage against the 22.5-minute placement), and missing "may not say" items.

## 2. Findings, most serious first

### 1. BLOCKER. Section 10, check ids `AC01` to `AC09`: `<step>` is not defined.
**What is wrong.** The id is `AC<nn>_<scope>_<step>`. In `row_accounting.csv` a step has both a number (`step` column: 0, 1, 2) and a name (`condition`: `rl_rises`, `creek_heavy`, `no_usable_volume`). One analyst can write `AC01_creek_split_central_0`, the other `AC01_creek_split_central_rl_rises`. `checks.csv` must be byte for byte equal, so the files would differ. No example is given (the G, HE and D ids have one).
**Put in its place** (table row `AC01_...` of section 10): "id `AC<nn>_<scope>_<condition>`, with `<condition>` the name of the step in 11.2 (`rl_rises`, `creek_heavy`, `no_usable_volume`); for example `AC01_creek_split_central_rl_rises`, `AC09_creek_split_short_no_usable_volume`."

### 2. MAJOR. Sections 8.6 and 13 (item 9): the plan's condition for CEF as a candidate is not carried; the text says the opposite.
**What is wrong.** Plan section 11: "CEF qualifies under R4 **and** R6 reads 'holds up where it acts': the Edwards Ferry cap goes to the check on new rises as a candidate." Spec 8.6 says for CEF: "Qualifying means 'a candidate for the check on new rises'", and section 13 item 9 says "qualifying under R4 means 'a candidate for the check on new rises' only". R4's all-hours condition is nearly automatic for CEF (it differs from P on about 3% of hours; plan audit, open point 6), so R4 alone is a weak bar. As written, the report may call CEF a candidate on R4 alone while R6 reads "unclear" or "lets through more than it rescues". This leans toward CEF. Plan section 11 also fixes the other branches ("lets through more than it rescues": closed in this form, today's cap stays; "unclear": stays a lead, nothing built), and the spec does not carry them.
**Put in its place.**
- 8.6, replace the sentence "Qualifying means ... never means 'adjust now'." with: "For C125 and F0, qualifying means 'a candidate for the check on new rises'. For CEF it does not on its own: CEF is a candidate for the check on new rises only if its R4 label is `qualifies` AND the R6 label (8.8) is `holds up where it acts` (plan section 11). It never means 'adjust now'."
- 8.8, add at the end of the rows: "`R6,CEF,candidate,<yes or no>`: `yes` if `R4,CEF,label` is `qualifies` and `R6,CEF,label` is `holds up where it acts`, else `no`." (R6 then has 67 rows; `readings_ef.csv` 254; update 8.9's total and 11.5.)
- 13, new item: "that CEF is a candidate for the check on new rises unless the row `R6,CEF,candidate` is `yes`; if R6 reads `lets through more than it rescues`, the report says that the Edwards Ferry cap is closed in this form and today's cap stays on this record; if R6 reads `unclear` (with or without harm at one end), it says that CEF stays a lead and nothing is built on it (plan section 11)."
- Keep `R4,all,k_of_3` as defined (it is R4 of plan section 7), but 13 item 21 should add: "`k of 3 qualified` is said together with the `candidate` row of R6 for CEF."

### 3. Minor. Section 3.9: the time of `S2` against the 22.5-minute placement is a convention that should be named.
**What is wrong.** I checked that `lfCap` equals the hourly `lf_discharge` stamped at `t - a` on all 129,534 estimate hours. Under the placement used for every other hourly value (start of the hour plus 22.5 minutes, 3.5; the clock build calls an hourly value a median placed there), the water of `L` is at Little Falls at `t - a + 0.375` hours, so its Edwards Ferry stage would be at `(t - a + 0.375) - lag`. The spec reads it 22.5 minutes earlier, at `t - a - lag`. The sentence in 3.9 ("the Edwards Ferry stage is therefore read with the same placement convention as Little Falls") is true for the reading of the stages but not for the time given to `L`. This is the plan's literal wording, and it is the same convention as `Y1`, which carries the rise over `clock0 + a` from the stamp. With it, `YE` and `Y1` aim at the same moment (both 22.5 minutes after `t + c`), so R7 (c) stays like for like. Changing only `S2` would make `YE` aim exactly at the yardstick and `Y1` 22.5 minutes late, which would tilt R7 (c) toward `YE`. So I recommend keeping the rule. But it is material: with `S2` at the placed time, G16 (`rho >= 1.10`) would hold 3,964 base rows instead of 4,563, and the median of `ln(rho)` as written is about 1.09 times that of the other convention (counts and a property of the number, not a comparison with a yardstick). It must not be left unnamed.
**Put in its place** (3.9, after the formula): "Convention (named, not a fork of the plan): `L` is the hourly value stamped `t - a`. `S2` is read at `t - a - lag`, taking the stamp as the time of `L`'s water, not the placed time `t - a + 0.375` h. This is the convention of `Y1` (its horizon `clock0 + a` also runs from the stamp), so `YE` and `Y1` aim at the same moment. Read at the placed time, G16 would hold about 13% fewer base rows." Add it to section 16 as point 14 for the orchestrator to confirm.

### 4. Minor. Section 9.5: what the check string holds on a fallback hour is shown only by example.
**What is wrong.** HE04 writes `k` as `2.460000` and writes `S2` although `S1` is missing; HE06 writes both stages although `S1` is out of range. A program that sets `k` blank on a fallback hour, or that stops reading after the first missing stage (short-circuit), writes another string and fails a correct check.
**Put in its place** (9.5, after "the check string of an hour is ..."): "Both stages are always read, also when the other one is missing; `k` is always the exponent of 3.8 from the temperature, also on a fallback hour; a stage that is present but outside 2.5 to 20.0 ft is written with its value. Only a stage that `EF` returns as missing is the empty field."

### 5. Minor. Section 1: R element-wise minimum and maximum.
**What is wrong.** Section 1 asks for vectors in R. `min(u, 1.2 * L)` and `max(1.0, rho)` on vectors collapse to one number in R. B03 and X01 to X03 would catch it, but the spec should say it.
**Put in its place** (section 1, R bullet): "On vectors use `pmin` and `pmax` for every `min` and `max` of a rule (`min(u, 1.2 * L)`, `max(1.0, rho)`, `max(P, Y0)`, `max(0.0, ...)`, `min(max(Q, 1400.0), top)`); `min` and `max` only on single numbers."

### 6. Minor. Sections 5.3, 2.2, B05, B06: the period of a unit has no column.
**What is wrong.** 5.3 says the creek-heavy units `E2, E7, E8` are of "period `pre2020`", and B06 counts light units "`pre2020`:`from2020`". But `b5`'s `period` column holds `design` and `test`, and neither `period` of `units` nor `period` of `b5` is in the columns read (2.2). I checked: the two columns agree on all 86 units, and no unit's `start_key`, `onset_key` or `a` lies on the other side of 2020-01-01 from its label, so the counts cannot differ. Still the analyst must guess where the split comes from.
**Put in its place** (2.2, `units`): add `period` (text) to the columns read; (5.3): "the period of a unit is `period` of its row in `units` (`pre2020` or `from2020`)".

### 7. Minor. Section 6.8: an empty G17 set.
**What is wrong.** Only U40 says that on an empty set every value other than `n` is blank. 6.8 itself defines `n_in_g15` and `n_cef_below` as counts, which an analyst could write as `0`.
**Put in its place** (6.8, end): "If `n` is 0, `n_in_g15`, `share_in_g15`, `n_cef_below` and `share_cef_below` are blank. If `n` is above 0 and `n_in_g15` is 0, `n_in_g15` and `n_cef_below` are `0`, `share_in_g15` is `0.000000` and `share_cef_below` is blank."

### 8. Minor. Section 10: `checks.csv` after a stop.
**What is wrong.** The order of work (D at step 4, G at step 6, CA at step 8) differs from the order of the table (G before D). After a stop, "rows not reached are absent" can be read as "rows after the failing row in table order" or "rows not yet computed". Two analysts who stop at the same check could write different files. This affects only a failed run.
**Put in its place:** "After a stop, `checks.csv` holds every row computed so far, in the order of the table; rows not computed are absent."

### 9. Minor. Section 13: groups picked with hindsight are not named.
**What is wrong.** Plan section 5 says the groups are "all picked on what was known at the hour of the estimate, except where said", and only groups 10 and 14 are said. But G04 and G05 use the rise list (built from the whole rise, its peak included), G06 and G07 also the creek volume of the whole rise, and G08 the windows of all 225 units. No reading uses them, so nothing is biased, but the report could call them "fixed at the hour".
**Put in its place** (13, new item): "that G04 to G08 are fixed at the hour of the estimate: they come from the rise list and the unit windows, which were built knowing the whole rise (its peak; for G06 and G07 also the creek volume of the rise). They are description; no reading uses them."

### 10. Minor. Section 13: plan section 10 (what the study cannot show) is not carried into the report.
**What is wrong.** The report must lead with plan section 0, points 1 to 8 (carried). The new limits of plan section 10 are not listed anywhere: whether the 64 to 36 split is right; how the Edwards Ferry numbers do when that gauge is iced or faulty (no hour is removed for ice; a faulty stage passes straight into rho); whether the lag above 12,050 cfs is right.
**Put in its place** (13, after the paragraph on section 0): "The report also states the limits of plan section 10: whether any number is close to the real flow at Great Falls; anything about creeks without a gauge; the live job's fresher readings; anything outside 1,400 to 20,000 cfs where the clock is held; whether the 64 to 36 split is right; the Edwards Ferry numbers on an iced or faulty gauge (no hour is removed for ice, and a faulty stage passes into rho); whether the lag above 12,050 cfs is right; and that the cold-water exponent never applies in the earlier years, because the replay has no temperature before 2020 (I03)."

### 11. Minor. Section 13: YE as a candidate for the card.
**What is wrong.** Plan section 11: "R7 (c) 'Edwards Ferry adds' ... becomes a lead for a separate question ... It is not a candidate for the card from this study." Item 9 forbids "any variant should be built" but not "YE is a candidate".
**Put in its place** (13, new item): "that YE is a candidate for the card or for the check on new rises; R7 (c) `Edwards Ferry adds` makes it only a lead for a separate question (a number to hold the card against), under its own plan."

### 12. Minor. Section 13 item 23 against plan expected outcomes 8 and 9.
**What is wrong.** Item 23 forbids "a reading ... from `bands_ef.csv`" and item 19 a finding from G17. But the plan's expected outcomes 8 (R5b) and 9 (group 14) can only be checked against `bands_ef.csv` and `cap_failed.csv`. The report needs to say whether each guess came true.
**Put in its place** (13, item 23, add): "Saying whether the plan's written guesses (plan section 9, outcomes 8 and 9) came true, from `bands_ef.csv` and `cap_failed.csv`, is allowed; it is a check of a guess, not a reading, and carries no label."

### 13. Minor. Sections 6.5 to 6.7 against plan section 6: the old numbers on the new groups.
**What is wrong.** Plan section 6: "For every number, group ..." and "13 numbers on 17 groups ... about 2,700 cells ... about 5,900 paired intervals". The spec puts `P_NEW, C125, F0, C110, C130, C140, F1` in no cell and no paired row on G15, G16, G18 to G21, and has 5,232 intervals (1,728 + 960 rows, two statistics each). The cell count (2,688) is close to the plan's by coincidence. Nothing reads these rows, so no reading changes. Open points 6 and 7 name the number lists but not that the plan's count is not met.
**Put in its place** (16, point 6, add): "This departs from plan section 6 ('every number', about 5,900 intervals): the numbers `P_NEW, C125, F0, C110, C130, C140, F1` get no cell and no paired row on G15 to G22; the spec has 5,232 intervals. No reading uses them." Or, at small cost, add `C125-P` and `F0-P` on G15 and G16 to `paired_ef.csv` as description (48 rows).

### 14. Minor. Section 16, open point 3: count the G15 hours on which CEF equals P.
**What is wrong.** The writer did not count them. I did (a count of hours where two numbers are equal; no yardstick): over all base rows, 6 of the 4,000 hours with `u > 1.2 * L` and `rho > 1.0` have `CEF == P`. Small, but R6's paired differences are exactly zero there, and a stated count stops any doubt.
**Put in its place:** information row `I07_g15_cef_eq_p`: "base rows with `u > 1.2 * L`, `rho > 1.0` and `CEF == P`; `got` the count (the reviewer's count is 6)". `checks.csv` then has 553 rows.

### 15. Minor. Section 9.6 and I06: one more identity could stop the run.
**What is wrong.** `YE_run = YE` and `CEF_run = CEF` wherever `L <= 12050.0` is an identity like X01 to X03, not information. As information it never stops a wrong run lag.
**Put in its place (optional):** move I06 to `X04_run_equals_main_low`, expected 0, stopping.

### 16. Minor. Section 9.5, HE04.
"neither neighbour is usable (stages None and None)" is Python wording and uses "usable" in the wrong sense (3.8 uses "usable" for the range). Write: "neither neighbour is in the map (both hourly values blank); S1 is missing."

### 17. Minor. Numbering.
There is no section 14 (13 is followed by 15). Either renumber or write "(section 14 is not used)". Several references say "section 15" and "section 16"; keep those numbers if a placeholder is added.

## 3. The plan items

| Plan item | Status | Where |
|---|---|---|
| One set of hours; a missing Edwards Ferry reading does not drop an hour (2) | carried | 4.5, 5.2 |
| Fallback hours counted per period and group, "and also shown apart" (2) | carried (counted in FB; shown apart through the valid-ratio groups G20, G21 and `n_fallback`; no cells on the fallback hours alone, which would only repeat Y0 and P) | 5.7, 5.8 |
| Edwards Ferry stage from `ef_stage` of the hourly file, read by the same rule, no gap filled (2) | carried | 3.8 |
| Early lag `LOW_P, pre2020`, A 5.268869, B -0.352907, held 1,400 to 12,050; no fit (2) | carried (coefficients checked in `fits.csv`) | 3.8 |
| All-years lag used by no number; only check (d) uses the rounded form (2) | carried | 9.4 |
| Split 0.64 and 0.36 (2) | carried | 3.9 |
| The app's two laws; cold at or below 10 C when known; stage 2.5 to 20.0 ft; `tempC` of the hour (2, ruling 6) | carried (checked against `scheduled-update.js` 1041 to 1045 and `EF_MODEL`) | 3.8 |
| Rounding `floor(x + 0.5)` (3) | carried | 3.7, 4.5 |
| YE = L x rho, no cap, no lower limit (3) | carried | 4.5 |
| CEF = min(u, 1.2 x L x max(1, rho)) (3) | carried | 4.5 |
| YE_run, CEF_run on the two high-flow groups only, description (3, ruling 12) | carried | 4.5, 6.5 |
| rho: S1 at t - 0.64 lag, S2 at t - a - lag, k from the hour (3) | carried (see finding 3 on the convention) | 3.9 |
| Fallback: a stage missing or outside 2.5 to 20.0 ft; no age as for Y1 (3, ruling 6, open point 2) | carried | 3.9 |
| No upper bound; counts above 1.5 and 2 per period; one description row without them (3, ruling 17) | carried | 3.9, 5.7 (G22), RH |
| Yardsticks and clocks unchanged; YE and CEF scored at all three clocks (4) | carried | 4.5 |
| Group 12 = G15 (capped and rho > 1) | carried | 5.7 |
| Group 13 = G16 (rho >= 1.10) | carried | 5.7 |
| Group 14 = G17 per yardstick and clock, description, two counts, denominator within group 12 (5, ruling 8) | carried | 5.7, 6.8 |
| Groups 12 to 14 formed after old readings are taken out (5) | carried | 5.7 |
| Group 12 split by Little Falls rising (5, open point 4) = G18, G19 | carried | 5.7 |
| Ice count on groups 12 and 13 per period, none removed (5, open point 3) | carried (checked against `ICE_CHECK`: months 10, 11, 0, 1, 2 of `getUTCMonth`, so November to March) | 3.8, IC |
| Paired difference YE against Y0 and against Y1 (6) | carried | 6.7 |
| "Every number" on every group; about 5,900 intervals (6) | not carried in full (finding 13) | 6.5 to 6.7 |
| R4 with three candidates, k of 3, never ranked (7) | carried | 8.6 |
| R4 consequence for CEF needs R6 too (11) | **not carried** (finding 2) | 8.6, 13 |
| R5b bands below 1.0, 1.0 to 1.05, 1.05 to 1.10, 1.10 to 1.20, 1.20 and above, three statistics per yardstick, period, clock (7) | carried (plus a sixth row `fallback`, open point 2) | 7.1 |
| R6 on group 12, two measures, both wholly below zero in all twelve cells (7, ruling 1) | carried | 8.8 |
| R6 closing label at the central clock in both periods against yardstick 2; harm at an end reads "unclear, harm at the named end" (7, ruling 5) | carried | 8.8 |
| R6 gate 100 hours in both periods at the central clock; count of hours with P already badly high (7) | carried | 8.8 |
| R7 on the hours with a valid ratio; all hours beside it (7, ruling 10) | carried | 8.9 |
| R7 (a) against P, rising and all hours (7) | carried | 8.9 |
| R7 (b) against Y0, rising and all hours, largely known (7, ruling 2) | carried | 8.9, 13 item 20 |
| R7 (c) against Y1, label on rising hours only (7, ruling 2 with refinement) | carried | 8.9 |
| R4 and R6 on all hours of their groups, fallback included (ruling 10) | carried | 8.6, 8.8 |
| Stopping check (d), the first look's choices (8, ruling 7) | carried (line-by-line match with `ef_ratio.py`; my code from the spec text gives the five counts exactly) | 9.4 |
| Stopping check (e), at least six named hours of the six kinds (8, ruling 7) | carried (eleven hours, all kinds) | 9.5 |
| Three identities that stop the run (8) | carried (over all base rows, stricter than the plan) | 9.6 |
| Forced items of plan section 8 for the new numbers | carried | 13 items 19, 20, 22 |
| Section 12 statements, old and new | carried, with the gaps of findings 2, 9, 11 | 13 |
| Section 0 points 1 to 8 lead the report | carried | 13 |
| Section 10 limits | not carried (finding 10) | 13 |
| Section 18 kept out | carried (no event, no log rows, analysts barred from the first look's folder) | header, 0 |
| Ruling 23.1 to 23.19 | carried as section 15 says; I checked 5 (c), 10, 13, 17 and 18 in the text and 5 (c) in the counts | 15 |
| Notes 1 to 6 of plan section 16 | carried | 5.2, 8.1, 8.4, 8.5, 8.3, 5.6, 5.8 |

## 4. The counts I recounted

My own code, written from the spec text only. Every count below equals the file's.

| What | Mine | File |
|---|---|---|
| Base rows, design and test | 120,783 (60,663; 60,120) | same |
| Fallback base rows, design:test (I04) | 600:2262 | same |
| Fallback reasons, unreadable:out of range:age blank; valid rho exactly 1.0 design:test (I05) | 2713:149:0:2141:2537 | same |
| G15 `caps_differ`, central / long / short, design-test-test_cut | 1,841-1,993-1,833 / 1,842-1,996-1,836 / 1,839-1,990-1,830 | same |
| G16 `ef_front` | 2,360-2,021-1,927 / 2,361-2,020-1,926 / 2,358-2,011-1,917 | same |
| G18 `caps_differ_rising` | 813-735-674 / 813-735-674 / 811-735-674 | same |
| G19 `caps_differ_not_rising` | 1,028-1,258-1,159 / 1,029-1,261-1,162 / 1,028-1,255-1,156 | same |
| G20 `all_valid_rho` | 58,905-57,284-53,767 / 58,898-57,359-53,845 / 58,939-57,301-53,775 | same |
| G21 `lf_rising_valid_rho` | 4,282-4,248-3,976 / 4,281-4,257-3,985 / 4,281-4,253-3,981 | same |
| G22 `all_rho_le_1_5` | 59,391-59,167-55,629 / 59,384-59,320-55,785 / 59,425-59,218-55,671 | same |
| FB, central clock, all 21 groups, three periods (FB01 to FB63) | as the table of 5.8, row by row | same |
| FB, group `all`, long and short | 582-2,044-2,023; 582-2,000-1,979 | same |
| RH, all three clocks | 96:22, 83:14, 83:14 | same |
| IC, central | G15 610-371-371; G16 938-543-543 | same |
| RB, all 36 bands of R5b | as the table of 7.1, cell by cell (central 211/400, 612/760, 388/418, 467/428, 408/438, 19/60) | same |
| AC, three scopes | 5052:0:5052, 5052:445:4607, 4607:517:4090; 5047, 445, 512, 4090; 5034, 445, 499, 4090 | same |
| Section 5.6 (carried), all 15 rows at three clocks, design-test-test_cut, `creek_rest` included | every value | same |
| BD, the 32 central bands of section 7 | every value | same |
| X01 to X03 over all base rows | 0, 0, 0 | 0 |
| I02 `ef_stage` | 127773:11:105 (smallest 2.47) | same |
| I03 `tempC` | 48288:15114:1109; none before 2020 | same |
| Estimate hours with blank age | 0 | 0 |
| M05 to M08 | 0, 0, 0, 0 | 0 |
| Check (d), D01 to D05, from the wording of 9.4 | 124456, 1833, 1127, 39416, 1297 | same |

Not recounted: G17 (`cap_failed`, rows GE of G17, by the task's limits), M09 (it compares a yardstick with 1.2 x L), M01 to M04 and I01 (carried; I01's 871 is consistent with my old-reading counts), the per-group counts at the long and short clocks of FB other than group `all` (they are not checks), the 9.1 to 9.3 targets (copied values).

## 5. The hours of check (e)

I redid all eleven hours with my own code, every intermediate value printed (lag, both `tau`, `lo0`, both neighbours, `w`, `S1`, `S2`, `S1 / S2`, `rho`, `L * rho`, `(1.2 * L) * max(1.0, rho)`, `YE`, `CEF`, and the run variant with its own `tau`, `S1`, `S2`). Every value agrees with 9.5 to the 12 digits printed there, and all eleven check strings are identical character for character. This includes the fallback hours HE04 (S1 missing) and HE06 (S1 above 20.0 ft), the one-neighbour hour HE05 (`cHi - tau = 66194.848877`), the hours above 12,050 cfs (HE02, HE06, HE07, HE09, HE10, with the run lag 5.893552 h and for HE10 6.788230 h), the cold hours HE03 (10.0) and HE08 (0.0), and HE09 with an age of 2.0. All eleven hours are in the reading set at all three clocks. I also checked HE02 and the lag values in base R: identical to 17 digits.

So check (e) now has an independent derivation behind it (open point 9).

## 6. The 13 open points of section 16

| # | My recommendation | Agree with "as written"? |
|---|---|---|
| 1 | As written. | yes |
| 2 | (c), the sixth row `fallback`. | yes |
| 3 | As written, plus the count of finding 14 (6 base rows of that kind have `CEF == P`). | yes, with an addition |
| 4 | As written. The order of the rules is right and U37 covers the cases. | yes |
| 5 | As written. | yes |
| 6 | As written, but name that plan section 6's "every number" and its count are not met (finding 13). | yes, with a note |
| 7 | As written. | yes |
| 8 | As written. Add to the report's limits that the cold exponent never applies before 2020 (finding 10). | yes |
| 9 | As written; it is now independently reproduced (section 5). | yes |
| 10 | As written; fix the id (finding 1). | yes, with the fix |
| 11 | As written; optionally make I06 a stopping identity (finding 15). | yes |
| 12 | As written. | yes |
| 13 | As written; my counts confirm the writer's, not the audit's rough ones. | yes |

I add a point 14 for the orchestrator to confirm: the time convention of `S2` (finding 3). My recommendation is to keep the rule as written, for parity with `Y1`, and name it.

## 7. What I could not check

- Section 2 (divergence), on the parts I did not run: the bootstrap, the percentiles, `%.6f` output and the reading rules are carried from version 1.0 and were not re-run; I read them and spot-checked U04, U22, U23, U25-type formatting in Python and R.
- Unit tests: I computed U04, U06, U07, U11 (Y1), U15, U22, U23, U27, U28, U30, U31, U42 and part of U32, and checked U33, U37, U39, U40, U41 by hand against the rules. All agree. I did not run U01 to U03, U05, U08 to U10, U12 to U14, U16 to U21, U24 to U26, U29, U34 to U36, U38 in code.
- G17 and every count that compares a yardstick with 1.2 x L.
- Run time: I estimate about 2,688 paired rows x 10,000 draws x up to 85 blocks, about 2.3 billion inner steps; in pure Python that is some minutes to under an hour, as the spec says. Nothing in the new parts is costly without need.
- Whether the replay's `tempC` was used by the replay for its own Edwards Ferry law on every hour (the spec takes it as "the temperature the app had"); I did not read the replay program.
- Whether the plan's flagged hours (`truthDependentHard`) are themselves picked on the outcome; this is carried from version 2 and ruled, and I did not review it.
