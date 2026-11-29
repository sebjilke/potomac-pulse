# Analysis specification: the simple rule built on Little Falls, the cap, and a cap that also reads Edwards Ferry, judged against two yardsticks (version 1.3)

Version 1.3, 2026-11-29, written BEFORE any analyst started. It revises version 1.2 (kept unchanged as `ANALYSIS_SPEC_v1.2.md`, SHA-256 `99baebaa348daf3d56da0c6b485a8f46da6524ec321d022bc033094c91c0a462`) after the second review pass (`SPEC_REVIEW_v1.2.md`). Version 1.2 revised version 1.1 (kept unchanged as `ANALYSIS_SPEC_v1.1.md`, SHA-256 `577e3be37fe9fcb77bfa4082628eb0e7f6c71a26cca35107c82b4f1023470f1b`) after its independent review (`SPEC_REVIEW_v1.1.md`, 17 findings, all accepted). Version 1.1 revised version 1.0 (2026-11-28), which is kept unchanged as `ANALYSIS_SPEC_v1.0.md` (SHA-256 `e4eaf9a3caaa952cb2f819b46d769b06bd2a38e546a9494928e713808dda1c8f`). Nothing in this file is a result. It defines computations and states no expectation about what any error, share, mean or comparison will show. The only numbers it quotes are counts of hours and rows (data coverage), counted by the writer with small scripts that compute no error, no share badly off and no comparison of any number of this study with a yardstick; values copied from earlier studies' output files (the targets of the stopping checks, section 9); and the values of rho, YE and CEF on the 11 named hours of check (e), worked out step by step in 9.5.

Authority: `PLAN.md` of this folder (version 4). Its section 21 holds the rulings on the audit of version 3 (`PLAN_AUDIT_v3.md`), its section 22 the owner's ok to version 3, its section 23 the rulings on the 19 open points of version 1.0 of this specification. Version 2 of the plan (the owner's confirmation: "1. yes 2. ok 3. same", with the six notes of the orchestrator, plan section 16) and the audit `PLAN_AUDIT.md` (findings 1 to 20, plan section 14) stand. The facts about the earlier studies are in `FACTS.md`. This file adds no analysis that the plan does not name, except what keeps the machinery sound (checks, sensitivity period), and drops none that it names. Where the plan, its rulings or an earlier specification left more than one reading, or two of them disagree, the choice written here is listed in section 16 ("Open points for the orchestrator") and is confirmed by plan section 24. The 19 open points of version 1.0 are settled by plan section 23; section 15 lists how each was applied, and the word "provisional" is gone from every settled point. **The rise of 28 to 29 November 2026 (plan section 18) is suspended until the owner has chosen and is not part of version 1.3.**

This is ANALYSIS ONLY. Nothing in the app changes. No rule, setting or lower limit computed here is a proposal for the estimate.

Words. A **yardstick** is what a number is measured against; neither yardstick is the real flow at Great Falls (there is no gauge there). A **lower limit** is a rule that keeps the shown number from going below some value (F0 and F1). Where this file copies a rule word for word from an earlier specification the source is marked `[source: ...]`: `cb` = `analysis/clock_build_2026-11-27/ANALYSIS_SPEC.md` (version 1.2) with its clarifications C1, C2; `ck` = `analysis/creek_look_2026-11-27/ANALYSIS_SPEC.md` (version 1.2) with its clarifications C1 to C3; `cap` = `analysis/cap_study_2026-11-26/ANALYSIS_SPEC.md` (version 1.2); `ef` = `analysis/cap_first_principles_2026-11-28/scripts/ef_ratio.py` (the first look at the Edwards Ferry ratio; used only for check (d)). The analysts cannot read those files; the text here is the whole rule. Names change in one place only: what `cb` calls "the truth" and `ck` calls "the truth" or "the flow at the falls" is called here a yardstick: yardstick 1 is `cb`'s common truth (Little Falls at the exact time `t + c`), yardstick 2 is `ck`'s "floor" case (yardstick 1 minus the Difficult Run flow read earlier by its share of the clock). `ck`'s "floor" is NOT the lower limit of this study. The **lag** is the time water takes from Edwards Ferry to Little Falls; the **clock** is the time from Great Falls to Little Falls (the two are different things in this file).

Two analysts, one in Python (standard library) and one in R (base), work from THIS FILE and the input files of section 2 ONLY. They cannot see each other. The aim is output files that are byte for byte identical (section 11). Every number must agree within 0.01.

## Changes from version 1.2

One line per new finding of `SPEC_REVIEW_v1.2.md` (finding 5 concerns the plan only). No count changes.

1. Finding 1 (blocker): the full sort key of `paired_ef.csv` is stated; on G15 and G16 the six pairs run in one fixed order inside every block of clock and yardstick (6.7, 11.1).
2. Finding 2: the time convention of `S2` is a limit the report must state (13).
3. Finding 3: the inputs of the identities include `YE_run`, `CEF_run` and `rho_run` (9.6).
4. Finding 4: wording of the Authority sentence, the heading of section 16, and the introduction of section 12.

## Changes from version 1.1

One line per finding of `SPEC_REVIEW_v1.1.md` (all accepted). Nothing else changed.

1. Finding 1 (blocker): the id of the AC checks is `AC<nn>_<scope>_<condition>` with the step name, with examples (section 10).
2. Finding 2 (major): CEF is a candidate only if R4 is `qualifies` AND R6 is `holds up where it acts`; new row `R6,CEF,candidate` (8.6, 8.8, 8.9, 11, 12 U43, 13 items 9, 21, 25). `readings_ef.csv` 254 rows.
3. Finding 3: the time of `S2` against the placement is named as a convention (3.9) and listed as point 14 of section 16, confirmed by the orchestrator. The rule is unchanged.
4. Finding 4: what the check string of (e) holds on a fallback hour is stated (9.5).
5. Finding 5: R uses `pmin` and `pmax` on vectors (section 1).
6. Finding 6: `period` of `units` is a column read, and the period of a unit comes from it (2.2, 5.3).
7. Finding 7: the blanks and zeros of an empty or G15-free G17 set are stated (6.8).
8. Finding 8: what `checks.csv` holds after a stop is stated (section 10).
9. Finding 9: new statement that G04 to G08 are not fixed at the hour (13 item 26).
10. Finding 10: the limits of plan section 10 go into the report (13, after the paragraph on plan section 0).
11. Finding 11: new statement that YE is not a candidate for the card or the check on new rises (13 item 27).
12. Finding 12: saying whether the plan's guesses 8 and 9 came true is allowed, without a label (13 item 23).
13. Finding 13 (second option): cells of `C125` and `F0` on G15 and G16 in `cells_ef.csv` (1,332 rows) and the pairs `C125-P`, `F0-P` on G15 and G16 in `paired_ef.csv` (1,008 rows), description only; the other old numbers get none on G15 to G22; 5,472 intervals; no ranking (6.5, 6.7, 11, 13 item 28, 15 point 18, 16 points 6 and 7).
14. Finding 14: information row `I07_g15_cef_eq_p` (10; 16 point 3).
15. Finding 15: the run identity is the stopping check `X04_run_equals_main_low`; the id `I06` is not used (9.6, 10, 12 U41, 16 point 11). `checks.csv` has 554 rows.
16. Finding 16: the wording of HE04 (9.5).
17. Finding 17: "section 14 is not used" is written; sections 15 and 16 keep their numbers.
18. Section 16: all 13 points are confirmed (plan section 24) in place of provisional; point 14 is added.

## Changes from version 1.0

1. **Added, from plan version 4 (the Edwards Ferry part).** Inputs: column `ef_stage` of the hourly file and the replay's `tempC` (2.2). The early lag `lagE` and the Edwards Ferry law (3.8). The ratio `rho` with its fallback (3.9). The numbers `YE`, `CEF`, `YE_run`, `CEF_run` (4.5). The groups G15 to G22 (5.7; plan groups 12, 13, 14 and the pieces of them that readings need) with their expected counts (5.8). New measures (6.5 to 6.8). The ratio bands of R5b (7.1). R4 with CEF as the third subject (8.6), R5b (8.7), R6 (8.8), R7 (8.9). Stopping checks (d) and (e) and four identities (9.4 to 9.6). New check rows (10), new output files (11.4, 11.5), unit tests U27 to U43 (12), new statements the report may not make (13).
2. **The 19 open points of version 1.0 are ruled** (plan section 23). Section 15 is now the table "rulings applied". Three rulings change something: **point 5 (c)**: group G07 `creek_rest` is the limbs of the rises with a usable volume and a Difficult Run share below 10%; the limbs of the 8 rises without a usable volume belong to neither side and appear in the row accounting (5.3, 5.4, 5.6, 11.2; the nine `creek_rest` counts of 5.6 changed; `groups.csv`, `cells.csv`, `years.csv` and `paired.csv` keep their shape and row order, only the values of the G07 rows change; `row_accounting.csv` has 9 more rows). **Point 10**: CEF and YE join the numbers that get paired intervals in the sensitivity period (6.7, file `paired_ef.csv`). **Point 13**: the report quotes this study's own counts of old-reading hours (13).
3. **Unchanged from version 1.0:** every id of a check of version 1.0, the files `groups.csv` (135 rows), `cells.csv`, `years.csv`, `paired.csv`, `bands.csv`, `readings.csv` in shape and order, all reading rules R1 to R5, the three stopping checks (a) to (c), the unit tests U01 to U26. All counts of 5.6 and section 7 are unchanged except the nine `creek_rest` numbers. The writer's counting scripts reproduced all other group counts of 5.6 and all accounting steps of version 1.0 exactly before the new counts were made (5.6).
4. **New check ids:** U27 to U43, S13, S14, B06, GE, AC, FB, RH, IC, RB, D, HE, X, M05 to M09, I02 to I05 and I07 (10). `checks.csv` has 554 rows after a complete run (version 1.0: 294).
5. **New section 16** lists the forks the plan and the audit left open and that this file closed provisionally.

## 0. Conduct (rules for the analysts) [source: cb 0, ck 0, adapted]

1. Read only: this file and the input files of section 2.1. Do NOT read `PLAN.md`, `PLAN_v1.md`, `PLAN_v2.md`, `PLAN_v3.md`, `PLAN_AUDIT.md`, `PLAN_AUDIT_v3.md`, `FACTS.md`, `ANALYSIS_SPEC_v1.0.md`, nor any other file in the folder `analysis/lf_rule_study_2026-11-28/` except this file; do not read the earlier studies' specifications, reports, scripts or output tables (the folder `analysis/cap_first_principles_2026-11-28/` and its first look at the Edwards Ferry ratio included) (the targets of the stopping checks are written in section 9 and are the only earlier results you see); do not read any tool or replay program, and nothing in the other analyst's folder (`py/` or `r/`).
2. Write ONLY into your own folder: `analysis/lf_rule_study_2026-11-28/py/` (Python) or `analysis/lf_rule_study_2026-11-28/r/` (R). No network. No installs.
3. If a definition does not compute (a column is missing, a count differs, a rule is silent or contradicts itself, a toy value of section 12 does not come out), STOP and report. Do not improvise. Where this file is silent on a small point, make the most literal and simplest choice and write it in `REPORT.md` under "Judgment calls". A check that fails stops the run (section 10); never work around it, never bend a rule to make a number come out. An analyst whose stopping check fails stops and reports; he does not adjust.
4. You state no opinion on what any number means. Every number is computed mechanically and written to a file. The only labels written anywhere are the ones defined in section 8.
5. Write `REPORT.md` in your folder with the headings `## What was run`, `## Row counts`, `## Judgment calls`, `## Deviations from the specification`, `## Checks`; and a short `README.md`. Do not paste results into the report beyond row counts and the check rows.
6. One command rebuilds all your outputs from the raw files: `python3 -I py/run_all.py` or `Rscript --vanilla r/run_all.R`, run from the folder `analysis/lf_rule_study_2026-11-28/`. One driver script each: `py/run_all.py` (a single file) and `r/run_all.R`. Each driver writes its fifteen files (section 11) into its own folder. Expected run time: the Python driver several minutes to an hour (the bootstrap of 6.4 dominates); do not shorten the draws.
7. If a stopping check fails, only `checks.csv` is written (section 10) and the run exits with a non-zero status.

## 1. Environment [source: cb 1.0, ck 1.0]

- Python 3 (as installed), standard library only (no numpy, no pandas), run as `python3 -I script.py`. Never `sum()`, `math.fsum`, `statistics.*` (see 3.2). `hashlib` and `csv` are allowed.
- R 4.5.2 (`/opt/homebrew/bin/Rscript`), base R only (packages base, stats, utils; the package `tools` only for `tools::sha256sum`). Run as `Rscript --vanilla r/run_all.R`. First line of the script: `Sys.setlocale("LC_COLLATE", "C")`.
- Do not use `round()` in either language anywhere in the rules (R rounds halves to even). The only rounding of a number is `floor(x + 0.5)`; the other rounding is the printing of six decimals by `%.6f` (3.7).
- Python reads CSV with the `csv` module and `newline=''`; strip a trailing `\r` if present (the files use `\n`). R reads each shadow file with `read.csv(header = TRUE, colClasses = <named vector: "character" for the columns of 2.2, "NULL" for all others>, quote = "", comment.char = "", na.strings = character(0), stringsAsFactors = FALSE)`, then converts numbers itself with `as.numeric`. Use vectors, not row loops over a data frame. To count the fields per line use `count.fields(path, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)` (it includes the header line, which is not a data row). Read the other CSV files with `readLines`; split a CSV line with `strsplit(line, ",", fixed = TRUE)` after appending one sentinel character to the line (`strsplit` drops a trailing empty field); a blank field must stay a blank field and the field count must be exact.
- Blank = the empty string = missing. Never turn a blank into 0. Files are unquoted; no field contains a comma.
- **R index trap:** a vector index of 0 or a negative index does not mean "missing" in R. Every look-up of the row `k` hours earlier, of an hourly value, and of a month block goes through ONE function that returns "absent" when the key or index is outside the array.
- **R minimum and maximum (new in 1.2).** On vectors use `pmin` and `pmax` for every `min` and `max` of a rule (`min(u, 1.2 * L)`, `max(1.0, rho)`, `max(P, Y0)`, `max(0.0, ...)`, `min(max(Q, 1400.0), top)`); `min` and `max` only on single numbers.
- In R every hour key, epoch millisecond, `tau`, `lo0`, `xDR` is a double (exact below 2^53); never `as.integer` or the `L` suffix for them. An hourly map is a numeric vector indexed by `epoch_ms / 3600000 - K0h + 1` (with `K0h` the hour key of the first stamp of that file), never a named vector or an environment keyed by `as.character`. The vector holds NA for hours absent from the file and for blank values. Every look-up goes through one function that returns missing for an index below 1, above the length, or NA.
- A time is a double number of epoch milliseconds in every formula. Literals such as `3600000.0` are doubles. Every expression is evaluated in the order and with the parentheses written here ("the product first" means: form the product, then compare).
- Parsing note [source: cb 2.6]. R's `as.numeric` is not correctly rounded for long decimals: `rawUnc` (up to 17 digits) and `corrUsed` (up to 20 digits) can differ by one unit in the last place between Python and R. This study uses them only through `u = rawUnc - corrUsed` and then through `floor(. + 0.5)`, comparisons and the ratio `u / L` (bands). The information rows M01 to M03 (section 10) count the hours where a last-digit difference could change a result; the writer's count is zero for each. `lfCap`, `age_lf_h`, `predictedCFS`, `tempC` and every hourly value (`ef_stage` included) are short decimals and parse identically.
- **Library functions (new in 1.1).** `exp`, `ln` and the power of the new rules are the C library functions: Python `math.exp`, `math.log`, `**` (also with a double exponent); R `exp`, `log`, `^`. Never `expm1`, `log1p`, `log2`, `log10`, `x * x` for a power, or an exponent written as a fraction. Both languages run on the same machine and call the same library, as in the clock of 3.6; where a written value is compared the tolerance of 3.3 allows one unit in 1e-6.

## 2. Inputs

### 2.1 Input files (paths relative to `analysis/lf_rule_study_2026-11-28/`)

SHA-256 and byte size, checked FIRST by both analysts (checks S01 to S08): stop on any difference. Compute with `hashlib.sha256` (Python) and `tools::sha256sum` (R); written as `<sha256>:<bytes>`.

| Id | Role | Path | Bytes | SHA-256 |
|---|---|---|---|---|
| S01 shadow_OLD | replay of today's app | `../onset_correction_2026-11-25/replay_L/shadow_L.csv` | 109952178 | `dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba` |
| S02 shadow_NEW | replay of the app relearned on the measured clock (bracket row P_NEW; hard flags for check (b); `clockQ` for check B04) | `../clock_build_2026-11-27/replay_NEW/shadow_L.csv` | 113025453 | `e0111ffcae8ffe135921fccc5db9a26e5d49e12ef9230f43b23dab489fdb9cc3` |
| S03 hourly | hourly record (Little Falls) | `../rising-limb-travel-backtest/hourly_backtest_data_v39.csv` | 10133893 | `d1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f` |
| S04 drh | Difficult Run hourly | `../clock_study_2026-11-27/data/difficult_run_hourly.csv` | 2879671 | `fc35a7fc5440823b04cfb287e52d212cc48eef6e7b69489ec8901f1cea17f4e0` |
| S05 units | the clock study's rises and windows | `../clock_study_2026-11-27/py/units.csv` | 27619 | `9f912c545d4645b870749a1169dc82a8b08984e412d863a74fd368738040b883` |
| S06 events | the rise list (large rises) | `../rising-limb-travel-backtest/rising_limb_events_python_v39.csv` | 24205 | `978c6c2f98a522ad98ff54cd3f172df534ed2a4c552a29490739ba0f5d7cac44` |
| S07 boot | bootstrap draws | `../onset_correction_2026-11-25/tools/boot_uniforms.csv` | 13000392 | `71d75af9b10c1ba4d3d9492f0e07d17497a35e01d3568d9b3ed8ab8fe528d515` |
| S08 b5 | the creek look's volume table per rise (only to find the creek-heavy rises, 5.3) | `../creek_look_2026-11-27/py/B5_rises.csv` | 67646 | `505159761cafe2dc44f06649f981e2e8235fce50b76d1af566d9c592bffc4002` |

Two earlier output files are NOT read by the analysts; their values for the stopping checks are copied into section 9 by the writer. For the record: `../creek_look_2026-11-27/py/B2_errors.csv` (108346 bytes, `e774f93edc290533d1ee9fbb14e7c8be524b2d074af1597110ffa773ec7139b1`) and `../clock_build_2026-11-27/py/new_cap_yardsticks.csv` (19653 bytes, `a89601fd2d5c6cfdfd60ff1a0fed56b23d2a5919807126dab8e50c85b10b3e04`); the seven per-hour values of check (c) come from `../creek_look_2026-11-27/py/listing_rows.csv` (rows with scenario `floor`).

Facts of the files (checked by S09 to S12):
- `shadow_OLD`: 130,987 data rows, 87 columns, one row per hour from hour key `K0 = 367421` (2011-12-01T05) to `K1 = 498407` (2026-11-09T23), file order, LF line ends. `shadow_NEW`: the same rows, 89 columns (the 87 columns of OLD in the same order, then `clockQ`, `clockHrs`). 129,534 rows of each have an estimate (3.4).
- `hourly`: 130,416 data rows, 12 columns, header `timestamp,por_now,por_lagged,ef_stage,lf_discharge,lf_stage,water_temp_c,monocacy,goose,broad_run,seneca,travel_time_h`; `timestamp` has the form `YYYY-MM-DD HH:MM` (minutes `00`), UTC, start of the hour, strictly increasing; 571 hours of the grid have no row.
- `drh`: header `timestamp,dr_discharge`; 130,987 data rows, one for every hour from 2011-12-01 05:00 to 2026-11-09 23:00; 1,136 blank `dr_discharge`; minimum value 3.0.
- `units`: 225 data rows, header `unit_id,kind,event_id,cluster,onset_key,peak_key,start_key,a,b,n_hours,q,qclass,period,lf_start,lf_peak,share_lower,share_upper,share_whole,dr_fallback`; kinds `event` 53, `small` 33, `bump` 86, `recession` 53.
- `events`: 87 data rows, 47 columns.
- `boot`: 10,000 data rows, columns `u1`..`u100`, every cell a 12-digit zero-padded integer.
- `b5`: 774 data rows, header `unit_id,kind,period,clock,scenario,n_hours,status,v_lf,v_creeks,v_b,b_share,b_ge10,b_ge25,break,rhs_negative`; 86 units times 9 cases (clock central, long, short; scenario floor, central, ceiling).
- `hourly`, column 3 `ef_stage` (new in 1.1): non-blank on 127,773 of the 130,416 rows (2,643 blank); every non-blank value is above 0; 11 values lie below 2.5 and 105 above 20.0 (checks S13 and I02).
- `shadow_OLD`, column `tempC` (new in 1.1): non-blank on 48,288 of the 130,987 rows, every non-blank value a number (check S14); none lies before 2020-01-01, so the cold law of 3.8 can apply only in the later years (information I03); 15,114 of the values are at or below 10.0 and 1,109 are at or below 0.0.

### 2.2 Columns used
- `shadow_OLD` (names exact, case sensitive, each exactly once; all read as text, numbers converted by the analyst): `predTs, predictedCFS, rawUnc, corrUsed, lfCap, age_lf_h, flowState, truthDependentHard, tempC`. Numbers (64-bit floating point; Python `float(s)`, R `as.numeric(s)`): `predictedCFS, rawUnc, corrUsed, lfCap, age_lf_h, tempC` (`tempC` is blank when the replay had no temperature: it is converted only when non-blank). Text: `predTs, flowState, truthDependentHard`.
- `shadow_NEW`: `predTs, predictedCFS, truthDependentHard, clockQ` (names exact, once each; numbers `predictedCFS`, `clockQ`).
- `hourly`: column 0 `timestamp`, column 3 `ef_stage`, column 4 `lf_discharge`. `drh`: column 0 `timestamp`, column 1 `dr_discharge`.
- `units`: `unit_id, kind, period, start_key, peak_key, a, b` (`period` text, `pre2020` or `from2020`; integers except `unit_id`, `kind`; `start_key` blank only for `recession` rows). `events`: `event_t0, event_class, rl_start, rl_end, kept` (read as text). `b5`: `unit_id, clock, scenario, status, b_ge10` (text). `boot`: `u1`..`u85`.

## 3. Basic functions

### 3.1 Time [source: cb 2.1]
All times are UTC. `predTs` has the fixed form `YYYY-MM-DDTHH:00:00.000Z` (24 characters). Period tests use string comparison with the boundary strings of 5.1.
- **Hour key** `K(s) = days_from_civil(Y, M, D) * 24 + HH`, integers, from the characters `Y = s[0:4], M = s[5:7], D = s[8:10], HH = s[11:13]` of either form `YYYY-MM-DDTHH...` or `YYYY-MM-DD HH:MM`: `y = Y - (M <= 2 ? 1 : 0); era = y // 400; yoe = y - era * 400; doy = (153 * (M + (M > 2 ? -3 : 9)) + 2) // 5 + D - 1; doe = yoe * 365 + yoe // 4 - yoe // 100 + doy; days = era * 146097 + doe - 719468` (floor division on integers; Python `//`, R `%/%`). No library time function. Test values: `K(2020-01-01T00) = 438288`, `K(2012-12-01T00) = 376200`, `K(2019-12-31T23) = 438287`, `K(2026-11-09T23) = 498407`, `K(1970-01-01T00) = 0`.
- **Epoch milliseconds** of a time string `YYYY-MM-DDTHH:MM:SS.mmmZ` or `YYYY-MM-DD HH:MM` (then `SS = 0`, `mmm = 0`) = `(days * 86400 + HH * 3600 + MM * 60 + SS) * 1000 + mmm` (integer). Epoch ms of `predTs` = `K * 3600000`; used in formulas as the double `t = float(K * 3600000)`.
- **Rise-list times** have the form `YYYY-MM-DD HH:MM`; convert to the `predTs` form by replacing the space with `T` and appending `:00:00.000Z` after the hour digits: `2015-06-20 12:00` becomes `2015-06-20T12:00:00.000Z`. Hour key = `K` of the converted string.
- **Month index** of an hour: design hours `(Y * 12 + M) - (2012 * 12 + 12)` (0 to 84, `B = 85` blocks); test hours (and `test_cut` hours) `(Y * 12 + M) - (2020 * 12 + 1)` (0 to 82, `B = 83` blocks).

### 3.2 Sums, means, medians, percentiles [source: cb 2.2]
- **Sums:** `s = 0.0`, then `s = s + x` for each term in the stated order (hours in file order unless said otherwise). Python: explicit loop. R: explicit loop, or `sum()` on a plain double vector in that order (never `mean()`, `%*%`, `crossprod`, `colSums`, `rowSums`; this holds on arm64 macOS, where R's `sum()` accumulates in plain doubles; on another machine use the loop). A mean is that sum divided by the count. Counts are exact integers. A measure over an empty set is blank.
- **Median** of `n >= 1` numbers: sort ascending `x[0..n-1]`; odd `n`: `x[(n-1)/2]`; even `n`: `(x[n/2 - 1] + x[n/2]) / 2.0` (the two middle values, added, then divided by `2.0`).
- **Percentile** `p` of `m >= 1` numbers: sort ascending `x[0..m-1]`; `pos = (m - 1) * p` (double), `i = floor(pos)`, `frac = pos - i`, value = `x[i] + frac * (x[i + 1] - x[i])`; if `i + 1 > m - 1` the value is `x[i]`. By hand in both languages (no `quantile`, no `numpy.percentile`). The only percentiles used: `p = 0.025` and `0.975` (the bootstrap). The literals are parsed by the language.

### 3.3 `mic`, the written-decimal comparison [source: cb 8.1, ck 2.2]
`mic(w)`: the written six-decimal string `w` with the decimal point removed, read as an integer in units of 1e-6 (`"0.500000"` gives 500000, `"-0.020000"` gives -20000, `"10.000000"` gives 10000000); a written `-0.000000` is first normalised to `0.000000`. In R read the digit string with `as.numeric`, not `as.integer`. A blank has no `mic`; every rule that compares a blank says what follows. Every comparison of a statistic with a threshold in section 8 is a comparison of `mic` values of WRITTEN strings (so both languages agree). A threshold such as `0.10` is `mic = 100000`, `0.5` is 500000, `0.25` is 250000, `0` is 0.

### 3.4 Hours, rows, the estimate [source: cb 3.1]
Both shadow files have the rows `K0` to `K1` in file order, one per hour (check S12). The row `k` hours earlier, `Row(k)`, is the row of the SAME file whose hour key is `K - k`; found by key, never by position; if no such row exists it is "absent". **Has an estimate** (an "estimate hour"): `predictedCFS`, `rawUnc` and `corrUsed` are all non-blank. The estimate hours of OLD and of NEW must be the same hours (check B02).

### 3.5 An hourly series read at a time [source: cb 2.3, ck 2.3; the replay tool's `interpAt`]
An **hourly map** takes the epoch ms of the start of an hour to a number. Two maps: `LFmap` (from `hourly`, column `lf_discharge`) and `DRmap` (from `drh`, column `dr_discharge`). Parse each file: read the whole file as text, remove leading and trailing whitespace, split on `\n`, first line header, split every line on `,`. For every data line with a non-blank value: `map[epoch ms of timestamp] = float(value)`. Blank values are not in the map (no gap is filled). For a time `tau` (epoch ms, any double):
```
lo0 = floor((tau - CENTER) / HOUR) * HOUR      (HOUR = 3600000.0 ; CENTER = 1350000.0 ; the double floor of the double quotient)
cLo = lo0 + CENTER ; cHi = lo0 + HOUR + CENTER
lo = map[lo0] (or missing) ; hi = map[lo0 + HOUR] (or missing)
if lo and hi present:                         v = lo + (hi - lo) * ((tau - cLo) / HOUR)
else if lo present and (tau - cLo) <= HOUR:   v = lo
else if hi present and (cHi - tau) <= HOUR:   v = hi
else:                                         missing
```
Hourly values are placed at the start of the hour plus 22.5 minutes; between two present neighbours the value is linear; with one neighbour missing the other is used if it lies within one hour of `tau`; with none the value is missing. This function is written `H(map, tau)`. `LF(tau) = H(LFmap, tau)`; `DR(tau) = H(DRmap, tau)`. A Little Falls value is **in range** when `v >= 500.0` and `v <= 500000.0`. (This is the reading rule of the clock build for yardstick 1 and of the creek look for the Difficult Run flow.)

### 3.6 The clock [source: cb 4, ck 2.5]
For the Little Falls flow `Q = lfCap` of the OLD row of the estimate hour:
```
Qc     = min(max(Q, 1400.0), 20000.0)
clock0 = 98.2 * pow(Qc, -0.3935)            hours   (Python: 98.2 * (Qc ** -0.3935); R: 98.2 * Qc^-0.3935)
central: c = clock0 ;  long: c = 1.23 * clock0 ;  short: c = 0.30 * clock0
```
Ids: `central`, `long`, `short`, in that order. The clock is computed by the analyst from `lfCap` of the OLD row. The plan fixes the source as `lfCap` of the OLD file (the clock build took `clockQ` of the NEW file, the creek look `lfCap` of the OLD row; check B04 requires the two to be equal on every estimate hour). `clock0` (the central clock) is also the clock inside Y1 on all three clocks (4.4).

### 3.7 Shown value, error, classes, number format [source: cb 2.5]
- `u = rawUnc - corrUsed` (the estimate before the cap, one subtraction); `L = lfCap`.
- `rnd(v) = floor(v + 0.5)` (halves go up, negative halves too: `-0.5` gives `0`). It is the only rounding.
- `error(x, T) = ((x - T) / T) * 100.0` (percent; "points" are percentage points; `x` the number, `T` the yardstick). **Badly off** at line `q`: `abs(error) >= q`. **Badly low**: `error <= -q`. **Badly high**: `error >= q`. The line `q` is the literal `15.0` (main), `10.0` or `25.0` (sensitivity). "Within" is neither.
- The hour is **capped** when `u > 1.2 * L` (strict; `1.2 * L` one multiplication of the literal by `L`).
- **Number format.** UTF-8 without BOM, `\n` line ends, a final newline, comma separated, no quotes, header first. Decimals `%.6f` (Python `"%.6f" % x`; R `sprintf("%.6f", x)`); if the result is `-0.000000` write `0.000000`. Never `NA`, `NaN`, `Inf`, exponent notation. Counts, years and 0/1 flags: plain integers (R: `sprintf("%d", x)` for whole numbers, after converting a double that holds a whole number; never `paste`, `as.character`, `format`, `write.csv`, `cat` of a number). Missing: the empty field. Text exactly as spelled here. Rows are written in the stated order (all orders are fixed lists, never a sort), also when a set is empty (counts 0, other values blank). No timestamp, path or machine name inside any file.

### 3.8 The Edwards Ferry stage, the law's exponent and the early lag (new in 1.1) [PLAN 2, 3; sections 21 and 23]
- **`EFmap`** is built from column `ef_stage` of `hourly` exactly as `LFmap` (3.5): the same parse, blank values absent, no gap filled, the same epoch ms keys. In R it is a numeric vector indexed like the others (section 1). `EF(tau) = H(EFmap, tau)`: the same function `H` with the same placement of the hourly values (start of the hour plus 22.5 minutes), the same linear step between two present neighbours, the same use of one neighbour within one hour, the same "missing". The value read is a stage in feet.
- **Usable stage.** A stage `S` read by `EF` is **usable** when it is present and `S >= 2.5` and `S <= 20.0` (both ends included, as the app tests `efStage >= minStage && efStage <= maxStage`; `EF_MODEL.minStage` 2.5 and `maxStage` 20.0). The test is made on the value `EF` returns (the interpolated value), not on the two hourly values around it. The app's further limit on the flow (500 to 500,000 cfs) cannot bind inside this stage range and is not applied.
- **The lag of the early years.** For a Little Falls flow `Q` and an upper limit `top`:
```
Qc   = min(max(Q, 1400.0), top)
lagE = exp(5.268869 + (-0.352907) * ln(Qc))        hours
```
  `ln(Qc)` first, then the product with the literal `-0.352907`, then the sum with `5.268869`, then `exp`. The **main** lag has `top = 12050.0` (written `lagE(Q)`); the **run** lag has `top = 20000.0` (written `lagE_run(Q)`) and is used only for `YE_run` and `CEF_run`. The coefficients are those of the clock study's fit `LOW_P, pre2020` (13 rises before 2020, 1,400 to 12,050 cfs). No fit is made in this study.
- **The exponent of the law.** `k = 2.36` when `temp` is present and `temp <= 10.0`, else `k = 2.46`. `temp` is `tempC` of the OLD row of the hour (the water temperature the app had; read as a number; blank is absent; a value of 0.0 or below is present and is at or below 10.0). The age of the temperature reading is not looked at. (The app's rule: the cold law `160 * stage^2.36` when the temperature is known and at or below 10 degrees C, else `126 * stage^2.46`; the constants cancel in a ratio, the exponent does not.)
- **Ice plausible.** `ice(hour)` is true when `temp` is present and `temp <= 5.0`; when `temp` is blank it is true if the month of `predTs` (characters 5 and 6 as an integer) is 11, 12, 1, 2 or 3, else false. This is the app's `ICE_CHECK` (water at or below 5 degrees C, or November to March when the temperature is unknown). It is used for one description count (5.7) and removes no hour.

### 3.9 The ratio rho (new in 1.1) [PLAN 3]
For an estimate hour with `L = lfCap`, `a = age_lf_h`, `t = float(K * 3600000)` (the start of the hour of the estimate, the same `t` as the yardstick times of 4.2; the Edwards Ferry stage is therefore read with the same placement convention as Little Falls, 3.5), `temp = tempC` of the OLD row, and an upper limit `top` for the lag:
```
lag   = lagE(L)                      (top = 12050.0; for the run variant lagE_run(L), top = 20000.0)
tauS1 = t - (0.64 * lag) * 3600000.0       the water that is at Great Falls now passed Edwards Ferry 0.64 of the lag ago
tauS2 = (t - a * 3600000.0) - lag * 3600000.0   the water of the Little Falls reading the run holds (read at t - a)
S1    = EF(tauS1) ;  S2 = EF(tauS2)
k     = the exponent of 3.8
rho   = (S1 / S2) ** k               (Python `**`, R `^`; one division, then the power)
```
- **Convention (named, not a fork of the plan; confirmed by the orchestrator, section 16 point 14).** `L` is the hourly value stamped `t - a`. `S2` is read at `t - a - lag`, taking the stamp as the time of `L`'s water, not the placed time `t - a + 0.375` h. This is the convention of `Y1` (its horizon `clock0 + a` also runs from the stamp), so `YE` and `Y1` aim at the same moment. Read at the placed time, G16 would hold about 13% fewer base rows.
- **Valid** (the hour has a usable ratio) when `a` is present, `S1` and `S2` are both present and both usable (3.8). Otherwise the hour is a **fallback hour** and `rho = 1.0` exactly. An hour whose reading has no age (`age_lf_h` blank) is a fallback hour (the treatment version 1.0 gives it for `Y1`: no information, so the number is the plain reading); none occurs in the base rows (count 0, section 5.6).
- Where `S1` is present and usable and `S2` is also, `rho` is computed whatever its size. **There is no upper bound and no lower bound on `rho`** (plan section 21, finding 17). `rho` exactly 1.0 on a valid hour (equal stages) is a valid ratio, not a fallback.
- `rho` is computed once per estimate hour (it does not depend on the clock `kappa`), for every base row (4.1), also for the hours that later steps of 5.2 drop. `rho_run` is the same with `lagE_run`; it has its own validity and its own fallback. Below 12050.0 `lagE_run` and `lagE` are the same function, so `rho_run = rho` wherever `L <= 12050.0`.
- Both stages are read at least 4.5 hours before `t` with the main lag (the lag is at least 7.0474 hours, `0.64 * 7.0474 = 4.51`); no reading after the hour of the estimate is used.

## 4. Per-hour quantities

### 4.1 The base rows
The **base rows** are the estimate hours of OLD (3.4) whose `predTs` lies in the periods design or test (5.1), in file order. Burn-in hours (`predTs < "2012-12-01T00:00:00.000Z"`) are dropped everywhere; they are read only as `Row(3)` and `Row(6)` of later hours. Every quantity of this section is computed for a base row, for each clock `kappa` in `central, long, short` (3.6), from the OLD row unless said otherwise.

### 4.2 Time of the yardsticks and the creek water [source: cb 4, ck 2.5, 2.6]
```
L = lfCap ; a = age_lf_h ; u = rawUnc - corrUsed ; t = float(K * 3600000)
c      = the clock of kappa (3.6)
tau    = t + c * 3600000.0                      (no rounding, no staircase, no 11 minutes)
fDR    = 7.3 / 9.1                              (one double quotient)
lagDR  = (fDR * c) * 3600000.0
xDR    = tau - lagDR
T1     = LF(tau)                                 yardstick 1, "Little Falls later": present and in range (3.5)
D      = DR(xDR)                                 the measured creek, read earlier by its share of the clock
T2     = T1 - D                                  yardstick 2, "Little Falls later minus the measured creek": present when T1 and D are present; used only when T2 > 0.0
```
Yardstick 1 is `cb`'s common truth at the exact time `t + c`. Yardstick 2 is `ck`'s "floor" case (`T_falls = T_LF - B`, `B = F(xDR)`, `F = DR`: Difficult Run's own flow, the N part not evaluated). Only the measured creek is taken off. Nothing else of the creek look is used (no scaled-up scenario, no event, no per-row floor).

**The placebo yardstick 2 (for R3 only)** [source: ck 4.4, P2]: `Dp = DR(xDR - 336.0 * 3600000.0)` (Difficult Run 336 hours before the time at which the creek is read; present or missing by 3.5) and `T2p = T1 - Dp`, used only when `T2p > 0.0`. `T1`, the clock, `xDR` and every group membership are those of the real data; only `D` is replaced by `Dp`.

### 4.3 The eleven numbers, per hour [source: cb 2.5, 8; ck 2.6; plan 3]
All are whole numbers held as doubles. In this order (the order of every table):

| # | Name | Formula |
|---|---|---|
| 1 | `P` | `predictedCFS` of the OLD row (today's app as shown, with the 120% cap). It must equal `rnd(min(u, 1.2 * L))` (check B03) |
| 2 | `N` | `rnd(u)` (today's app before the cap) |
| 3 | `Y0` | `rnd(L)` (Little Falls now) |
| 4 | `Y1` | with `L3` = `lfCap` of `Row(3)` of OLD and `a = age_lf_h`: if `Row(3)` is absent, or `L3` or `a` is blank, `Y1 = Y0`. Else `Y1 = rnd(L + max(0.0, ((L - L3) / 3.0) * (clock0 + a)))`, with `clock0` of 3.6 (the central clock of THIS hour, the same on all three clocks, so that `Y1` is one fixed estimator judged on three yardsticks). Never below `Y0`. No cap. The 3 hours are fixed at `3.0`, not the elapsed time of the readings. After a gap the held reading can be up to 48 hours old and `Row(3)` can hold the same stale reading; the rule is applied as written. [source: cb 8, word for word] |
| 5 | `P_NEW` | `predictedCFS` of the NEW row of the same hour (the app relearned on the measured clock; a bracket row, no reading) |
| 6 | `C125` | `rnd(min(u, 1.25 * L))` |
| 7 | `F0` | `max(P, Y0)` (today's app, never below Little Falls now) |
| 8 | `C110` | `rnd(min(u, 1.10 * L))` |
| 9 | `C130` | `rnd(min(u, 1.3 * L))` |
| 10 | `C140` | `rnd(min(u, 1.4 * L))` |
| 11 | `F1` | `max(P, Y1)` |

Each `1.xx * L` is one multiplication of the literal by `L` in doubles, before `min`; `1.10 * 100.0` is `110.00000000000001` in both languages, and the rule stands as the arithmetic gives it. The table is the plan's section 3 (C125 is the setting the owner confirmed; no other variant, no constant is tuned).

**Missing inputs.** `P`, `N` and every `C` number need `predictedCFS`, `rawUnc`, `corrUsed`, `lfCap` non-blank (all hold on every estimate hour; `lfCap > 0` is checked by B01). `Y0` needs `lfCap`. `Y1` needs `Row(3)`, its `lfCap` and `age_lf_h`; when one is missing `Y1 = Y0` (it is never missing and never a drop). `F0` and `F1` follow from their parts. `P_NEW` needs the NEW row to have an estimate (check B02 requires it on every base row; if it fails the run stops). A yardstick that is missing or out of range drops the HOUR from the set (5.2), for every number at once; a number is never dropped alone and no value is ever filled or treated as 0.

### 4.4 Error of a number against a yardstick
`e(X, 1) = error(X, T1)` and `e(X, 2) = error(X, T2)` (3.7), for the number `X` of 4.3 on the same hour; the yardstick of the row is `y1` or `y2`. For R3 only, `e(X, p) = error(X, T2p)`.

### 4.5 The four Edwards Ferry numbers, per hour (new in 1.1) [PLAN 3]
The numbers 12 to 15, after the eleven of 4.3, for the same base rows, with `L`, `u` and `rho` (3.9) of the hour. All are whole numbers held as doubles. In this order (the order wherever these numbers are listed):

| # | Name | Formula |
|---|---|---|
| 12 | `YE` | `rnd(L * rho)`: the Edwards Ferry estimate; one multiplication, then `rnd`. No cap, no lower limit. On a fallback hour `L * 1.0 = L`, so `YE = Y0` exactly |
| 13 | `CEF` | `rnd(min(u, (1.2 * L) * max(1.0, rho)))`: the cap that reads Edwards Ferry. `1.2 * L` first, then the product with `max(1.0, rho)`, then `min` with `u`, then `rnd`. When `rho <= 1.0` the factor is `1.0`, `(1.2 * L) * 1.0 = 1.2 * L` and `CEF = rnd(min(u, 1.2 * L)) = P` (check B03); so `CEF` is never below `P`, and equals `P` on every fallback hour |
| 14 | `YE_run` | as `YE` with `rho_run` (the run lag, 3.8) |
| 15 | `CEF_run` | as `CEF` with `rho_run` |

- The numbers `YE` and `CEF` do **not** move with the clock of the yardstick: `rho` is computed once per hour with `lagE` (3.9) and the same `YE` and `CEF` are scored at all three clocks.
- `YE_run` and `CEF_run` are description only: they appear on the two high-flow groups (G09 and G10) in `cells_ef.csv` and nowhere else; no paired interval, no reading, no per-year row.
- **Missing inputs.** `YE` and `CEF` need `L`, `u` and `rho`; `rho` always exists (3.9). A number of this section is never missing and never drops an hour. The new numbers are scored on the hours of the sets of section 5 and nothing else is dropped for them: a missing Edwards Ferry reading does not take an hour out of the set (the number falls back, 3.9); those hours are counted (5.7, 5.8).
- **Errors** are as 4.4: `e(X, 1) = error(X, T1)` and `e(X, 2) = error(X, T2)` for `X` in `YE, CEF, YE_run, CEF_run`.

## 5. Periods, the one set of hours, the groups

### 5.1 Periods
By `predTs` of the hour of the estimate (string comparison):

| Name | Condition |
|---|---|
| burnin | `predTs < "2012-12-01T00:00:00.000Z"` (not used in any table) |
| design | `"2012-12-01T00:00:00.000Z" <= predTs < "2020-01-01T00:00:00.000Z"` (the earlier years, 2012-12 to 2019) |
| test | `predTs >= "2020-01-01T00:00:00.000Z"` (the later years; the file ends 2026-11-09T23) |
| test_cut | `"2020-01-01T00:00:00.000Z" <= predTs < "2026-06-14T00:00:00.000Z"` (the sensitivity cut: the later years without the readings after 2026-06-14, which are provisional) |

The tables say `design`, `test`; `test_cut` is the sensitivity row (description only). Both periods are read by the same rules; a reading holds only if it holds in both (section 8). The per-year table uses the calendar year of `predTs` (`predTs[0:4]`), years 2012 to 2026.

### 5.2 The one set of hours [PLAN 2, finding 1; note 1 of section 16]
For a clock `kappa` the hours go through these steps, in this order; each hour meeting a condition is dropped, later conditions see only the hours left. They are the rows of `row_accounting.csv` (11.2):

| Step | Condition name | Dropped when |
|---|---|---|
| 0 | `read` | (all 130,987 rows of OLD) |
| 1 | `no_estimate` | the row has no estimate (3.4) |
| 2 | `burn_in` | the period is burn-in |
| 3 | `y1_missing` | `T1` missing |
| 4 | `y1_out_of_range` | `T1` present and outside 500.0 to 500000.0 |
| 5 | `creek_missing` | `D` missing |
| 6 | `y2_not_positive` | `T2 <= 0.0` |
| 7 | `hard_flag_old` | `truthDependentHard == "1"` in the OLD row |
| 8 | `age_blank` | `age_lf_h` blank |
| 9 | `old_reading` | `age_lf_h > 2.0` (the Little Falls reading is more than 2 hours old; strict, so an age of exactly 2.0 stays) |

The hours left after step 8 are the **set** of the clock; the hours of step 9 are the group `old_readings` (G14), and the hours left after step 9 are the **reading set** (group `all`, G01). Every table of groups G01 to G13 is on the reading set (note 1 of section 16), so "the same hours" holds for both yardsticks, for all eleven numbers, and for the readings of section 8. Group G14 is the set's old-reading hours alone: reported, never used by a reading. The placebo set (4.2, R3 only) is built by the same steps with step 5 `creek_placebo_missing` (`Dp` missing) and step 6 `y2_placebo_not_positive` (`T2p <= 0.0`); it is the reading set of the placebo, and its group `lf_rising_placebo` is the hours of G02 in it.

The set is NOT the clock build's set (that one also drops hours hard-flagged in the NEW file, and keeps old readings) and NOT the creek look's set (that one keeps hard-flagged hours and old readings); checks (a) and (b) of section 9 therefore build those two sets, each for its own check only.

### 5.3 The creek-heavy rises
Read `b5`. A unit is **creek-heavy** when its row with `clock == "central"` and `scenario == "floor"` has `status == "ok"` and `b_ge10 == "1"` (Difficult Run alone, read at its timing, made up at least 10% of the volume of the rise). Expected: 17 units, all of kind `event` or `small`: `E2, E7, E8` (period `pre2020`) and `E27, E31, E39, S40, S45, S53, S54, S58, S63, S64, S73, S74, S76, S79` (period `from2020`) (check B05).

A unit is **creek-light** when the same row (`clock == "central"`, `scenario == "floor"`) has `status == "ok"` and `b_ge10 == "0"` (a usable volume, and Difficult Run alone made up less than 10% of it). Expected: 61 units, all of kind `event` or `small` (42 and 19), 27 in the period `pre2020` and 34 in `from2020`. A unit whose row has `status == "short_data"` has no usable volume; it is **neither creek-heavy nor creek-light**. Expected: 8 units, `E6, E11, E13, E14, E50, S15, S27, S82` (6 in `pre2020`, 2 in `from2020`). The three classes together are the 86 units of kind `event` or `small` (17 + 61 + 8). The limbs of the 8 units of the third class belong to neither side of the split G06 and G07 and are counted in the row accounting (11.2). Plan section 23, point 5 (c). Check B06. The period of a unit is `period` of its row in `units` (`pre2020` or `from2020`).

### 5.4 The groups
Membership is decided on the OLD row of the hour (`L = lfCap`), on the hours of the reading set (G14: on the old-reading hours of the set). Fourteen groups, in this order (the groups G15 to G22 are new in 1.1 and are in 5.7). The ids are the labels written to the files. "Plan" is the number of the group in the plan's section 5.

| # | Id | Plan | Rule |
|---|---|---|---|
| G01 | `all` | 1 | every hour of the reading set |
| G02 | `lf_rising` | 2 | Little Falls rising: `Row(6)` exists, its `lfCap` is non-blank, and `L >= 1.10 * lfCap(Row(6))` (the product first, then the comparison) [source: cb 3.2] |
| G03 | `lf_not_rising` | 3 | every hour of the reading set that is not G02 (it includes hours whose `Row(6)` is absent or blank) |
| G04 | `rl_rises` | 4 | the hour key lies in `[start_key, peak_key]` (both ends included) of at least one row of `units` with `kind` equal to `event` or `small` [source: cb 3.2, group `rl_rises`] |
| G05 | `rl_large` | 5 | the hour lies in the rising limb of a selected large rise (5.5) |
| G06 | `creek_heavy` | 6 | the hour key lies in `[start_key, peak_key]` of at least one creek-heavy unit (5.3) |
| G07 | `creek_rest` | 6 | the hour key lies in `[start_key, peak_key]` of at least one creek-light unit (5.3) and in no creek-heavy unit (changed in 1.1, ruling 5 (c): the rises with a usable volume and a Difficult Run share below 10%; the limbs of the rises without a usable volume are in neither G06 nor G07) |
| G08 | `low_water` | 7 | `L < 3000.0` and the hour key lies in NO window `[a, b]` (both ends included) of any of the 225 rows of `units` (all four kinds). Hours that are Little Falls rising are NOT excluded [source: cb 3.2, group `low_water`] |
| G09 | `high_12_20` | 7 | `L >= 12000.0` and `L < 20000.0` |
| G10 | `high_20plus` | 7 | `L >= 20000.0` |
| G11 | `upstream_rising` | 8 | `flowState == "rising"` (the model's own state, from Point of Rocks) and the hour is not G02 |
| G12 | `app_ahead` | 9 | `u >= 1.10 * L` (the product first) and the hour is not G02 |
| G13 | `creek_hours` | 10 | `D >= 0.05 * T1` (the product first) at THIS clock (picked on the outcome side; every table on it says "the change on these hours is large by construction"; `D` is present on every hour of the set) [source: ck 3.2, group `creek_hours`, but evaluated at each clock, see plan section 23, point 4] |
| G14 | `old_readings` | 11 | the old-reading hours of the set (step 9 of 5.2); reported alone and left out of every reading rule |

Groups overlap; an hour can be in several. The group G03 is the plan's "not Little Falls rising"; G02 and G03 together are G01. G06 and G07 are the plan's "creek-heavy rises, and the rest, side by side". The hours of G04 that are in neither G06 nor G07 (limbs of the 8 rises without a usable volume, where no heavy or light limb covers the hour) are counted in the row accounting (11.2); an hour in a heavy and a light limb is in G06, an hour in a light and a no-volume limb is in G07. In the files the groups appear in the order G01 to G14; the extra row group `lf_rising_placebo` appears only in `groups.csv` (11.3).

### 5.5 Selected large rises [source: cb 3.2.1]
The rows of `events` with `event_class == "GATE"` and `kept == "1"` (exact strings). 21 rows are expected; 8 belong to the design period (`event_t0 < "2020-01-01 00:00"`, string comparison) and 13 to the test period (check B05). An hour is in the rising limb of a rise when `rl_start <= predTs <= rl_end` after converting `rl_start` and `rl_end` to the `predTs` form (3.1); both ends included. The period of the hour is its own, not the rise's. No hour may lie in two limbs (check B05).

### 5.6 Expected counts of hours (the writer's counts; a different count STOPS the run, checks G001 to G135)
How they were obtained: the writer ran counting scripts in his scratch area (not in the repository) that apply the rules of sections 3 to 5 to the input files (hour sets, groups, periods, accounting steps; no error, share, mean or comparison of any number was computed). The scripts were validated against two earlier studies' sets by comparing hour counts only: the set of check (a) (no hard-flag and no age step) gives exactly the `n` of all 36 target rows of section 9.1 (18 distinct values, for example 4,464 for `lf_rising`, test, central), and the set of check (b) gives exactly the `n` of all 36 target rows of 9.2 (18 distinct values).

**Version 1.1.** The writer's scripts were rebuilt for version 1.1 and first run on the rules of version 1.0. They reproduced every accounting step of the six scopes of the table below, the 9 placebo counts and 126 of the 135 group counts of version 1.0 exactly; the nine that differ are the `creek_rest` counts, which changed on purpose (ruling 5 (c) of plan section 23; 5.3 and 5.4) and are given below as the new numbers. The new counts of 5.8 and 7.1 rest on a new part of the program (3.8 and 3.9). That part was built a second time, independently, in a different program in base R: the two agree on the number of fallback hours, of G15 hours, of hours with `rho` at or above 1.10, above 1.5 and above 2.0, per period over all base rows, on the sum of `rho` over all 120,783 base rows to six decimals, and on the eleven hours of 9.5.

Accounting steps (`row_accounting.csv`; the hours dropped at each step, `rows_left` after step 8 and after step 9):

| Scope | 1 no_estimate | 2 burn_in | 3 | 4 | 5 | 6 | 7 hard_flag_old | 8 age_blank | 9 old_reading | left after 8 (set) | left after 9 (reading set) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `central` | 1,453 | 8,751 | 909 | 41 | 509 | 0 | 314 | 0 | 273 | 119,010 | 118,737 |
| `long` | 1,453 | 8,751 | 913 | 41 | 508 | 0 | 298 | 0 | 140 | 119,023 | 118,883 |
| `short` | 1,453 | 8,751 | 888 | 41 | 510 | 0 | 312 | 0 | 210 | 119,032 | 118,822 |
| `placebo_central` | 1,453 | 8,751 | 909 | 41 | 778 | 19 | 332 | 0 | 273 | 118,704 | 118,431 |
| `placebo_long` | 1,453 | 8,751 | 913 | 41 | 778 | 21 | 316 | 0 | 140 | 118,714 | 118,574 |
| `placebo_short` | 1,453 | 8,751 | 888 | 41 | 779 | 22 | 331 | 0 | 210 | 118,722 | 118,512 |

(Steps 3 and 4 and 5 and 6 are the counts of hours dropped at `y1_missing`, `y1_out_of_range`, `creek_missing` (`creek_placebo_missing` in the placebo scopes), `y2_not_positive` (`y2_placebo_not_positive`). The `old_reading` count is smaller than the 871 hours older than 2 hours among all estimate hours of both periods, because most of those hours are already dropped by steps 3 to 7. The columns "left after 8" are `rows_left` of step 8 and equal group `all` plus `old_readings` in both periods.)

Hours per group (design, test, test_cut), per clock. The `test_cut` count is the part of `test` with `predTs < "2026-06-14T00:00:00.000Z"`.

**central**

| Id | design | test | test_cut |
|---|---|---|---|
| `all` | 59,487 | 59,250 | 55,712 |
| `lf_rising` | 4,344 | 4,398 | 4,126 |
| `lf_not_rising` | 55,143 | 54,852 | 51,586 |
| `rl_rises` | 2,116 | 2,936 | 2,805 |
| `rl_large` | 270 | 452 | 415 |
| `creek_heavy` | 63 | 382 | 382 |
| `creek_rest` | 1,664 | 2,426 | 2,295 |
| `low_water` | 10,103 | 15,450 | 13,491 |
| `high_12_20` | 10,641 | 7,271 | 7,228 |
| `high_20plus` | 11,621 | 4,480 | 4,459 |
| `upstream_rising` | 6,801 | 7,030 | 6,497 |
| `app_ahead` | 3,434 | 4,365 | 3,943 |
| `creek_hours` | 962 | 1,403 | 1,252 |
| `old_readings` | 48 | 225 | 215 |
| `lf_rising_placebo` | 4,290 | 4,398 | 4,126 |

**long**

| Id | design | test | test_cut |
|---|---|---|---|
| `all` | 59,480 | 59,403 | 55,868 |
| `lf_rising` | 4,343 | 4,421 | 4,149 |
| `lf_not_rising` | 55,137 | 54,982 | 51,719 |
| `rl_rises` | 2,116 | 2,931 | 2,800 |
| `rl_large` | 270 | 452 | 415 |
| `creek_heavy` | 63 | 382 | 382 |
| `creek_rest` | 1,664 | 2,426 | 2,295 |
| `low_water` | 10,100 | 15,611 | 13,653 |
| `high_12_20` | 10,642 | 7,271 | 7,228 |
| `high_20plus` | 11,621 | 4,480 | 4,459 |
| `upstream_rising` | 6,800 | 7,031 | 6,498 |
| `app_ahead` | 3,434 | 4,388 | 3,967 |
| `creek_hours` | 955 | 1,400 | 1,251 |
| `old_readings` | 52 | 88 | 76 |
| `lf_rising_placebo` | 4,290 | 4,421 | 4,149 |

**short**

| Id | design | test | test_cut |
|---|---|---|---|
| `all` | 59,521 | 59,301 | 55,754 |
| `lf_rising` | 4,343 | 4,410 | 4,138 |
| `lf_not_rising` | 55,178 | 54,891 | 51,616 |
| `rl_rises` | 2,115 | 2,919 | 2,788 |
| `rl_large` | 269 | 452 | 415 |
| `creek_heavy` | 63 | 382 | 382 |
| `creek_rest` | 1,664 | 2,426 | 2,295 |
| `low_water` | 10,115 | 15,512 | 13,549 |
| `high_12_20` | 10,642 | 7,271 | 7,228 |
| `high_20plus` | 11,623 | 4,480 | 4,459 |
| `upstream_rising` | 6,803 | 7,020 | 6,487 |
| `app_ahead` | 3,432 | 4,363 | 3,939 |
| `creek_hours` | 1,009 | 1,428 | 1,274 |
| `old_readings` | 31 | 179 | 175 |
| `lf_rising_placebo` | 4,292 | 4,410 | 4,138 |

Other counts (checks B05, I01): selected large rises design 8, test 13 (`got` `8:13`); creek-heavy units 17, of them design 3 and test 14 (`got` `17:3:14`); creek-light units 61, of them design 27 and test 34, and units without a usable volume 8 (check B06, `got` `61:27:34:8`); estimate hours with `age_lf_h > 2.0` in the base rows (before any other step) 871 and with `age_lf_h` exactly `2` 713 (information row I01); estimate hours with `age_lf_h` blank 0.

### 5.7 The new groups G15 to G22 (new in 1.1) [PLAN 5, groups 12 to 14; plan section 21, findings 8 and 10]
Membership is decided like that of 5.4: on the hours of the reading set (the hours left after step 9 of 5.2, so after the old-reading hours are taken out, plan section 5), on the OLD row (`L = lfCap`, `u`) and with `rho` of 3.9. The ids are the labels written to the files. "Plan" is the number of the group in the plan's section 5 (the plan's groups 12 to 14 are numbered G15 to G17 here because G12 to G14 of this file are the plan's groups 9 to 11).

| # | Id | Plan | Rule |
|---|---|---|---|
| G15 | `caps_differ` | 12 | the hour is capped (`u > 1.2 * L`, product first, strict, 3.7) and `rho > 1.0` (strict). On every other hour `CEF` equals `P` |
| G16 | `ef_front` | 13 | `rho >= 1.10` (the literal `1.10`, compared with `rho` itself; a fallback hour has `rho = 1.0` and is not in it) |
| G17 | `cap_failed` | 14 | picked on the outcome side: the yardstick is above `1.2 * L`: `T1 > 1.2 * L` for yardstick `y1` and `T2 > 1.2 * L` for yardstick `y2` (product first, strict). **It is a different set of hours for each yardstick and each clock.** Description only: any looser cap looks better on these hours by construction. It has no cells, no paired rows and no reading; only the counts of 6.8 |
| G18 | `caps_differ_rising` | 12, split | G15 and G02 (description) |
| G19 | `caps_differ_not_rising` | 12, split | G15 and G03 (description) |
| G20 | `all_valid_rho` | R7 | the hour is **valid** (3.9: not a fallback hour) |
| G21 | `lf_rising_valid_rho` | R7 | G20 and G02 |
| G22 | `all_rho_le_1_5` | 3, 17 | `rho <= 1.5` (fallback hours included, `rho = 1.0`): the group without the hours with `rho` above 1.5 (the one description row of YE of plan section 3; no reading uses it) |

Groups overlap; an hour can be in several. The group list of every new file is in the order G01 to G16, then G17 where it appears (`groups_ef.csv`, `cap_failed.csv`), then G18 to G22. The groups G18 to G22 are the plan's "group 12 also split into Little Falls rising and not", the hours with a valid `rho` that R7 reads, and the description row.

**Counts that go with the groups (description; `groups_ef.csv`, 11.4).** For each group and period and clock: `n` (hours); `n_fallback` (hours of the group that are fallback hours); `n_rho15` (hours with `rho > 1.5`, strict) and `n_rho2` (hours with `rho > 2.0`); and, for G15 and G16 only, `n_ice` (hours on which `ice(hour)` is true, 3.8). These are counts of hours; no hour is removed for ice or for a large `rho`.

### 5.8 Expected counts of hours of the new groups (the writer's counts; a different count STOPS the run, checks GE, FB, RH, IC, AC)

How they were obtained: as 5.6 (counts only, rules of 3.8, 3.9 and 5.7 applied to the input files; no error, share, mean or comparison of any number with a yardstick was computed; the counts of G17 compare a yardstick with `1.2 * L`, which is a property of the group and not of a number of this study). The counts of `n_fallback`, `n_rho15`, `n_rho2` and `n_ice` need `rho` and `tempC` only. The counts that rest on `rho` over the base rows were built twice, in two different programs and two languages (5.6).

**GE: hours of the new groups** (`groups_ef.csv`, column `n`; checks `GE001` to `GE081` in the row order of that file, 11.4; `test_cut` is the part of `test` before 2026-06-14). The group G15 holds at least 100 hours in both periods at the central clock, so the gate of R6 (8.8) is met on the counts.

**central**

| Id | design | test | test_cut |
|---|---|---|---|
| `caps_differ` | 1,841 | 1,993 | 1,833 |
| `ef_front` | 2,360 | 2,021 | 1,927 |
| `cap_failed`, `y1` | 776 | 1,129 | 1,025 |
| `cap_failed`, `y2` | 622 | 923 | 835 |
| `caps_differ_rising` | 813 | 735 | 674 |
| `caps_differ_not_rising` | 1,028 | 1,258 | 1,159 |
| `all_valid_rho` | 58,905 | 57,284 | 53,767 |
| `lf_rising_valid_rho` | 4,282 | 4,248 | 3,976 |
| `all_rho_le_1_5` | 59,391 | 59,167 | 55,629 |

**long**

| Id | design | test | test_cut |
|---|---|---|---|
| `caps_differ` | 1,842 | 1,996 | 1,836 |
| `ef_front` | 2,361 | 2,020 | 1,926 |
| `cap_failed`, `y1` | 1,035 | 1,450 | 1,324 |
| `cap_failed`, `y2` | 842 | 1,207 | 1,100 |
| `caps_differ_rising` | 813 | 735 | 674 |
| `caps_differ_not_rising` | 1,029 | 1,261 | 1,162 |
| `all_valid_rho` | 58,898 | 57,359 | 53,845 |
| `lf_rising_valid_rho` | 4,281 | 4,257 | 3,985 |
| `all_rho_le_1_5` | 59,384 | 59,320 | 55,785 |

**short**

| Id | design | test | test_cut |
|---|---|---|---|
| `caps_differ` | 1,839 | 1,990 | 1,830 |
| `ef_front` | 2,358 | 2,011 | 1,917 |
| `cap_failed`, `y1` | 164 | 279 | 243 |
| `cap_failed`, `y2` | 115 | 210 | 184 |
| `caps_differ_rising` | 811 | 735 | 674 |
| `caps_differ_not_rising` | 1,028 | 1,255 | 1,156 |
| `all_valid_rho` | 58,939 | 57,301 | 53,775 |
| `lf_rising_valid_rho` | 4,281 | 4,253 | 3,981 |
| `all_rho_le_1_5` | 59,425 | 59,218 | 55,671 |

**FB: fallback hours per period and group** (`groups_ef.csv`, column `n_fallback`; checks `FB01` to `FB63` for the central clock in the order group, then period; `FB64` to `FB66` the group `all` at the long clock, `FB67` to `FB69` at the short clock, each in the order design, test, test_cut). A fallback hour has no usable ratio (3.9). By the writer's count the reasons over all 120,783 base rows are: a stage cannot be read 2,713 hours, a stage lies outside 2.5 to 20.0 ft 149 hours, an age is blank 0 (information I04 and I05).

Central clock:

| Id | design | test | test_cut |
|---|---|---|---|
| `all` | 582 | 1,966 | 1,945 |
| `lf_rising` | 62 | 150 | 150 |
| `lf_not_rising` | 520 | 1,816 | 1,795 |
| `rl_rises` | 0 | 6 | 6 |
| `rl_large` | 0 | 0 | 0 |
| `creek_heavy` | 0 | 0 | 0 |
| `creek_rest` | 0 | 0 | 0 |
| `low_water` | 36 | 615 | 603 |
| `high_12_20` | 70 | 375 | 375 |
| `high_20plus` | 168 | 128 | 128 |
| `upstream_rising` | 42 | 184 | 184 |
| `app_ahead` | 24 | 157 | 157 |
| `creek_hours` | 11 | 8 | 8 |
| `old_readings` | 0 | 121 | 116 |
| `caps_differ` | 0 | 0 | 0 |
| `ef_front` | 0 | 0 | 0 |
| `caps_differ_rising` | 0 | 0 | 0 |
| `caps_differ_not_rising` | 0 | 0 | 0 |
| `all_valid_rho` | 0 | 0 | 0 |
| `lf_rising_valid_rho` | 0 | 0 | 0 |
| `all_rho_le_1_5` | 582 | 1,966 | 1,945 |

Group `all` at the other clocks:

| Clock | design | test | test_cut |
|---|---|---|---|
| `long` | 582 | 2,044 | 2,023 |
| `short` | 582 | 2,000 | 1,979 |

**RH: hours with `rho` above 1.5 and above 2.0 per period** (group `all`, `groups_ef.csv`, columns `n_rho15` and `n_rho2`; checks `RH01` to `RH09` in the order clock (central, long, short), then period; `expected` is `n_rho15:n_rho2`). `rho` does not depend on the clock; the sets of hours differ by a few hours.

| Clock | design | test | test_cut |
|---|---|---|---|
| `central` | 96:22 | 83:14 | 83:14 |
| `long` | 96:22 | 83:14 | 83:14 |
| `short` | 96:22 | 83:14 | 83:14 |

**IC: hours on which the app's ice rule calls ice plausible** (groups G15 and G16, central clock, `groups_ef.csv`, column `n_ice`; checks `IC01` to `IC06` in the order G15 design, test, test_cut, then G16 design, test, test_cut). The replay's `tempC` is blank on every hour before 2020, so in the earlier years the month rule decides.

| Id | design | test | test_cut |
|---|---|---|---|
| `caps_differ` | 610 | 371 | 371 |
| `ef_front` | 938 | 543 | 543 |

**Fallback hours over all base rows** (information I04): design 600, test 2,262 (design plus test 2,862). Hours with a valid `rho` of exactly 1.0 (equal stages; information I05): design 2,141, test 2,537.

**AC: the creek split in the row accounting** (11.2; checks `AC01` to `AC09`, one per row of the three new scopes, `expected` is `rows_in:rows_dropped:rows_left`):

| Scope | step 0 `rl_rises` | step 1 `creek_heavy` | step 2 `no_usable_volume` |
|---|---|---|---|
| `creek_split_central` | 5052:0:5052 | 5052:445:4607 | 4607:517:4090 |
| `creek_split_long` | 5047:0:5047 | 5047:445:4602 | 4602:512:4090 |
| `creek_split_short` | 5034:0:5034 | 5034:445:4589 | 4589:499:4090 |

## 6. Measures [PLAN 6]

### 6.1 The cells (`cells.csv`)
A **row set** is given by a period (5.1), a group (5.4) and a clock: the hours of the group (in the reading set of the clock; for G14 in the set's old-reading hours) whose period is the row's period, in file order. Both yardsticks and all eleven numbers use the SAME hours of the row set (the reading set requires both yardsticks present and yardstick 2 above zero). For a row set of `n` hours, a number `X` (4.3) and a yardstick `y` (`y1` or `y2`), with `e` = `e(X, y)` of 4.4:
- `mae` = (sum of `abs(e)` in file order) / `n`; `bias` = (sum of `e` in file order) / `n` (the average signed error).
- At the main line `q = 15.0`: `low15` = `(100.0 * n_low) / n`, `high15` = `(100.0 * n_high) / n`, `off15` = `(100.0 * n_off) / n`, where `n_low` = hours with `e <= -15.0`, `n_high` = hours with `e >= 15.0`, `n_off` = hours with `abs(e) >= 15.0`.
- The same at the lines `10.0` and `25.0` (sensitivity): `low10, high10, off10, low25, high25, off25`.
Columns: `period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,low10,high10,off10,low25,high25,off25`. Yardstick ids `y1`, `y2`; number ids `P,N,Y0,Y1,P_NEW,C125,F0,C110,C130,C140,F1`. Order: period (`design`, `test`, `test_cut`), group (G01 to G14), clock (`central`, `long`, `short`), yardstick (`y1`, `y2`), number (the order of 4.3). 3 x 14 x 3 x 2 x 11 = 2,772 rows. Empty row set: `n 0`, every other value blank. Plain count of cells of the plan (design and test only): 1,848, each with five measures at the main line.

### 6.2 The per-year table (`years.csv`)
As 6.1 with the calendar year in place of the period: the row set is the hours of the group, clock and year (the year of `predTs`; the hours of the periods design and test only; no `test_cut`). Columns: `year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15`. Order: year (2012, 2013, ..., 2026), group, clock, yardstick, number. 15 x 14 x 3 x 2 x 11 = 13,860 rows. A year with no hour of the group gives `n 0` and blanks (2012 holds December only).

### 6.3 Paired differences against P (`paired.csv`)
For every number `X` other than `P` (ten numbers, in the order of 4.3 without `P`), on the same row set as 6.1, per hour (the difference is formed inside the hour, never between intervals):
- `dm = abs(e(X, y)) - abs(e(P, y))` (percentage points of error; negative: `X` is closer);
- `do = ind(abs(e(X, y)) >= 15.0) - ind(abs(e(P, y)) >= 15.0)`, with `ind` = 1 for true and 0 for false (an integer in -1, 0, 1; negative: `X` is badly off less often).
Point values: `d_mae` = (sum of `dm` in file order) / `n`; `d_off` = `(100.0 * (sum of do)) / n` (points of hours).
Columns: `period,group,clock,yardstick,number,n,d_mae,mae_lo,mae_hi,d_off,off_lo,off_hi,n_valid,n_skipped`. Order: period (`design`, `test`, then `test_cut`), group (G01 to G14), clock, yardstick, number. Rows: for `design` and `test`: 2 x 14 x 3 x 2 x 10 = 1,680. For `test_cut` (description only) ONLY the numbers `Y0, Y1, F0, C125` (in the order of 4.3: `Y0, Y1, C125, F0`) on the groups `all` and `lf_rising`, in the usual order of the other keys: 2 x 3 x 2 x 4 = 48 rows. Total 1,728. Empty row set: `n 0`, `d_mae`, `mae_lo`, `mae_hi`, `d_off`, `off_lo`, `off_hi` blank, `n_valid 0`, `n_skipped 10000`. The columns `mae_lo, mae_hi` are the 2.5% and 97.5% values of the statistic `d_mae`, `off_lo, off_hi` of `d_off`, from 6.4. In the plan's count: 10 numbers, 14 groups, 2 yardsticks, 3 clocks, 2 periods, two measures: 3,360 intervals.

### 6.4 The month-block bootstrap [source: cb 8.2, word for word apart from the statistic]
Month blocks only. Design rows use the 85 design months (`B = 85`, columns `u1..u85` of `boot`), test rows AND `test_cut` rows the 83 test months (`B = 83`, columns `u1..u83`; a month after the cut simply has no hour). All of the same 10,000 draws: data row `r` (1..10000, file order) of `boot` is draw `r`. The cell `n` in column `uk` is an exact integer (read as a number); for `k = 1..B` the `k`-th drawn block (0-based) is `j = (n * B) // 10^12` (Python integers; R `(n * B) %/% 1e12`, exact since `n * B < 1e14 < 2^53`). Build per draw the counts `c_j` (how many times block `j` was drawn). The block of an hour is the month index (3.1) of its `predTs`; a block with no hour of the set contributes nothing.
Per paired row, once before the draws: `Sm_j` = sum of `dm` over the hours of the row set in block `j` (file order), `So_j` = sum of `do` there, `N_j` = their count (`Sm_j = 0.0`, `So_j = 0`, `N_j = 0` for an empty block). For a draw: `nm`, `no` and `den` start at 0 and add `c_j * Sm_j`, `c_j * So_j` and `c_j * N_j` for `j = 0, 1, ..., B-1`, EVERY `j` included (plain loop, that order). Allowed and identical: skipping a `j` with `c_j = 0`; holding the counts as a 10,000 x B matrix `C` and computing `nm <- 0; for (j in 1:B) { nm <- nm + C[, j] * Sm[j] }` (vectorised over draws, blocks in order). Not allowed: `%*%`, `rowSums`, `crossprod`, a different order of `j`. The statistics of the draw are `nm / den` (for `d_mae`) and `(100.0 * no) / den` (for `d_off`). If `den == 0` the draw is skipped (counted in `n_skipped`, the same for both statistics); `n_valid = 10000 - n_skipped`. If `n_skipped > 500` or the row set is empty, the four interval columns are blank. Otherwise sort the valid values of each statistic ascending and take the percentiles `p = 0.025` and `0.975` by 3.2: `lo` is the 0.025 value, `hi` the 0.975 value. The point values are those of 6.3 (plain sums over the row set in file order).

### 6.5 The cells of the new numbers (`cells_ef.csv`) (new in 1.1) [PLAN 6]
The row set, the measures and the columns are those of 6.1 (`period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,low10,high10,off10,low25,high25,off25`); the periods are `design`, `test`, `test_cut`. The groups and numbers (number ids `P, N, Y0, Y1, C125, F0, YE, CEF, YE_run, CEF_run`, in this order inside a group):
- groups G01 to G14: the numbers `YE`, `CEF`; on G09 (`high_12_20`) and G10 (`high_20plus`) also `YE_run`, `CEF_run`;
- groups G15 and G16: the numbers `P, N, Y0, Y1, C125, F0, YE, CEF` (so that the new numbers can be read beside the old ones on the hours where they act; the cells of `C125` and `F0` are description: no label, no reading uses them);
- groups G18, G19, G20, G21: the numbers `P, N, Y0, Y1, YE, CEF`;
- group G22: the numbers `P, YE`;
- group G17 has no cells (its row set is different for each yardstick; its counts are in 6.8).
Order: period, group (G01 to G16, then G18, G19, G20, G21, G22), clock, yardstick, number. Rows: 74 (group, number) pairs x 3 periods x 3 clocks x 2 yardsticks = 1,332. An empty row set: `n 0`, every other value blank. The rows of `P, N, Y0, Y1, C125, F0` are computed exactly as in 6.1 and nothing else changes. The numbers `P_NEW, C110, C130, C140, F1` get no cell on G15 to G22, and `C125` and `F0` get none on G18 to G22 (a departure from plan section 6, "every number"; section 16, point 6).

### 6.6 The per-year table of the new numbers (`years_ef.csv`) (new in 1.1)
As 6.2 (columns `year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15`; years 2012 to 2026 from the periods design and test; no `test_cut`) for the groups G01 to G16, G18, G19 and the numbers: for G01 to G14 `YE`, `CEF`; for G15, G16, G18, G19 `P, N, Y0, Y1, YE, CEF`. Order: year, group, clock, yardstick, number. Rows: 52 (group, number) pairs x 15 years x 3 x 2 = 4,680. `YE_run`, `CEF_run`, the valid-ratio groups G20 and G21 and G22 have no per-year rows.

### 6.7 Paired differences of the new numbers (`paired_ef.csv`) (new in 1.1) [PLAN 6; plan section 23, point 10]
For a **pair** `X-Z` (two numbers of 4.3 and 4.5, here `CEF-P`, `YE-P`, `YE-Y0`, `YE-Y1`, and on G15 and G16 `C125-P`, `F0-P`), on the same row set as 6.1, per hour (the difference is formed inside the hour, never between intervals):
- `dm = abs(e(X, y)) - abs(e(Z, y))` (negative: `X` is closer than `Z`);
- `do = ind(abs(e(X, y)) >= 15.0) - ind(abs(e(Z, y)) >= 15.0)` (negative: `X` is badly off less often than `Z`).
Point values `d_mae` and `d_off`, the intervals and `n_valid`, `n_skipped` are as 6.3 and 6.4 (the same month blocks, the same 10,000 draws, the same rules for an empty set and for more than 500 skipped draws). Columns: `period,group,clock,yardstick,pair,n,d_mae,mae_lo,mae_hi,d_off,off_lo,off_hi,n_valid,n_skipped`.
- Periods `design`, `test`: the groups G01 to G16, G18, G19 with the four pairs in the order `CEF-P, YE-P, YE-Y0, YE-Y1`; the groups G20 and G21 (the hours with a valid ratio) with the three pairs `YE-P, YE-Y0, YE-Y1`. Rows: (18 x 4 + 2 x 3 = 78) x 2 periods x 3 clocks x 2 yardsticks = 936. Further, on G15 and G16 only, the two pairs `C125-P` and `F0-P` (description: no label, no reading uses them), inside each (period, group, clock, yardstick) block of G15 and of G16 the pairs are in the order `CEF-P, YE-P, YE-Y0, YE-Y1, C125-P, F0-P` (pair is the innermost key, as for every group); so: 2 groups x 2 pairs x 2 periods x 3 clocks x 2 yardsticks = 48 rows. They are not computed in `test_cut`. The numbers `P_NEW, C110, C130, C140, F1` and, on G18 to G22, `C125` and `F0` get no paired row.
- Period `test_cut` (description only; ruling 10 of plan section 23: CEF and YE join the numbers that get paired intervals in the sensitivity period): only the groups G01 and G02 and the pairs `CEF-P`, `YE-P`. Rows: 2 x 2 x 3 x 2 = 24.
Order: period (`design`, `test`, `test_cut`), group (G01 to G16, G18, G19, G20, G21), clock, yardstick, pair; the full sort key is period, then group, then clock, then yardstick, then pair, each in its stated order, with the pair innermost. Total 1,008 rows (936 + 48 + 24); with the 1,728 rows of `paired.csv`, 2,736 rows and 5,472 intervals (two statistics each). The pairs `YE-Y0` and `YE-Y1` are not computed in `test_cut`.

### 6.8 The hours where the cap's assumption failed (`cap_failed.csv`) (new in 1.1) [PLAN 5, group 14]
Group G17 (5.7) is formed per yardstick, clock and period: the hours of the reading set whose yardstick `T` (`T1` for `y1`, `T2` for `y2`) is above `1.2 * L`. For each period (`design`, `test`, `test_cut`), clock and yardstick, with `n` the hours of that set:
- `n_in_g15`: the hours of it that are also in G15;
- `share_in_g15 = (100.0 * n_in_g15) / n`;
- `n_cef_below`: the hours among those `n_in_g15` hours on which `CEF < T` (strict, `CEF` the whole number of 4.5, `T` the yardstick value);
- `share_cef_below = (100.0 * n_cef_below) / n_in_g15` (the denominator is the hours of G17 inside G15; blank when `n_in_g15` is 0).
Columns: `period,clock,yardstick,n,n_in_g15,share_in_g15,n_cef_below,share_cef_below`. Order: period, clock (`central`, `long`, `short`), yardstick (`y1`, `y2`). 18 rows; `n` is also the `n` of the G17 rows of `groups_ef.csv`. Description only: on these hours any looser cap looks better by construction; no reading uses this file. If `n` is 0, `n_in_g15`, `share_in_g15`, `n_cef_below` and `share_cef_below` are blank. If `n` is above 0 and `n_in_g15` is 0, `n_in_g15` and `n_cef_below` are `0`, `share_in_g15` is `0.000000` and `share_cef_below` is blank.

## 7. The calibration table by the model's claim (`bands.csv`) [PLAN 7, R5]

For each split `rising` (the hours of G02) and `not_rising` (the hours of G03) of the reading set of a clock, per period (`design`, `test`; no `test_cut`) and clock: the claim of an hour is `r = u / L` (one division of doubles). The **band** of the hour is the number of the edges `0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.0` (the literals, in this order) with `r >= edge` (so a value exactly on an edge belongs to the band that starts at that edge, and `r < 0.9` is band 0; `u <= 0` falls in band 0). Band ids, in order of band 0 to 7: `lt_0.9`, `0.9_1.0`, `1.0_1.1`, `1.1_1.2`, `1.2_1.3`, `1.3_1.5`, `1.5_2.0`, `ge_2.0`. The comparison is `r >= edge` on the quotient, not a product of the edge with `L` (a different rule from G12 and from "capped"; settled by plan section 23, point 12).
Per row set (split, period, clock, band) of `n` hours, with `T` the yardstick value of the hour (`T1` for `y1`, `T2` for `y2`) and `ratio = T / L`:
- `r_median` = median (3.2) of `r`; `h = (1.2 + r_median) / 2.0` (the point halfway between the cap and the median claim of the band).
- For each yardstick: `mean` = (sum of `ratio` in file order) / `n`; `median` = median of `ratio`; `share_gt12` = `(100.0 * count of hours with T > 1.2 * L) / n` (the product first, strict).
Columns: `split,period,clock,band,n,r_median,h,y1_mean,y1_median,y1_share_gt12,y2_mean,y2_median,y2_share_gt12`. Order: split (`rising`, `not_rising`), period, clock, band 0 to 7. 2 x 2 x 3 x 8 = 96 rows. Empty row set: `n 0`, the rest blank.

Expected hours per band at the central clock (design, test); the writer's counts, obtained like those of 5.6, checks BD01 to BD32 (`got` the `n` of the row of `bands.csv`):

| Band | `rising` design | `rising` test | `not_rising` design | `not_rising` test |
|---|---|---|---|---|
| `lt_0.9` | 675 | 1,069 | 2,148 | 2,951 |
| `0.9_1.0` | 846 | 936 | 31,631 | 29,850 |
| `1.0_1.1` | 1,273 | 1,015 | 17,930 | 17,686 |
| `1.1_1.2` | 709 | 605 | 2,170 | 2,634 |
| `1.2_1.3` | 319 | 259 | 680 | 876 |
| `1.3_1.5` | 249 | 263 | 399 | 544 |
| `1.5_2.0` | 173 | 186 | 122 | 231 |
| `ge_2.0` | 100 | 65 | 63 | 80 |

### 7.1 The bands of the Edwards Ferry ratio on the capped hours (`bands_ef.csv`, R5b) (new in 1.1) [PLAN 7, R5b]

Description only, no label. The row set is: the hours of the reading set of a clock that are **capped** (`u > 1.2 * L`, product first, strict) and whose period (`design`, `test`; no `test_cut`) is the row's. The **band** of an hour: if the hour is a fallback hour (3.9) the band is `fallback`; else the number of the edges `1.0, 1.05, 1.10, 1.20` (the literals, in this order) with `rho >= edge` (a value exactly on an edge belongs to the band that starts at that edge; the comparison is on `rho` itself), which gives band ids, in order: `lt_1.0`, `1.0_1.05`, `1.05_1.10`, `1.10_1.20`, `ge_1.20`; then `fallback` last. (Fallback hours have no ratio; they are not put in a band of ratios but are counted in their own row so that nothing is hidden. A valid hour with `rho` exactly 1.0 is in `1.0_1.05`.) Per row set (period, clock, band) of `n` hours, with `T` the yardstick value (`T1` for `y1`, `T2` for `y2`):
- `u_over_l_median` = median (3.2) of `u / L` (one division);
- for each yardstick: `median` = median of `T / L`; `share_gt12` = `(100.0 * count of hours with T > 1.2 * L) / n` (the product first, strict).
Columns: `period,clock,band,n,u_over_l_median,y1_median,y1_share_gt12,y2_median,y2_share_gt12`. Order: period (`design`, `test`), clock (`central`, `long`, `short`), band (the six ids above). 2 x 3 x 6 = 36 rows. Empty row set: `n 0`, the rest blank.

Expected hours per band (`bands_ef.csv`, column `n`; checks `RB01` to `RB36` in the row order of the file; the writer's counts, obtained like those of 5.6):


| Band | central design | central test | long design | long test | short design | short test |
|---|---|---|---|---|---|---|
| `lt_1.0` | 211 | 400 | 210 | 404 | 211 | 397 |
| `1.0_1.05` | 612 | 760 | 612 | 759 | 612 | 758 |
| `1.05_1.10` | 388 | 418 | 388 | 419 | 387 | 417 |
| `1.10_1.20` | 467 | 428 | 468 | 429 | 466 | 429 |
| `ge_1.20` | 408 | 438 | 408 | 441 | 408 | 438 |
| `fallback` | 19 | 60 | 19 | 66 | 19 | 60 |

## 8. The reading rules R1 to R7 [PLAN 7, section 16 notes 2 to 5; plan version 4]

Every reading uses "badly off" (either side, line 15) with its paired interval (6.3), and holds only if it holds **in both periods and at all three clocks**. The rules are mechanical, on WRITTEN numbers (`mic`, 3.3), and they write a fixed list of rows to `readings.csv` (columns `reading,subject,detail,value`; text values are exactly the strings below; numbers `%.6f`; counts plain integers; a blank value is the empty field). A reading never uses group G14, `test_cut`, or the bracket number `P_NEW`. The labels say what the rule found on this record, against these yardsticks; they are not a design and never mean "adjust the app". No label has a comma (the files are unquoted); the report may print `mixed by band` as "mixed, by band".

**The class of an interval** (used by R1 and R2). For a pair of written strings `(lo, hi)`: `blank` if either is blank; else `below` if `mic(hi) < 0`; else `above` if `mic(lo) > 0`; else `neither`. (The whole interval below zero, the whole interval above zero, or neither.) Where the plan says "badly off", the interval is that of `d_off` (`off_lo`, `off_hi`) of the matching row of `paired.csv`.

### 8.1 R1, the rule on rising water (subject `Y1`)
Rows of `paired.csv` with group `lf_rising`, number `Y1`, each yardstick, period (`design`, `test`), clock. Rows written, in this order: for yardstick (`y2`, then `y1`), for period, for clock: `R1,Y1,<yardstick>|<period>|<clock>,<class of the interval>`. Then one row `R1,Y1,label,<label>`. The label rests on the six cells against `y2` only (note 2 of section 16); the six cells against `y1` are reported beside them without a label:
- `holds up` if all six `y2` cells are `below`;
- `does not hold up` if at least one `y2` cell is `above`;
- `unclear` otherwise (including any `blank` cell that does not meet the first two rules).

### 8.2 R2, over all hours (subjects `Y0`, then `Y1`)
The same as R1 with group `all` and the number `Y0`, then `Y1`: rows `R2,<subject>,<yardstick>|<period>|<clock>,<class>` in the order of 8.1, then `R2,<subject>,label,<label>` with the same three labels and the same rules.

### 8.3 R3, the creek part (a size, subject `Y1`)
Per period (`design`, `test`) and clock (the six cells). On Little Falls rising hours (G02), with `share(X, y) = (100.0 * n_off) / n` over a row set (`n_off` = hours with `abs(e(X, y)) >= 15.0`):
- **real**: the row set is G02 of the reading set; `n_real` = its hours; `lead1_real = share(P, y1) - share(Y1, y1)`; `lead2_real = share(P, y2) - share(Y1, y2)`; `creek_real = lead1_real - lead2_real` (the lead against yardstick 1 minus the lead against yardstick 2, in points of hours).
- **placebo** (the creek look's second placebo, 4.2, built and restricted to its hours as there): the row set is the group `lf_rising_placebo` (G02 hours of the placebo reading set of 5.2, whose yardstick 2 is `T2p`); `n_plac` = its hours; `lead1_plac = share(P, y1) - share(Y1, y1)` (against `T1`, on the placebo hours); `lead2_plac = share(P, y2p) - share(Y1, y2p)` (against `T2p`); `creek_plac = lead1_plac - lead2_plac`.
- **net** = `(creek_real - creek_plac) / lead1_real`, a fraction. It is **not defined** (blank, class `undefined`) when `n_real = 0` or `n_plac = 0` or `mic(lead1_real written) <= 0` (the lead against yardstick 1 is zero or below).
- **class** of the cell: `undefined` if the net is not defined; else, on the written net, `creek` if `mic(net) >= 500000`; `real` if `mic(net) < 250000`; else `between`.
Rows written: for period, for clock, for the ten items in this order `n_real` (integer), `n_plac` (integer), `lead1_real`, `lead2_real`, `creek_real`, `lead1_plac`, `lead2_plac`, `creek_plac`, `net`, `class`: `R3,Y1,<period>|<clock>|<item>,<value>` (an item that cannot be computed because its row set is empty is blank, `class` then `undefined`). Then `R3,Y1,label,<label>`:
- `not defined` if at least one of the six `class` values is `undefined`;
- else `mostly creek water` if all six are `creek`;
- else `mostly real` if all six are `real`;
- else `in between`.
(50% or more is "mostly creek water", under 25% "mostly real", else "in between", as the plan fixes; the rule needs all six cells, as every reading of this study.)

### 8.4 R4, the candidates `C125` and `F0` (the third subject, `CEF`, is in 8.6)
For a subject `X`, each yardstick (`y1`, `y2`), period, clock (twelve cells): `cond_a` = 1 if the row of `paired.csv` with group `lf_rising` and number `X` has `off_hi` non-blank and `mic(off_hi) < 0` (the candidate is badly off less often than P on Little Falls rising hours, the whole interval below zero), else 0; `cond_b` = 1 if the row with group `all` and number `X` has `mae_hi` non-blank and `mic(mae_hi) < 100000` (on all hours the upper end of the interval of the difference in mean absolute error lies below +0.10 points), else 0; `cell` = 1 if both are 1, else 0. Rows written: for yardstick, for period, for clock, in this order `R4,<X>,cond_a|<yardstick>|<period>|<clock>,<0 or 1>`, then `cond_b|...`, then `cell|...`. Then `R4,<X>,label,<label>`: `qualifies` if all twelve `cell` values are 1, else `does not qualify`. A `blank` interval fails its condition. Qualifying means "a candidate for the check on new rises"; it never means "adjust now".

### 8.5 R5, the owner's claim (calibration by the model's claim)
Read from `bands.csv` (section 7). For each split (`rising`, `not_rising`) and each band above 1.2, in order `1.2_1.3`, `1.3_1.5`, `1.5_2.0`, `ge_2.0`:
- **judged** = 1 if the `n` of the row (split, `design`, `central`, band) is at least 100 AND the `n` of the row (split, `test`, `central`, band) is at least 100 (note 4 of section 16: at least 100 hours in both periods at the central clock), else 0.
- For each of the twelve cells (yardstick `y1`, `y2`; period `design`, `test`; clock `central`, `long`, `short`), on the row (split, period, clock, band): `blank` if its `n` is 0; else `at_or_above_h` if `mic(<y>_median) >= mic(h)` (the written median of `T / L` of the yardstick against the written `h` of that same cell, which is built from that cell's own `r_median`), else `below_h`.
- **band label**: `not judged` if judged is 0; else `the cap holds back a number that was nearer` if all twelve cells are `at_or_above_h`; else `the cap was nearer` if all twelve are `below_h`; else `mixed`. (A cell that is `blank` makes the label `mixed`.)
- **overall label** of the split, over its judged bands: `no band judged` if none is judged; `the cap suppresses` if every judged band has the label `the cap holds back a number that was nearer`; `the cap does its job` if every judged band has the label `the cap was nearer`; else `mixed by band`. The band ids by label are listed.
Rows written, split outer (`rising`, `not_rising`): first for each band in the order above: `R5,<split>|<band>,judged,<0 or 1>`, then the twelve rows `R5,<split>|<band>,cell|<yardstick>|<period>|<clock>,<value>` (yardstick, period, clock in the usual orders), then `R5,<split>|<band>,label,<band label>`; after the four bands: `R5,<split>,overall,<overall label>`, `R5,<split>,bands_holds_back,<band ids joined by ;>`, `R5,<split>,bands_cap_nearer,<...>`, `R5,<split>,bands_mixed,<...>`, `R5,<split>,bands_not_judged,<...>` (band ids in band order, empty field if none). The two splits are read separately; the label is NOT combined across them.

Rows of `readings.csv`: R1 13, R2 26, R3 61, R4 74, R5 122; 296 in all, in the order R1, R2, R3, R4, R5.

The readings of 8.6 to 8.9 (new in 1.1) are written to `readings_ef.csv` (11.5), with the same columns (`reading,subject,detail,value`), the same conventions and the same class of an interval as 8 (the class of `(lo, hi)`: `blank`, `below`, `above` or `neither`). They are read from `paired_ef.csv` (6.7) and `paired.csv`. A new reading never uses group G17 or G22, `test_cut`, the numbers `YE_run`, `CEF_run`, or the bracket number `P_NEW`. The labels say what the rule found on this record, against these yardsticks; they never mean "adjust the app", and none is a ranking. No label has a comma: where the plan prints "unclear, harm at the long end" the file has `unclear harm at the long end`.

### 8.6 R4 with CEF as the third subject (subject `CEF`) [PLAN 7, R4; plan section 21, ruling 6]
R4 now has three subjects: `C125` and `F0` as in 8.4 (read from `paired.csv`, rows in `readings.csv`) and `CEF`. For `CEF`, each yardstick (`y1`, `y2`), period (`design`, `test`), clock (twelve cells): `cond_a` = 1 if the row of `paired_ef.csv` with group `lf_rising`, pair `CEF-P`, has `off_hi` non-blank and `mic(off_hi) < 0` (CEF is badly off less often than P on Little Falls rising hours, the whole interval below zero), else 0; `cond_b` = 1 if the row with group `all`, pair `CEF-P`, has `mae_hi` non-blank and `mic(mae_hi) < 100000`, else 0; `cell` = 1 if both are 1, else 0. Rows written, in the order of 8.4 (for yardstick, for period, for clock: `cond_a`, then `cond_b`, then `cell`): `R4,CEF,cond_a|<yardstick>|<period>|<clock>,<0 or 1>`, `R4,CEF,cond_b|...`, `R4,CEF,cell|...`. Then `R4,CEF,label,<label>`: `qualifies` if all twelve `cell` values are 1, else `does not qualify`; a `blank` interval fails its condition. Then one row `R4,all,k_of_3,<k>`: the number (an integer) of the three subjects `C125`, `F0`, `CEF` whose label is `qualifies`. The report says "k of 3 qualified" and never ranks the three. For C125 and F0, qualifying means "a candidate for the check on new rises". For CEF it does not on its own: CEF is a candidate for the check on new rises only if its R4 label is `qualifies` AND the R6 label (8.8) is `holds up where it acts` (plan section 11). It never means "adjust now". Rows: 37 + 1 = 38.

### 8.7 R5b (description, no label) [PLAN 7, R5b]
R5b is the table of 7.1 (`bands_ef.csv`). It has no label and no row in `readings_ef.csv`.

### 8.8 R6, the Edwards Ferry cap where it acts (subject `CEF`) [PLAN 7, R6; plan section 21, rulings 1 and 5]
Group G15 (`caps_differ`), CEF against P (pair `CEF-P`, group `caps_differ` of `paired_ef.csv`), against both yardsticks, in twelve cells (yardstick `y1`, `y2`; period `design`, `test`; clock `central`, `long`, `short`; the cell id is `<yardstick>|<period>|<clock>`). Two measures are read, because "badly off" alone does not see a higher number on an hour on which P was already badly high (P stands at exactly `1.2 * L` there):
- (1) the difference in "badly off": the interval `(off_lo, off_hi)` of the row. By construction `d_off = (100.0 * (n_through - n_rescue)) / n`, with `n_through` the hours on which P is within 15% (`abs(e(P, y)) < 15.0`) and CEF is badly off (`abs(e(CEF, y)) >= 15.0`) and `n_rescue` the hours on which P is badly off and CEF is not;
- (2) the paired difference in absolute error: the interval `(mae_lo, mae_hi)` of the row.
Per cell also written: `n_p_high` = hours of the row set with `e(P, y) >= 15.0` (P already badly high), `n_through`, `n_rescue` (counts).
**Gate.** The reading is made only if the group G15 holds at least 100 hours in both periods at the central clock: `n_g15` of (`design`, `central`) and of (`test`, `central`) both `>= 100`; the row `gate` is `met`, else `not met`.
**Label** (the first rule that applies, in this order):
1. `too few hours` if the gate is `not met`.
2. `holds up where it acts` if the class of (1) is `below` in all twelve cells AND the class of (2) is `below` in all twelve cells (upper ends below zero, no margin).
3. `lets through more than it rescues` if the class of (1) is `above` in the two cells `y2|design|central` and `y2|test|central` (the whole interval above zero at the central clock in both periods against yardstick 2). Further cells where (1) is `above` are named in `off_above_cells`.
4. If at least one cell has class `above` for (1) and none of these cells has the clock `central`: `unclear harm at the long end` if all of them have the clock `long`; `unclear harm at the short end` if all have the clock `short`; `unclear harm at the long and short ends` if both clocks occur. (Harm seen only at an end of the clock range is not read as "lets through more".)
5. `unclear` otherwise (also when a cell is `blank`). "Unclear" is reported with the sign of (2): the row `mae_classes` gives the classes of (2) of the twelve cells.
Rows written to `readings_ef.csv`, in this order: `R6,CEF,n_g15|design|central,<n>` and `R6,CEF,n_g15|test|central,<n>` (integers); `R6,CEF,gate,<met or not met>`; then for each measure in the order `off` (the class of (1)), `mae` (the class of (2)), `n_p_high`, `n_through`, `n_rescue`, and inside it for yardstick (`y1`, `y2`), period, clock in the usual orders: `R6,CEF,<measure>|<yardstick>|<period>|<clock>,<class or count>`; then `R6,CEF,off_above_cells,<the cell ids with class above, in the order of the cells, joined by ;>` (empty field if none); `R6,CEF,mae_classes,<below>:<above>:<neither>:<blank>` (four counts over the twelve cells of (2)); `R6,CEF,label,<label>`; `R6,CEF,candidate,<yes or no>`: `yes` if `R4,CEF,label` is `qualifies` and `R6,CEF,label` is `holds up where it acts`, else `no`. Rows: 3 + 60 + 4 = 67.

### 8.9 R7, the Edwards Ferry estimate (pairs `YE-P`, `YE-Y0`, `YE-Y1`) [PLAN 7, R7; plan section 21, rulings 2 and 10]
Read on the hours with a valid `rho` (groups G20 `all_valid_rho` and G21 `lf_rising_valid_rho`, version `valid`); the same on all hours of the group (G01 `all`, G02 `lf_rising`, version `full`) is written beside it without a label. Against yardstick 2 in six cells (period, clock) each; the same figures against yardstick 1 are written beside them without a label. The class of a cell is that of the interval of `d_off` (`off_lo`, `off_hi`) of the matching row of `paired_ef.csv` (pair, group, period, clock, yardstick).
- (a) pair `YE-P`, groups `lf_rising` and `all`: `holds up` if all six `y2` cells of the version `valid` are `below`; `does not hold up` if at least one is `above`; else `unclear` (as R1).
- (b) pair `YE-Y0`, groups `lf_rising` and `all`: `beats Little Falls now` if all six are `below`; `does not beat Little Falls now` if at least one is `above`; else `unclear`.
- (c) pair `YE-Y1`, group `lf_rising` only (Little Falls rising hours): `Edwards Ferry adds` if all six are `below`; `Edwards Ferry does not add` if at least one is `above`; else `unclear`. On all hours (group `all`) the cells of (c) are written without a label: `Y1` can never be below `Y0` and `YE` can, so on falling water `YE` would lead for a reason that has nothing to do with the upstream gauge.
Whatever R7 shows, it is about forecasting Little Falls a few hours ahead, not about Great Falls now.
Rows written to `readings_ef.csv`: for pair (`YE-P`, `YE-Y0`, `YE-Y1`), for group (`lf_rising`, `all`), for version (`valid`, then `full`): the twelve rows `R7,<pair>,<group>|<version>|<yardstick>|<period>|<clock>,<class>` (yardstick `y2` first, then `y1`; period; clock; as R1), and, right after the twelve rows of a `valid` version, the row `R7,<pair>,<group>|valid|label,<label>` where a label is defined: (`YE-P`, `lf_rising`), (`YE-P`, `all`), (`YE-Y0`, `lf_rising`), (`YE-Y0`, `all`), (`YE-Y1`, `lf_rising`). Rows: 3 x 2 x 2 x 12 = 144, plus 5 labels = 149.

Rows of `readings_ef.csv`: R4 38, R6 67, R7 149; 254 in all, in the order R4, R6, R7.

## 9. The stopping checks (a) to (e) and four identities [PLAN 8]

Each of the checks (a) to (c) is on its OWN declared set of hours and is a reproduction of an earlier study's numbers by this study's code; the checks (d) and (e) and the four identities (9.4 to 9.6) are new in 1.1 (the fourth in 1.2). They are computed BEFORE any table is written. A mismatch stops the run: write `checks.csv` only (rows computed so far, result `F` on the failing rows) and report; do not adjust anything. **Tolerance** for all three: counts (`n`, `n_capped`, `n_low`) must be equal as integers; a number written with six decimals must be equal as a written string, or differ by at most 1 in `mic` (one unit of 1e-6; this allows a last-digit difference in parsing); any larger difference fails.

Each check row of `checks.csv` is one target row: `expected` is the target values joined by `:` (as written below), `got` is the analyst's values written the same way (six decimals by `%.6f`, with the `-0.000000` rule), `result` is `P` or `F`.

### 9.1 Check (a): P and N reproduce the creek look's rows (`CA01` to `CA36`)
**Set (the creek look's set).** For a clock: the base rows (4.1) that pass steps 0 to 6 of 5.2 ONLY (no `hard_flag_old` step, no age step): `T1` present and in range, `D` present, `T2 > 0.0`. Groups on that set: `all` (every hour); `lf_rising` (the rule G02); `rl_large` (the rule G05). Numbers: `P` (`predictedCFS`) and `N` (`rnd(u)`; the creek look's "precap"). For a target row, over the hours of its period, group and clock, with `e_lf = error(X, T1)` and `e_falls = error(X, T2)` (yardstick 2 is the creek look's "floor" case, central clock = `central` here, long, short): `n`; `n_capped` = hours with `u > 1.2 * L`; `low_lf` = `(100.0 * count(e_lf <= -15.0)) / n`; `high_lf` = `(100.0 * count(e_lf >= 15.0)) / n`; `bias_lf` = (sum of `e_lf` in file order) / `n`; `low_falls`, `high_falls`, `bias_falls` likewise with `e_falls`. Targets (copied from the creek look's `B2_errors.csv`, rows with source `real`, scenario `floor`; `number` `P` is its "shown", `N` its "precap"; 36 rows in this order, `CA01` the first):

```
period,group,number,clock,n,n_capped,low_lf,high_lf,bias_lf,low_falls,high_falls,bias_falls
design,all,P,central,59616,2119,2.665392,2.220880,-0.148001,2.177268,2.802939,0.577524
design,all,P,long,59613,2120,2.836630,2.063308,-0.153432,2.303189,2.578297,0.566508
design,all,P,short,59632,2116,2.250470,3.313657,-0.115507,1.816139,4.284612,0.630511
design,all,N,central,59616,2119,2.529522,3.515835,0.645388,2.064882,4.020733,1.413911
design,all,N,long,59613,2120,2.642041,3.304648,0.607786,2.152215,3.749182,1.361844
design,all,N,short,59632,2116,2.220284,4.407030,0.783612,1.794339,5.010732,1.600191
test,all,P,central,59708,2549,3.954244,3.461848,-0.243505,3.071615,4.317679,0.683429
test,all,P,long,59708,2549,4.197093,3.307764,-0.244258,3.307764,4.128425,0.678750
test,all,P,short,59712,2544,3.274049,4.509981,-0.231382,2.522106,5.596865,0.717414
test,all,N,central,59708,2549,3.743217,4.945736,0.665638,2.870637,5.617338,1.621873
test,all,N,long,59708,2549,3.905674,4.702887,0.641380,3.031420,5.364440,1.591834
test,all,N,short,59712,2544,3.248928,5.618636,0.754461,2.498660,6.380627,1.738909
design,lf_rising,P,central,4371,844,15.442690,2.653855,-3.864258,11.278884,5.147563,-1.398885
design,lf_rising,P,long,4369,842,16.433967,2.151522,-4.854995,11.696040,4.303044,-2.460781
design,lf_rising,P,short,4369,841,12.474250,7.049668,-0.323812,9.040970,14.053559,2.379861
design,lf_rising,N,central,4371,844,14.298787,11.507664,1.991042,10.340883,14.253031,4.964042
design,lf_rising,N,long,4369,842,14.648661,9.979400,0.634335,10.437171,12.130922,3.417384
design,lf_rising,N,short,4369,841,12.153811,18.448157,6.558631,8.834974,21.606775,10.102535
test,lf_rising,P,central,4464,778,21.348566,3.068996,-5.836749,14.695341,6.003584,-2.481301
test,lf_rising,P,long,4476,778,22.319035,2.636282,-6.505955,15.616622,5.317248,-3.202291
test,lf_rising,P,short,4470,778,19.194631,6.733781,-3.306468,13.646532,13.266219,0.286735
test,lf_rising,N,central,4464,778,19.802867,11.693548,-1.317554,13.239247,13.799283,2.271665
test,lf_rising,N,long,4476,778,20.196604,9.986595,-2.162769,13.672922,12.220733,1.356402
test,lf_rising,N,short,4470,778,18.970917,16.621924,1.726313,13.445190,19.955257,5.616131
design,rl_large,P,central,270,138,32.962963,11.481481,-8.401640,29.259259,18.148148,-4.179174
design,rl_large,P,long,270,138,35.185185,8.148148,-10.890141,31.851852,15.555556,-7.041486
design,rl_large,P,short,269,137,21.561338,24.163569,-0.415986,18.959108,36.431227,4.793860
design,rl_large,N,central,270,138,23.333333,44.444444,30.059201,21.111111,48.888889,40.383003
design,rl_large,N,long,270,138,23.703704,41.851852,23.390943,22.592593,45.185185,31.538372
design,rl_large,N,short,269,137,18.215613,52.044610,52.182636,16.356877,55.762082,69.026521
test,rl_large,P,central,452,240,24.778761,9.955752,-4.520439,19.469027,19.469027,0.368643
test,rl_large,P,long,452,240,29.424779,7.964602,-7.029392,24.778761,14.159292,-2.314935
test,rl_large,P,short,452,240,12.168142,23.893805,3.620096,8.628319,43.141593,9.265043
test,rl_large,N,central,452,240,18.805310,44.911504,31.912640,14.380531,48.230088,39.281648
test,rl_large,N,long,452,240,20.353982,40.486726,27.934915,16.371681,42.920354,34.951439
test,rl_large,N,short,452,240,11.946903,53.761062,44.005236,8.407080,59.513274,52.725625
```

### 9.2 Check (b): Y0 and Y1 reproduce the clock build's columns (`CB01` to `CB36`)
**Set (the clock build's set).** For a clock (the clock build's "truth" `central`, `long`, `short`): the base rows (4.1) with `T1` present and in range, and with `truthDependentHard` NOT equal to `"1"` in the OLD row and NOT equal to `"1"` in the NEW row of the same hour (the NEW file is read for this check, for the hard flag only). No `D`, no `T2`, no age step. Groups on that set: `all`; `lf_rising` (G02 rule); `rl_rises` (G04 rule). Numbers `Y0` and `Y1` (4.3; `Y1` uses `clock0` of the OLD `lfCap`, equal to the NEW clock by check B04). Per target row: `n`; `mae` = (sum of `abs(error(X, T1))`) / `n`; `n_low` = hours with `error(X, T1) <= -15.0`. Targets (copied from the clock build's `new_cap_yardsticks.csv`, columns `n`, `mae_other`, `n_low_other`, comparisons `Y0` and `Y1`; 36 rows in this order, `CB01` the first):

```
period,group,clock,number,n,mae,n_low
design,all,central,Y0,59970,2.911800,980
design,all,central,Y1,59970,2.902187,461
design,all,long,Y0,59966,3.380650,1307
design,all,long,Y1,59966,3.287935,644
design,all,short,Y0,59987,1.385672,210
design,all,short,Y1,59987,1.960639,72
test,all,central,Y0,59368,3.495712,1355
test,all,central,Y1,59368,3.878856,762
test,all,long,Y0,59402,3.992149,1709
test,all,long,Y1,59402,4.325983,989
test,all,short,Y0,59369,1.657724,345
test,all,short,Y1,59369,2.529945,134
design,lf_rising,central,Y0,4395,8.554867,539
design,lf_rising,central,Y1,4395,7.878264,122
design,lf_rising,long,Y0,4395,9.679352,705
design,lf_rising,long,Y1,4395,8.214069,186
design,lf_rising,short,Y0,4395,4.535602,140
design,lf_rising,short,Y1,4395,8.752295,24
test,lf_rising,central,Y0,4397,9.697925,608
test,lf_rising,central,Y1,4397,12.163506,157
test,lf_rising,long,Y0,4412,10.746142,752
test,lf_rising,long,Y1,4412,12.744877,203
test,lf_rising,short,Y0,4403,5.255851,202
test,lf_rising,short,Y1,4403,11.598876,34
design,rl_rises,central,Y0,2220,7.461422,300
design,rl_rises,central,Y1,2220,6.169229,120
design,rl_rises,long,Y0,2220,8.696475,381
design,rl_rises,long,Y1,2220,6.994994,175
design,rl_rises,short,Y0,2220,3.407667,65
design,rl_rises,short,Y1,2220,5.040006,21
test,rl_rises,central,Y0,2948,8.895538,485
test,rl_rises,central,Y1,2948,7.709979,225
test,rl_rises,long,Y0,2948,10.311728,606
test,rl_rises,long,Y1,2948,8.725415,303
test,rl_rises,short,Y0,2945,4.068179,131
test,rl_rises,short,Y1,2945,5.824023,41
```

### 9.3 Check (c): yardstick 2 equals the creek look's (`CC01` to `CC07`, and the falls columns of check (a))
The plan says yardstick 2 must equal the creek look's "on every common hour". The creek look wrote no per-hour table except a short listing, so this study reads the check through two things, settled by plan section 23, point 2 (the report calls it strong evidence and not a proof):
1. **The falls columns of check (a).** `low_falls`, `high_falls` and `bias_falls` of the 36 rows of 9.1 are built from `T2` of every hour of the set of check (a); that set contains every hour of this study's set (this study's set is the creek look's set minus the hours of steps 7 to 9 of 5.2), and `n` is also compared. A different `T2` on any hour moves `bias_falls` (a sum over every hour of the set, compared to six decimals) unless the difference is below a rounding error, and an hour dropped differently changes `n`. This is sufficient for a check that the same series, reading rule, timing term and clock are used; it is not a proof of equality hour by hour.
2. **Seven per-hour rows.** The creek look listed seven hours with scenario `floor` (all in the group `lf_rising`, test years). For each, compute at the stated clock `T1`, `D` (the creek look's "b") and `T2` from 4.2, written with `%.6f`; `expected` is `t_lf:b:t_falls` as below (`CC01` the first). Tolerance as above.
```
clock,predTs,t_lf,b,t_falls
central,2020-07-22T06:00:00.000Z,2798.166622,406.047029,2392.119593
central,2020-09-10T06:00:00.000Z,5712.402073,1448.717933,4263.684139
central,2020-09-10T08:00:00.000Z,5805.278062,1455.108396,4350.169665
long,2020-07-22T06:00:00.000Z,2810.000000,414.567846,2395.432154
long,2020-09-10T06:00:00.000Z,5795.610800,1465.960558,4329.650241
long,2020-09-10T08:00:00.000Z,5722.685766,1413.877078,4308.808688
short,2020-09-10T09:00:00.000Z,5770.601798,1316.969000,4453.632798
```

### 9.4 Check (d): the first look's counts (`D01` to `D05`) (new in 1.1) [PLAN 8, (d); plan section 21, finding 7]
With the first look's own definitions (hourly file only, a reading 30 minutes old, the lag of the all-years fit as its script has it), the five counts of its results file must come out exactly. Two independent scripts of the earlier study already agree on these counts, so a mismatch means that the analyst reads the columns differently. **This check tests the reader of the columns, not the study's own `rho`;** it deliberately differs from the study in the places listed in item 9. Its choices, word for word from the first look's script `[source: ef]`, are:
1. Read `hourly` (S03) only. For each data row and each of the three columns `ef_stage` (column 3), `lf_discharge` (column 4), `water_temp_c` (column 6): the value is the number when the field is non-blank, parses, and is **strictly greater than 0.0**; otherwise it is missing. (So a temperature of 0.0 or below is missing here: the first look's choice, used for this check only.) The hour key of the row is `K` of its `timestamp` (3.1); an hour with no row has all three values missing.
2. `val(col, k)` is the value of column `col` at hour key `k` (missing if none).
3. `interp(k0, h, col)`: `fl = floor(h)`, `b = k0 + fl`, `f = h - fl` (`h` a double number of hours, possibly negative); `x = val(col, b)`, `y = val(col, b + 1)`; missing if `x` or `y` is missing; else `x + f * (y - x)`. **No placement offset** (the stamp of an hour is its time), and no rule for one missing neighbour.
4. `efi(k0, h)`: `s = interp(k0, h, ef_stage)`; `tc = val(water_temp_c, k0)` (the temperature of the hour `k0` itself); missing if `s` is missing; else `160.0 * s ** 2.36` if `tc` is present and `tc <= 10.0`, else `126.0 * s ** 2.46`. No stage range.
5. `lag(q) = 273.0 * (max(q, 1000.0) ** (-0.394))` hours (rounded coefficients, lower limit 1000.0, **no upper limit**).
6. For every hour key `k` that has a row in `hourly` (all 130,416 rows; the order does not matter): `lf0 = interp(k, -0.5, lf_discharge)` (skip the hour if missing); `lg = lag(lf0)`; `tr = interp(k, 0.36 * lg, lf_discharge)`; `e_gf = efi(k, -0.64 * lg)`; `e_lf = efi(k, -lg)`; skip the hour if `tr`, `e_gf` or `e_lf` is missing; `ratio = e_gf / e_lf`; `cap = 1.2 * lf0`; `c3 = (1.2 * lf0) * max(1.0, ratio)`.
7. Counts over the hours not skipped: `n` (D01); `above_cap` = hours with `tr > cap` (D02); `above_c3` = hours with `tr > c3` (D03); `loose` = hours with `c3 > (1.2 * lf0) * 1.0001` (D04); `loose_true` = the loose hours with `tr > 1.2 * lf0` (D05).
8. Targets (copied from the first look's results file; counts must be equal as integers): `D01_hours` 124456; `D02_above_cap` 1833; `D03_above_c3` 1127; `D04_looser` 39416; `D05_looser_above_12L` 1297. (The same file gives other figures; none is used.)
9. How this differs from the study's own rule (so that nobody "fixes" one to match the other): the first look reads the stages and Little Falls at integer-hour stamps with no 22.5 minute placement; its Little Falls reading is at `t - 0.5` hours, not the replay's `lfCap` and `age_lf_h`; its lag is the rounded all-years fit; its second stage is read at `t - lag`, not `t - a - lag`; it takes the temperature from `water_temp_c` of the hourly file (missing at 0.0 or below) and not from `tempC`; it applies no stage range and no fallback; it uses no shadow file. The yardstick `tr` here is its own, Little Falls at `t + 0.36 * lg`, not the clock of 3.6.

### 9.5 Check (e): hours worked out by hand (`HE01` to `HE11`) (new in 1.1) [PLAN 8, (e); plan section 21, finding 7]
The writer worked out `rho`, `YE` and `CEF` (and the run variant) by hand for eleven named hours, with every intermediate value written down, so that each analyst's `rho` can be tested against numbers that do not come from either program. The hours are estimate hours of the reading set at all three clocks (the writer checked). They cover: a reading below 1,400 cfs (HE01, HE11); one above 12,050 cfs (HE02, HE06, HE07, HE09, HE10); a cold hour (HE03, HE08); a fallback hour (HE04, HE06); an hour with one Edwards Ferry neighbour missing (HE05); a capped hour with `rho` above 1 (HE02, HE03, HE09, HE10); falling water (HE07); an age of 2.0 hours (HE09). Values are printed with 12 significant digits; `tau` in epoch milliseconds with three decimals; `w = (tau - cLo) / 3600000.0` where `cLo = lo0 + 1350000.0` (3.5); an hour label such as `2013-10-06T23` is the start of that hour, whose stage is the value placed at that hour plus 22.5 minutes. The stage values are the `ef_stage` values of `hourly` at those hours. The **check string** of an hour is `lagE:S1:S2:k:rho:YE:CEF:rho_run:YE_run:CEF_run`, each value written `%.6f` (a stage that cannot be read is the empty field; on a fallback hour `rho` is `1.000000`); the analyst forms the same string from his own program for the hour and compares by `mic` (3.3; one unit of 1e-6 allowed; `YE`, `CEF`, `YE_run`, `CEF_run` are whole numbers and must be equal). Both stages are always read, also when the other one is missing; `k` is always the exponent of 3.8 from the temperature, also on a fallback hour; a stage that is present but outside 2.5 to 20.0 ft is written with its value. Only a stage that `EF` returns as missing is the empty field. `got` and `expected` are these strings.

**HE01, 2013-10-07T10:00:00.000Z**: a reading below 1,400 cfs; no temperature (default law).
- Inputs: `K` 383650; `t` 1381140000000.0; `L` 1370.0; `a` 1.0; `u` 1279.25795892; `P` 1279; `tempC` blank.
- Lag: `Qc` 1400.0; `ln(Qc)` 7.2442275156; exponent `5.268869 + (-0.352907) * ln(Qc)` 2.71233040015; `lagE` 15.0643405828 hours.
- S1: tau = 1381105291759.297; lo0 = hour 2013-10-06T23; stages 3.48 and 3.48; w = (tau - cLo) / 3600000.0 = 0.983822027045; S1 = 3.48.
- S2: tau = 1381082168373.902; lo0 = hour 2013-10-06T17; stages 3.44 and 3.45; w = (tau - cLo) / 3600000.0 = 0.56065941725; S2 = 3.44560659417.
- `k` 2.46; `S1 / S2` 1.00998181449; `rho` 1.02473446458. `L * rho` 1403.88621647, so `YE` 1404. `1.2 * L` 1644; `(1.2 * L) * max(1.0, rho)` 1684.66345976; `min(u, .)` 1279.25795892, so `CEF` 1279.
- Run variant: the same as the main variant (`L` is not above 12050.0).
- Expected (`HE01`): `15.064341:3.480000:3.445607:2.460000:1.024734:1404.000000:1279.000000:1.024734:1404.000000:1279.000000`

**HE02, 2013-01-31T08:00:00.000Z**: a reading above 12,050 cfs (lag held); capped; rho above 2; the run variant differs.
- Inputs: `K` 377672; `t` 1359619200000.0; `L` 22200.0; `a` 1.0; `u` 37501.1604318; `P` 26640; `tempC` blank.
- Lag: `Qc` 12050.0; `ln(Qc)` 9.39681993892; exponent `5.268869 + (-0.352907) * ln(Qc)` 1.95266546582; `lagE` 7.04744729765 hours.
- S1: tau = 1359602962681.426; lo0 = hour 2013-01-31T03; stages 8.03 and 8.78; w = (tau - cLo) / 3600000.0 = 0.114633729519; S1 = 8.11597529714.
- S2: tau = 1359590229189.729; lo0 = hour 2013-01-30T23; stages 5.86 and 6.17; w = (tau - cLo) / 3600000.0 = 0.577552702365; S2 = 6.03904133773.
- `k` 2.46; `S1 / S2` 1.34391782458; `rho` 2.06917335188. `L * rho` 45935.6484117, so `YE` 45936. `1.2 * L` 26640; `(1.2 * L) * max(1.0, rho)` 55122.778094; `min(u, .)` 37501.1604318, so `CEF` 37501.
- Run variant: `Qc` 20000.0; `lagE` 5.89355227329; S1 8.6698449088; S2 6.55035281789; `rho_run` 1.99295147372; `YE_run` 44244; `CEF_run` 37501.
- Expected (`HE02`): `7.047447:8.115975:6.039041:2.460000:2.069173:45936.000000:37501.000000:1.992951:44244.000000:37501.000000`

**HE03, 2021-11-14T05:00:00.000Z**: a cold hour (temperature exactly 10.0, so the cold law); capped; rho above 1.
- Inputs: `K` 454685; `t` 1636866000000.0; `L` 6020.0; `a` 1.0; `u` 8032.05683464; `P` 7224; `tempC` 10.0.
- Lag: `Qc` 6020.0; `ln(Qc)` 8.7028425383; exponent `5.268869 + (-0.352907) * ln(Qc)` 2.19757494834; `lagE` 9.00315389147 hours.
- S1: tau = 1636845256733.434; lo0 = hour 2021-11-13T22; stages 4.87 and 4.97; w = (tau - cLo) / 3600000.0 = 0.862981509467; S1 = 4.95629815095.
- S2: tau = 1636829988645.991; lo0 = hour 2021-11-13T18; stages 4.5 and 4.55; w = (tau - cLo) / 3600000.0 = 0.621846108534; S2 = 4.53109230543.
- `k` 2.36; `S1 / S2` 1.09384179727; `rho` 1.23575578983. `L * rho` 7439.24985477, so `YE` 7439. `1.2 * L` 7224; `(1.2 * L) * max(1.0, rho)` 8927.09982572; `min(u, .)` 8032.05683464, so `CEF` 8032.
- Run variant: the same as the main variant (`L` is not above 12050.0).
- Expected (`HE03`): `9.003154:4.956298:4.531092:2.360000:1.235756:7439.000000:8032.000000:1.235756:7439.000000:8032.000000`

**HE04, 2013-11-12T14:00:00.000Z**: a fallback hour: S1 cannot be read.
- Inputs: `K` 384518; `t` 1384264800000.0; `L` 2500.0; `a` 1.0; `u` 2275.34850061; `P` 2275; `tempC` blank.
- Lag: `Qc` 2500.0; `ln(Qc)` 7.82404601086; exponent `5.268869 + (-0.352907) * ln(Qc)` 2.50770839445; `lagE` 12.2767642992 hours.
- S1: tau = 1384236514335.055; lo0 = hour 2013-11-12T05; neither neighbour is in the map (both hourly values blank); S1 is missing.
- S2: tau = 1384217003648.523; lo0 = hour 2013-11-12T00; stages 3.3 and 3.3; w = (tau - cLo) / 3600000.0 = 0.348235700819; S2 = 3.3.
- Fallback (a stage cannot be read): `rho` 1.0, `k` 2.46 (not used). `YE` = rnd(2500) = 2500 (= `Y0`). `CEF` = rnd(min(2275.34850061, 3000)) = 2275 (= `P`).
- Run variant: the same as the main variant (`L` is not above 12050.0).
- Expected (`HE04`): `12.276764::3.300000:2.460000:1.000000:2500.000000:2275.000000:1.000000:2500.000000:2275.000000`

**HE05, 2013-11-13T19:00:00.000Z**: an hour with one Edwards Ferry neighbour missing (S2 is read from its other neighbour).
- Inputs: `K` 384547; `t` 1384369200000.0; `L` 2300.0; `a` 1.0; `u` 2229.90890856; `P` 2230; `tempC` blank.
- Lag: `Qc` 2300.0; `ln(Qc)` 7.74066440192; exponent `5.268869 + (-0.352907) * ln(Qc)` 2.53713434791; `lagE` 12.643387458 hours.
- S1: tau = 1384340069635.297; lo0 = hour 2013-11-13T10; stages 3.26 and 3.26; w = (tau - cLo) / 3600000.0 = 0.533232026842; S1 = 3.26.
- S2: tau = 1384320083805.151; lo0 = hour 2013-11-13T04; the stage at lo0 is missing and the next hour is 3.23; cHi - tau = 66194.848877 <= 3600000.0, so S2 = 3.23.
- `k` 2.46; `S1 / S2` 1.0092879257; `rho` 1.02300343326. `L * rho` 2352.9078965, so `YE` 2353. `1.2 * L` 2760; `(1.2 * L) * max(1.0, rho)` 2823.4894758; `min(u, .)` 2229.90890856, so `CEF` 2230.
- Run variant: the same as the main variant (`L` is not above 12050.0).
- Expected (`HE05`): `12.643387:3.260000:3.230000:2.460000:1.023003:2353.000000:2230.000000:1.023003:2353.000000:2230.000000`

**HE06, 2014-05-17T19:00:00.000Z**: a fallback hour by range: S1 is above 20.0 ft.
- Inputs: `K` 388987; `t` 1400353200000.0; `L` 152000.0; `a` 1.0; `u` 144169.840449; `P` 144170; `tempC` blank.
- Lag: `Qc` 12050.0; `ln(Qc)` 9.39681993892; exponent `5.268869 + (-0.352907) * ln(Qc)` 1.95266546582; `lagE` 7.04744729765 hours.
- S1: tau = 1400336962681.426; lo0 = hour 2014-05-17T14; stages 19.99 and 20.2; w = (tau - cLo) / 3600000.0 = 0.114633729519; S1 = 20.0140730832.
- S2: tau = 1400324229189.729; lo0 = hour 2014-05-17T10; stages 19.02 and 19.29; w = (tau - cLo) / 3600000.0 = 0.577552702365; S2 = 19.1759392296.
- Fallback (a stage is outside 2.5 to 20.0): `rho` 1.0, `k` 2.46 (not used). `YE` = rnd(152000) = 152000 (= `Y0`). `CEF` = rnd(min(144169.840449, 182400)) = 144170 (= `P`).
- Run variant: `Qc` 20000.0; `lagE` 5.89355227329; S1 20.1691565745; S2 19.4801764089; fallback, `rho_run` 1.0; `YE_run` 152000; `CEF_run` 144170.
- Expected (`HE06`): `7.047447:20.014073:19.175939:2.460000:1.000000:152000.000000:144170.000000:1.000000:152000.000000:144170.000000`

**HE07, 2013-06-11T20:00:00.000Z**: falling water: rho below 1 (CEF equals P, YE is below Y0).
- Inputs: `K` 380828; `t` 1370980800000.0; `L` 23250.0; `a` 1.0; `u` 15423.60295; `P` 15424; `tempC` blank.
- Lag: `Qc` 12050.0; `ln(Qc)` 9.39681993892; exponent `5.268869 + (-0.352907) * ln(Qc)` 1.95266546582; `lagE` 7.04744729765 hours.
- S1: tau = 1370964562681.426; lo0 = hour 2013-06-11T15; stages 7.3 and 7.2; w = (tau - cLo) / 3600000.0 = 0.114633729519; S1 = 7.28853662705.
- S2: tau = 1370951829189.729; lo0 = hour 2013-06-11T11; stages 7.64 and 7.61; w = (tau - cLo) / 3600000.0 = 0.577552702365; S2 = 7.62267341893.
- `k` 2.46; `S1 / S2` 0.956165406345; `rho` 0.895594146788. `L * rho` 20822.5639128, so `YE` 20823. `1.2 * L` 27900; `(1.2 * L) * max(1.0, rho)` 27900; `min(u, .)` 15423.60295, so `CEF` 15424.
- Run variant: `Qc` 20000.0; `lagE` 5.89355227329; S1 7.21468734549; S2 7.55148418186; `rho_run` 0.893831360133; `YE_run` 20782; `CEF_run` 15424.
- Expected (`HE07`): `7.047447:7.288537:7.622673:2.460000:0.895594:20823.000000:15424.000000:0.893831:20782.000000:15424.000000`

**HE08, 2022-01-16T17:00:00.000Z**: a known temperature of 0.0 (cold law).
- Inputs: `K` 456209; `t` 1642352400000.0; `L` 7380.0; `a` 1.0; `u` 7074.60540149; `P` 7075; `tempC` 0.0.
- Lag: `Qc` 7380.0; `ln(Qc)` 8.90652891759; exponent `5.268869 + (-0.352907) * ln(Qc)` 2.12569259928; `lagE` 8.37869855956 hours.
- S1: tau = 1642333095478.519; lo0 = hour 2022-01-16T11; stages 4.98 and 4.96; w = (tau - cLo) / 3600000.0 = 0.262632921889; S1 = 4.97474734156.
- S2: tau = 1642318636685.186; lo0 = hour 2022-01-16T07; stages 5.02 and 5.01; w = (tau - cLo) / 3600000.0 = 0.24630144043; S2 = 5.0175369856.
- `k` 2.36; `S1 / S2` 0.991471982338; `rho` 0.979990471141. `L * rho` 7232.32967702, so `YE` 7232. `1.2 * L` 8856; `(1.2 * L) * max(1.0, rho)` 8856; `min(u, .)` 7074.60540149, so `CEF` 7075.
- Run variant: the same as the main variant (`L` is not above 12050.0).
- Expected (`HE08`): `8.378699:4.974747:5.017537:2.360000:0.979990:7232.000000:7075.000000:0.979990:7232.000000:7075.000000`

**HE09, 2018-06-11T15:00:00.000Z**: a reading two hours old (a = 2.0); capped; rho above 1; the run variant differs.
- Inputs: `K` 424647; `t` 1528729200000.0; `L` 20900.0; `a` 2.0; `u` 25398.6892088; `P` 25080; `tempC` blank.
- Lag: `Qc` 12050.0; `ln(Qc)` 9.39681993892; exponent `5.268869 + (-0.352907) * ln(Qc)` 1.95266546582; `lagE` 7.04744729765 hours.
- S1: tau = 1528712962681.426; lo0 = hour 2018-06-11T10; stages 7.79 and 7.9; w = (tau - cLo) / 3600000.0 = 0.114633729519; S1 = 7.80260971025.
- S2: tau = 1528696629189.729; lo0 = hour 2018-06-11T05; stages 7.46 and 7.48; w = (tau - cLo) / 3600000.0 = 0.577552702365; S2 = 7.47155105405.
- `k` 2.46; `S1 / S2` 1.0443092276; `rho` 1.11255022036. `L * rho` 23252.2996056, so `YE` 23252. `1.2 * L` 25080; `(1.2 * L) * max(1.0, rho)` 27902.7595267; `min(u, .)` 25398.6892088, so `CEF` 25399.
- Run variant: `Qc` 20000.0; `lagE` 5.89355227329; S1 7.88384391996; S2 7.49462895453; `rho_run` 1.13263554743; `YE_run` 23672; `CEF_run` 25399.
- Expected (`HE09`): `7.047447:7.802610:7.471551:2.460000:1.112550:23252.000000:25399.000000:1.132636:23672.000000:25399.000000`

**HE10, 2020-01-25T16:00:00.000Z**: a capped hour with rho above 1 on which CEF is above P; the run variant differs.
- Inputs: `K` 438880; `t` 1579968000000.0; `L` 13400.0; `a` 1.0; `u` 16203.5035233; `P` 16080; `tempC` blank.
- Lag: `Qc` 12050.0; `ln(Qc)` 9.39681993892; exponent `5.268869 + (-0.352907) * ln(Qc)` 1.95266546582; `lagE` 7.04744729765 hours.
- S1: tau = 1579951762681.426; lo0 = hour 2020-01-25T11; stages 5.45 and 5.7; w = (tau - cLo) / 3600000.0 = 0.114633729519; S1 = 5.47865843238.
- S2: tau = 1579939029189.729; lo0 = hour 2020-01-25T07; stages 4.99 and 5.02; w = (tau - cLo) / 3600000.0 = 0.577552702365; S2 = 5.00732658107.
- `k` 2.46; `S1 / S2` 1.09412844233; `rho` 1.24769385831. `L * rho` 16719.0977014, so `YE` 16719. `1.2 * L` 16080; `(1.2 * L) * max(1.0, rho)` 20062.9172417; `min(u, .)` 16203.5035233, so `CEF` 16204.
- Run variant: `Qc` 13400.0; `lagE` 6.78823016815; S1 5.5201331731; S2 5.01510309496; `rho_run` 1.26621495161; `YE_run` 16967; `CEF_run` 16204.
- Expected (`HE10`): `7.047447:5.478658:5.007327:2.460000:1.247694:16719.000000:16204.000000:1.266215:16967.000000:16204.000000`

**HE11, 2023-09-01T06:00:00.000Z**: a reading below 1,400 cfs (609) in warm water (24.9 C, default law).
- Inputs: `K` 470430; `t` 1693548000000.0; `L` 609.0; `a` 1.0; `u` 693.385439534; `P` 693; `tempC` 24.9.
- Lag: `Qc` 1400.0; `ln(Qc)` 7.2442275156; exponent `5.268869 + (-0.352907) * ln(Qc)` 2.71233040015; `lagE` 15.0643405828 hours.
- S1: tau = 1693513291759.297; lo0 = hour 2023-08-31T19; stages 3.67 and 3.69; w = (tau - cLo) / 3600000.0 = 0.983822027045; S1 = 3.68967644054.
- S2: tau = 1693490168373.902; lo0 = hour 2023-08-31T13; stages 3.58 and 3.59; w = (tau - cLo) / 3600000.0 = 0.56065941725; S2 = 3.58560659417.
- `k` 2.46; `S1 / S2` 1.02902433483; `rho` 1.07291937361. `L * rho` 653.407898529, so `YE` 653. `1.2 * L` 730.8; `(1.2 * L) * max(1.0, rho)` 784.089478235; `min(u, .)` 693.385439534, so `CEF` 693.
- Run variant: the same as the main variant (`L` is not above 12050.0).
- Expected (`HE11`): `15.064341:3.689676:3.585607:2.460000:1.072919:653.000000:693.000000:1.072919:653.000000:693.000000`


### 9.6 Four identities that stop the run (`X01` to `X04`) (new in 1.1; `X04` in 1.2) [PLAN 8]
Computed over **all base rows** (4.1, the 120,783 estimate hours of the periods design and test, 60,663 and 60,120; no yardstick is needed) with `P`, `Y0`, `YE`, `CEF`, `YE_run`, `CEF_run`, `u`, `L`, `rho` and `rho_run` of the hour. Each check counts violations; `expected` is `0`:
- `X01_cef_eq_p_outside_g15`: hours that are NOT (`u > 1.2 * L` and `rho > 1.0`) and on which `CEF != P`.
- `X02_ye_eq_y0_on_fallback`: fallback hours (3.9) on which `YE != Y0`.
- `X03_cef_not_below_p`: hours on which `CEF < P`.
- `X04_run_equals_main_low`: hours with `L <= 12050.0` on which `YE_run != YE` or `CEF_run != CEF` (`lagE_run` and `lagE` are the same function there).
An analyst whose identity fails stops and reports; he does not adjust.

## 10. Checks (`checks.csv`) and the order of work

Columns `id,description,expected,got,result`. `result` is one letter: `P` pass, `F` fail (stops the run), `I` information (never stops; its `expected` is blank). `description` is the id itself, character for character; no other text is written in that column. For a check that counts violations `expected` is `0` and `got` the count; for a check of numbers `expected` and `got` are the values joined by `:`; for the sha rows `<sha256>:<bytes>`. 554 rows after a complete run (version 1.0: 294), in the order of the table (after a stop, `checks.csv` holds every row computed so far, in the order of the table; rows not computed are absent):

| Id | Test (violations unless said) | Expected |
|---|---|---|
| `U01_round` to `U43_R6_candidate` | the unit tests of section 12, one row each; `got` the number of failed toy cases | 0 |
| `S01_sha_shadow_OLD`, `S02_sha_shadow_NEW`, `S03_sha_hourly`, `S04_sha_drh`, `S05_sha_units`, `S06_sha_events`, `S07_sha_boot`, `S08_sha_b5` | SHA-256 and bytes of the files of 2.1, in table order | the table of 2.1 |
| `S09_rows` | data rows of OLD and NEW; `got` `<OLD>:<NEW>` | `130987:130987` |
| `S10_fields` | every data row of OLD has exactly 87 fields and every row of NEW exactly 89 | 0 |
| `S11_header_grid` | each name of 2.2 occurs exactly once in its header; the NEW header equals the OLD header followed by `,clockQ,clockHrs`; `predTs` of every row has the form `dddd-dd-ddTdd:00:00.000Z` and `K` is the previous row's plus 1, first row 367421, last row 498407, in both files | 0 |
| `S12_other_rows` | `hourly` 130,416 data lines of 12 fields, timestamps of the form `dddd-dd-dd dd:00`, strictly increasing, every non-blank `lf_discharge` a number above 0; `drh` 130,987 lines of 2 fields; `units` 225 lines with the header of 2.1 and kinds event 53, small 33, bump 86, recession 53; `events` 87 lines of 47 fields; `boot` 10,000 lines of 100 fields; `b5` 774 lines of 15 fields | 0 |
| `S13_ef_column` | the name `ef_stage` occurs exactly once in the header of `hourly` and is column 3; every non-blank `ef_stage` value parses as a number above 0 (one violation per value that does not) | 0 |
| `S14_temp_column` | every non-blank `tempC` of `shadow_OLD` parses as a number (one violation per value that does not) | 0 |
| `B01_inputs_wellformed` | on every estimate hour of OLD: `predictedCFS`, `rawUnc`, `corrUsed`, `lfCap` non-blank, `lfCap > 0`, `predictedCFS > 0`, `flowState` one of `rising`, `steady`, `falling` (one violation per hour) | 0 |
| `B02_same_hours` | `predTs` of NEW equals that of OLD on every row, and OLD and NEW have an estimate at exactly the same hours | 0 |
| `B03_shown_recomputed` | on every estimate hour of OLD, `rnd(min(u, 1.2 * L))` differs from `predictedCFS` (number equality) | 0 |
| `B04_clock_equal` | on every estimate hour, `clockQ` of NEW differs from `lfCap` of OLD (number equality; the plan takes the clock from `lfCap` of OLD) | 0 |
| `B05_rises` | selected large rises design:test, creek-heavy units, of them design:test, then hours lying in two limbs of selected rises; `got` `8:13:17:3:14:0`; the creek-heavy ids must be exactly those of 5.3 (otherwise `got` is `ids_differ`) | `8:13:17:3:14:0` |
| `B06_creek_split` | creek-light units, of them `pre2020`:`from2020`, then units with status `short_data` on the central floor row of `b5` (5.3); `got` `61:27:34:8`; the ids with status `short_data` must be exactly `E6, E11, E13, E14, E50, S15, S27, S82` (otherwise `got` is `ids_differ`) | `61:27:34:8` |
| `G001_...` to `G135_...` | the 135 counts `n` of `groups.csv` (11.3) against the tables of 5.6, in the row order of `groups.csv`; id `G<nnn>_<period>_<group>_<clock>` (for example `G001_design_all_central`); `got` the count, `expected` the table's | 5.6 |
| `GE001_...` to `GE081_...` | the 81 counts `n` of the rows of `groups_ef.csv` (11.4) whose group is one of G15 to G22 (G17 per clock and yardstick), against the tables of 5.8, in the row order of that file; id `GE<nnn>_<period>_<group>_<clock>` (for G17 `GE<nnn>_<period>_cap_failed_<clock>_<yardstick>`); `got` the count | 5.8 |
| `AC01_...` to `AC09_...` | the nine rows of the scopes `creek_split_central`, `creek_split_long`, `creek_split_short` of `row_accounting.csv` (11.2); id `AC<nn>_<scope>_<condition>`, with `<condition>` the name of the step in 11.2 (`rl_rises`, `creek_heavy`, `no_usable_volume`); for example `AC01_creek_split_central_rl_rises`, `AC09_creek_split_short_no_usable_volume`; `got` and `expected` are `rows_in:rows_dropped:rows_left` | 5.8 |
| `FB01_...` to `FB69_...` | the 69 counts `n_fallback` of `groups_ef.csv` named in 5.8, in the order given there; id `FB<nn>_<group>_<period>_<clock>`; `got` the count | 5.8 |
| `RH01_...` to `RH09_...` | `n_rho15:n_rho2` of group `all` of `groups_ef.csv`, in the order clock (`central`, `long`, `short`), then period; id `RH<nn>_<clock>_<period>` | 5.8 |
| `IC01_...` to `IC06_...` | `n_ice` of groups G15 and G16 at the central clock, in the order G15 (design, test, test_cut), then G16; id `IC<nn>_<group>_<period>_central` | 5.8 |
| `BD01_...` to `BD32_...` | the 32 central-clock counts of the table of section 7 (`bands.csv` column `n`), in the order split (`rising`, `not_rising`), period, band; id `BD<nn>_<split>_<period>_<band>` | section 7 |
| `RB01_...` to `RB36_...` | the 36 counts `n` of `bands_ef.csv` (7.1), in the row order of the file; id `RB<nn>_<period>_<clock>_<band>` | 7.1 |
| `CA01_...` to `CA36_...` | check (a), 9.1; id `CA<nn>_<group>_<period>_<number>_<clock>` | 9.1 |
| `CB01_...` to `CB36_...` | check (b), 9.2; id `CB<nn>_<group>_<period>_<number>_<clock>` | 9.2 |
| `CC01_...` to `CC07_...` | check (c), 9.3, the seven per-hour rows; id `CC<nn>_<clock>_<predTs>` | 9.3 |
| `D01_hours`, `D02_above_cap`, `D03_above_c3`, `D04_looser`, `D05_looser_above_12L` | check (d), 9.4, the five counts of the first look; `got` the count | `124456`, `1833`, `1127`, `39416`, `1297` |
| `HE01_...` to `HE11_...` | check (e), 9.5; id `HE<nn>_<hour>` with the hour as `YYYY-MM-DDTHH` (for example `HE01_2013-10-07T10`); `got` the check string `lagE:S1:S2:k:rho:YE:CEF:rho_run:YE_run:CEF_run` formed by the analyst's program, `expected` the writer's (9.5) | 9.5 |
| `X01_cef_eq_p_outside_g15`, `X02_ye_eq_y0_on_fallback`, `X03_cef_not_below_p`, `X04_run_equals_main_low` | the identities of 9.6 (violations) | 0 |
| `M01_u_round_near` | information: base rows with `abs((u + 0.5) - floor((u + 0.5) + 0.5)) < 1e-9` (0 included); `got` the count (the writer's count is 0) | blank |
| `M02_cap_near` | information: pairs (base row, `k`), `k` in `1.10, 1.2, 1.25, 1.3, 1.4`, with `abs(u - k * L) < 1e-6` (the writer's count is 0) | blank |
| `M03_band_edge_near` | information: pairs (base row, edge of section 7) with `abs(r - edge) < 1e-9` (the writer's count is 0) | blank |
| `M04_lfrise_margin` | information: base rows with `Row(6)` present and non-blank and `abs(L - 1.10 * lfCap(Row(6))) < 1e-9 * max(1.0, L)` (the writer's count is 24; this is the trap of the product rule, 3.7) | blank |
| `M05_ye_round_near` | information: base rows with `rho != 1.0` (also counted for `rho_run`) and `abs((L * rho + 0.5) - floor((L * rho + 0.5) + 0.5)) < 1e-9`; pairs counted once per variant; `got` the count (the writer's count is 0; hours with `rho` exactly 1.0 are not counted, because the product is then exact) | blank |
| `M06_cef_round_near` | information: pairs (base row, variant `rho` or `rho_run`) with `m = min(u, (1.2 * L) * max(1.0, rho))` and `abs((m + 0.5) - floor((m + 0.5) + 0.5)) < 1e-9`; `got` the count (the writer's count is 0) | blank |
| `M07_rho_edge_near` | information: pairs (valid base row, variant) with `abs(rho - edge) < 1e-9` for `edge` in `1.05, 1.10, 1.20, 1.5, 2.0` (the edge `1.0` is not counted: a valid `rho` of exactly 1.0 is common, see I05); `got` the count (the writer's count is 0) | blank |
| `M08_cap_ef_near_u` | information: pairs (base row, variant) with `abs(u - (1.2 * L) * max(1.0, rho)) < 1e-6`; `got` the count (the writer's count is 0) | blank |
| `M09_yardstick_cap_near` | information: triples (hour of a set of 5.2 including the old-reading hours, clock, yardstick) with `abs(T - 1.2 * L) < 1e-9 * max(1.0, L)`; `got` the count (the writer's count is 0) | blank |
| `I01_old_readings_total` | information: base rows with `age_lf_h > 2.0` and base rows with `age_lf_h` exactly 2.0, before any other step; `got` `<first>:<second>` (the writer's counts are `871:713`) | blank |
| `I02_ef_stage_range` | information: non-blank `ef_stage` values of `hourly`, of them below 2.5, of them above 20.0; `got` `<n>:<below>:<above>` (the writer's counts are `127773:11:105`) | blank |
| `I03_tempC_known` | information: non-blank `tempC` rows of `shadow_OLD`, of them at or below 10.0, of them at or below 0.0; `got` `<n>:<cold>:<zero_or_below>` (the writer's counts are `48288:15114:1109`) | blank |
| `I04_fallback_base` | information: fallback base rows (3.9), design:test; `got` `<design>:<test>` (the writer's counts are `600:2262`) | blank |
| `I05_fallback_reasons` | information over all base rows: fallback hours with a stage that cannot be read (age present), with a stage outside 2.5 to 20.0 ft (both readable), with a blank age, then valid hours with `rho` exactly 1.0 in design and in test; `got` `<unreadable>:<out_of_range>:<age_blank>:<exact1_design>:<exact1_test>` (the writer's counts are `2713:149:0:2141:2537`) | blank |
| `I07_g15_cef_eq_p` | information: base rows with `u > 1.2 * L`, `rho > 1.0` and `CEF == P`; `got` the count (the reviewer's count is 6). The id `I06` of version 1.1 is not used | blank |

(`CA`, `CB` ids: `<group>` is `all`, `lf_rising`, `rl_large` or `rl_rises`; `<number>` is `P`, `N`, `Y0`, `Y1`; the nn runs in the order of the target tables. The `<group>` of the new ids is the id of 5.4 and 5.7, the `<period>`, `<clock>`, `<band>` the ids of the sections that define the file.) Any `F` stops (write `checks.csv` only). The counts of the table add up: U 43, S 14, B 6, G 135, GE 81, AC 9, FB 69, RH 9, IC 6, BD 32, RB 36, CA 36, CB 36, CC 7, D 5, HE 11, X 4, M 9, I 6 (I01 to I05 and I07): 554 rows.

**Order of work:** (1) unit tests U; (2) the file checks S01 to S08, then read the files, then S09 to S14; (3) B01 to B06; (4) check (d), the rows D01 to D05 (they need only `hourly`); (5) `rho` and the numbers `YE`, `CEF`, `YE_run`, `CEF_run` for every base row, then the rows HE01 to HE11 and the identities X01 to X04; (6) build the sets, groups and accounting, then the G rows, the GE rows, the AC rows, and the counts FB, RH, IC; (7) compute the band counts and the BD rows and the RB rows; (8) the three stopping checks CA, CB, CC; (9) only then the tables of section 11 (`cells`, `years`, `paired`, `bands`, `readings`, `groups`, `row_accounting`, `groups_ef`, `cells_ef`, `years_ef`, `paired_ef`, `bands_ef`, `cap_failed`, `readings_ef`); (10) the information rows M and I; (11) write `checks.csv` last in a complete run. If any `F` occurs at step (1) to (8), write `checks.csv` only and exit non-zero.

## 11. Output files, formats, order

Conventions: 3.7 (UTF-8, `\n`, `%.6f`, no `-0.000000`, integers plain, missing is the empty field, no timestamps or paths inside any file). Fifteen files, identical names in `py/` and `r/`, in this order (the files 1 to 7 and the last are those of version 1.0 with the changes named; the files 8 to 14 are new in 1.1):

1. `row_accounting.csv` (11.2): `scope,step,condition,rows_in,rows_dropped,rows_left`; 69 rows (60 + 9 of the creek split).
2. `groups.csv` (11.3): `period,group,clock,n`; 135 rows.
3. `cells.csv` (6.1): `period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,low10,high10,off10,low25,high25,off25`; 2,772 rows.
4. `years.csv` (6.2): `year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15`; 13,860 rows.
5. `paired.csv` (6.3): `period,group,clock,yardstick,number,n,d_mae,mae_lo,mae_hi,d_off,off_lo,off_hi,n_valid,n_skipped`; 1,728 rows.
6. `bands.csv` (7): `split,period,clock,band,n,r_median,h,y1_mean,y1_median,y1_share_gt12,y2_mean,y2_median,y2_share_gt12`; 96 rows.
7. `readings.csv` (8): `reading,subject,detail,value`; 296 rows.
8. `groups_ef.csv` (11.4): `period,group,clock,yardstick,n,n_fallback,n_rho15,n_rho2,n_ice`; 207 rows.
9. `cells_ef.csv` (6.5): `period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,low10,high10,off10,low25,high25,off25`; 1,332 rows.
10. `years_ef.csv` (6.6): `year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15`; 4,680 rows.
11. `paired_ef.csv` (6.7): `period,group,clock,yardstick,pair,n,d_mae,mae_lo,mae_hi,d_off,off_lo,off_hi,n_valid,n_skipped`; 1,008 rows.
12. `bands_ef.csv` (7.1): `period,clock,band,n,u_over_l_median,y1_median,y1_share_gt12,y2_median,y2_share_gt12`; 36 rows.
13. `cap_failed.csv` (6.8): `period,clock,yardstick,n,n_in_g15,share_in_g15,n_cef_below,share_cef_below`; 18 rows.
14. `readings_ef.csv` (8.6, 8.8, 8.9): `reading,subject,detail,value`; 254 rows.
15. `checks.csv` (10): `id,description,expected,got,result`; 554 rows after a complete run.

Integer columns: `year`, `step`, `rows_in`, `rows_dropped`, `rows_left`, `n`, `n_valid`, `n_skipped`, `n_fallback`, `n_rho15`, `n_rho2`, `n_ice`, `n_in_g15`, `n_cef_below`, and the values of the `readings.csv` and `readings_ef.csv` rows that are counts or 0/1 flags (`n_real`, `n_plac`, `judged`, `cond_a`, `cond_b`, `cell` of R4, `n_g15`, `n_p_high`, `n_through`, `n_rescue` and `k_of_3`). Everything else numeric is `%.6f`. The `value` of a count or flag row of `readings.csv` and `readings_ef.csv` is an integer, of a statistic row `%.6f`, of a label or class row the text.

### 11.1 Row order
Never a sort. Every order is the fixed list written in the section that defines the file: periods `design, test, test_cut`; groups G01 to G14 (and `lf_rising_placebo` last, `groups.csv` only); clocks `central, long, short`; yardsticks `y1, y2`; numbers `P, N, Y0, Y1, P_NEW, C125, F0, C110, C130, C140, F1` (the new numbers follow them: `YE, CEF, YE_run, CEF_run`). The new files use the group order G01 to G16, G17 where it appears, G18 to G22 (5.7) and the number lists and pair lists of 6.5 to 6.7 (pair innermost; on G15 and G16 the six pairs of 6.7 in that order). Rows of an empty set are still written.

### 11.2 `row_accounting.csv`
Per scope, in the order `central`, `long`, `short`, `placebo_central`, `placebo_long`, `placebo_short`, the ten steps of 5.2 in order (step 0 to 9; `condition` is the name of the table of 5.2, with `creek_placebo_missing` and `y2_placebo_not_positive` in place of steps 5 and 6 in the placebo scopes); step 0 has `rows_dropped` 0 and `rows_in = rows_left = 130987`; `rows_in` of step `k` is `rows_left` of step `k-1`. The `rows_left` of step 9 is the reading set. 6 x 10 = 60 rows. The expected counts are in 5.6.

**The creek split (new in 1.1; plan section 23, point 5 (c)).** Then three further scopes in the order `creek_split_central`, `creek_split_long`, `creek_split_short`, each of three steps (step 0 to 2) on the hours of the reading set of that clock in the periods design and test together: step 0 `rl_rises` (`rows_dropped` 0; `rows_in = rows_left` = the hours of G04); step 1 `creek_heavy` (`rows_dropped` = the hours of G06; `rows_left = rows_in - rows_dropped`); step 2 `no_usable_volume` (`rows_dropped` = the hours of G04 that are in neither G06 nor G07, that is the limbs of the rises without a usable volume; `rows_left` = the hours of G07). 3 x 3 = 9 rows; 69 rows in all. The expected counts are in 5.8 (checks AC).

### 11.3 `groups.csv`
For each period (`design`, `test`, `test_cut`), each group G01 to G14 and then `lf_rising_placebo`, each clock: `n` = hours of the group in that period at that clock (5.4, 5.6). Order: period, group, clock. 3 x 15 x 3 = 135 rows. Rows G001 to G135 of the checks are these rows in this order. (For G14 `old_readings` the hours are the old-reading hours of the set; `lf_rising_placebo` is defined in 5.2. In 1.1 the values of the rows of G07 `creek_rest` are the new counts of 5.6; the other rows and the order are unchanged.)

### 11.4 `groups_ef.csv` (new in 1.1)
Columns `period,group,clock,yardstick,n,n_fallback,n_rho15,n_rho2,n_ice`. For each period (`design`, `test`, `test_cut`), each group G01 to G22 in order (the ids of 5.4 and 5.7; the placebo group is not in this file), each clock, and for G17 each yardstick:
- `n`: the hours of the group in that period at that clock (G14: the old-reading hours of the set; G17: the hours of 6.8 for the yardstick of the row; G01 to G14 repeat the `n` of `groups.csv`);
- `n_fallback`, `n_rho15`, `n_rho2`: of those hours, the fallback hours (3.9), the hours with `rho > 1.5` and the hours with `rho > 2.0` (all blank on the G17 rows);
- `n_ice`: for G15 and G16 only, the hours with `ice(hour)` true (3.8); blank for every other group;
- `yardstick`: blank except on the G17 rows, where it is `y1` or `y2`.
Order: period, group, clock, yardstick (for G17: for each clock, `y1` then `y2`). Rows: 3 periods x (21 groups x 3 clocks + 6) = 207. The checks GE, FB, RH, IC read this file.

### 11.5 The other new files (new in 1.1)
`cells_ef.csv` (6.5), `years_ef.csv` (6.6), `paired_ef.csv` (6.7), `bands_ef.csv` (7.1), `cap_failed.csv` (6.8) and `readings_ef.csv` (8.6, 8.8, 8.9) are defined where they arise; all follow the conventions of 3.7. Their blank values are the empty field. `readings_ef.csv` has 254 rows: R4 (CEF) 38, R6 67, R7 149.

## 12. Unit tests (checks `U01` to `U43`; any failed toy case stops the run)

Every toy value was computed in BOTH Python and R floating point by the writer before it was written down; the expected value is what the rule gives, also where a decimal literal would suggest otherwise (`1.10 * 100.0` is `110.00000000000001` in both languages; `1.10 * 1500.0` is `1650.0000000000002`; `1.10 * 1000.0` is `1100.0`; `0.05 * 100.0` is `5.0`). "(1e-9)" means within 1e-9 absolute; written strings are exact. U27 to U31 and U42 were computed in both languages as well (the lag, the stage readings, `rho`, `YE`, `CEF` and the first look's functions agree to the digits given); U32 to U41 and U43 are rules on integers, comparisons and labels. A `|` inside backticks in the table below is a character of the value (as in `y2|design|central`), not a column separator.

| Id | Function | Toy cases and expected values |
|---|---|---|
| U01_round | `rnd(v)` | `0.5 -> 1`, `2.4 -> 2`, `2.5 -> 3`, `-0.5 -> 0`, `-1.5 -> -1`, `8.49 -> 8`, `8.5 -> 9` |
| U02_key | `K` | `K(2020-01-01T00) = 438288`, `K(2012-12-01T00) = 376200`, `K(2019-12-31T23) = 438287`, `K(2026-11-09T23) = 498407`, `K(1970-01-01T00) = 0` |
| U03_time | epoch ms and rise-list time | epoch ms of `"2012-01-01 00:00"` is `1325376000000`; of `"1970-01-01 00:30"` is `1800000`; of `"2013-06-01T05:49:00.000Z"` is `1370065740000` and equals that of `"2013-06-01 05:49"`; of `"2020-06-01T05:00:00.000Z"` is `1590987600000`; the rise-list form `"2015-06-20 12:00"` converts to `"2015-06-20T12:00:00.000Z"` with key `398556` |
| U04_median_percentile | 3.2 | percentile on `x = 1, 2, ..., 10000`: `p = 0.025` gives `250.975`, `0.975` gives `9750.025` (1e-9); median of `1, 2, 3, 4` is `2.5`; median of `3, 1, 2` is `2`; the even median of `1.25, 1.35` is `1.3` (1e-12) and of `1.1, 1.2` is `1.15` (1e-12); median of one value `7.0` is `7.0` |
| U05_mic | `mic` | `mic("0.500000") = 500000`, `mic("-0.020000") = -20000`, `mic("10.000000") = 10000000`, `mic("-1.000000") = -1000000`; the written form of `-0.0000001` is `0.000000` with `mic = 0`; a written `-0.000000` has `mic = 0` |
| U06_reading_H | `H(map, tau)`, 3.5 | map `{0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}`: `H(2250000) = 1250`; `H(1350000) = 1000`; `H(3150000) = 1500`; `H(1349999) = 1000`; `H(5400000) = 2000` (hi missing, `tau - cLo = 450000`); `H(8551000) = 4000` (lo missing, `cHi - tau = 3599000`); `H(19350005)` missing (neither neighbour within an hour); `H(2250000.5) = 1250.000138888889` (1e-9). Range: 500.0 in, 499.9 out, 500000.0 in, 500000.1 out |
| U07_clock | 3.6 | `clock0` for `Q = 1000` and `1400`: `5.676885120152289`; `3000`: `4.205951632159436`; `5000`: `3.440066128281308`; `10000`: `2.6188552085600927`; `20000` and `50000`: `1.9936833617872496` (each 1e-9); at `Q = 3000` the long end `1.23 * clock0` is `5.173320507556106` and the short end `0.30 * clock0` is `1.2617854896478307` (1e-9) |
| U08_yardstick2 | 4.2 | `LF = {0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}`, `DR = {0: 100.0, 3600000: 120.0, 7200000: 140.0, 10800000: 160.0}`. With `c = 2.0`, `tau = 13500000.0`: `T1 = 4000.0`; `xDR = 7724175.8241758235` (1e-6); `D = 135.4120879120879` (1e-9); `T2 = 3864.587912087912` (1e-9). With `c = 4.0`, `tau = 8551000.0`: `T1 = 4000.0`, `xDR = -3000648.351648353` (1e-6), `D` missing (step `creek_missing`). With `DR` constant `4000.0` and `c = 2.0`, `tau = 13500000.0`: `D = 4000.0`, `T2 = 0.0` (step `y2_not_positive`: not above zero, dropped). With `DR` constant `5000.0`: `T2 = -1000.0` (dropped) |
| U09_placebo | `Dp`, 4.2 | `DR = {0: 100.0, 3600000: 120.0}`, `xDR = 336.0 * 3600000.0 + 2250000.0 = 1211850000.0`: `Dp = DR(xDR - 336.0 * 3600000.0) = H(DR, 2250000.0) = 105.0`; with `xDR = 7724175.8241758235` and the map of U08 `Dp` is missing |
| U10_Y0_Y1 | `Y0`, `Y1` | `L = 1000`, `L3 = 910`, `a = 1.0`, `clock0 = 4.0`: `Y1 = rnd(1000 + 150) = 1150` (`g = (90 / 3.0) * 5.0 = 150`); `L3 = 1100`: `g < 0`, `Y1 = 1000`; `Row(3)` absent, or `L3` blank, or `a` blank: `Y1 = Y0 = 1000`; `L = 1000.4`: `Y0 = 1000`; `L = 1000.5`: `Y0 = 1001` |
| U11_numbers | the eleven numbers | Hour A: `L = 1500`, `rawUnc = 2600`, `corrUsed = 100` (`u = 2500`), `predictedCFS = 1800`, `L3 = 1400`, `a = 1.0`, `clock0 = 4.0`: `P 1800`, `N 2500`, `Y0 1500`, `Y1 1667` (`g = 166.66666666666669`), `C125 1875`, `F0 1800`, `C110 1650` (`1.10 * 1500.0 = 1650.0000000000002`, `min` is that, then `rnd`), `C130 1950`, `C140 2100`, `F1 1800`. Hour B: `L = 1500`, `rawUnc = 1500`, `corrUsed = 100` (`u = 1400`), `predictedCFS = 1400`, `L3 = 1300`, `a = 1.0`, `clock0 = 4.0`: `N 1400`, `Y0 1500`, `Y1 1833`, `C125 1400`, `F0 1500` (the lower limit binds), `C110 1400`, `C130 1400`, `C140 1400`, `F1 1833`. Hour C: `L = 1500`, `rawUnc = 1700.5`, `corrUsed = 0.0` (`u = 1700.5`), `predictedCFS = 1701`, `Row(3)` absent: `N 1701`, `Y0 1500`, `Y1 1500`, `C125 1701`, `F0 1701`, `C110 1650`, `C130 1701`, `C140 1701`, `F1 1701`. The capped test: Hour A is capped (`2500 > 1800.0`), Hour C is not (`1700.5 > 1800.0` false); `L = 1500`, `u = 1800` exactly is not capped |
| U12_error | `error`, lines | `((850 - 1000) / 1000) * 100.0` equals `-15` exactly (low15, off15); `((1150 - 1000) / 1000) * 100.0` equals `15` exactly (high15, off15); `((900 - 1000) / 1000) * 100.0` equals `-10` exactly (low10, not low15); `((1100 - 1000) / 1000) * 100.0` equals `10` exactly; `((750 - 1000) / 1000) * 100.0` equals `-25` exactly (low25); `((1250 - 1000) / 1000) * 100.0` equals `25` exactly (high25); `((910 - 1000) / 1000) * 100.0` equals `-9` exactly (within at every line) |
| U13_groups | G02, G08 to G13, age | G02: `L = 110.0`, `lfCap(Row(6)) = 100.0`: NOT rising (`110.0 >= 1.10 * 100.0` is false because `1.10 * 100.0 = 110.00000000000001`); `L = 111.0`: rising; `Row(6)` absent or blank: not rising. G12: `u = 110.0`, `L = 100.0`: not (`110.0 >= 110.00000000000001` false); `u = 110.5`: true; true only if the hour is also not G02. G13: the comparison `5.0 >= 0.05 * 100.0` is true (`0.05 * 100.0 = 5.0`); `4.999 >= 0.05 * 100.0` is false. G08: `L = 2999.0` with no window: true; `L = 3000.0`: false; `L = 2999.0` inside a window: false. G09 and G10: `L = 12000.0` is G09, `19999.0` is G09, `20000.0` is G10, `11999.9` is neither. Age: `age_lf_h = 2.0` stays in the reading set; `2.000001` goes to G14; blank is dropped at step 8. G11: `flowState = "rising"` and not G02 is true; `"steady"` false |
| U14_bands | band of `r = u / L` | `(u, L) -> band id`: `(800, 1000) -> lt_0.9`; `(900, 1000) -> 0.9_1.0` (`0.9` on the edge goes up); `(1080, 1200) -> 0.9_1.0`; `(1000, 1000) -> 1.0_1.1`; `(1099.9, 1000) -> 1.0_1.1`; `(1100, 1000) -> 1.1_1.2`; `(1199, 1000) -> 1.1_1.2`; `(1200, 1000) -> 1.2_1.3`; `(1320, 1100) -> 1.2_1.3`; `(1300, 1000) -> 1.3_1.5`; `(1500, 1000) -> 1.5_2.0`; `(1950.5, 1000) -> 1.5_2.0`; `(2000, 1000) -> ge_2.0` |
| U15_band_stats | section 7 | one row set, `L = 1000.0` on each hour, claims `r = 1.25, 1.35`: `r_median = 1.300000`, `h = 1.250000` (written); ratios from `T = 1300.0, 1400.0`: `mean = 1.350000`, `median = 1.350000`; ratios from `T = 1100.0, 1200.0`: `median = 1.150000`; `share_gt12` from `T = 1200.0, 1201.0` is `50.000000` (`1200.0 > 1.2 * 1000.0 = 1200.0` is false, `1201.0` is true); cell value: `(median written 1.350000, h 1.250000) -> at_or_above_h`; `(1.150000, 1.250000) -> below_h`; `(1.250000, 1.250000) -> at_or_above_h`; an empty row set `-> blank` |
| U16_interval_class | class of `(lo, hi)` | `("-0.300000", "-0.100000") -> below`; `("0.100000", "0.300000") -> above`; `("-0.100000", "0.200000") -> neither`; `("-0.200000", "0.000000") -> neither`; `("-0.200000", "-0.000000") -> neither`; `("0.000000", "0.200000") -> neither`; `("", "0.200000") -> blank`; `("0.000001", "0.200000") -> above`; `("-0.200000", "-0.000001") -> below` |
| U17_R1_label | 8.1 | six `y2` classes: `below` x6 -> `holds up`; `below` x5 and `neither` -> `unclear`; `below` x5 and `above` -> `does not hold up`; `below` x5 and `blank` -> `unclear`; `above`, `blank`, `below` x4 -> `does not hold up`; `neither` x6 -> `unclear` |
| U18_R3 | 8.3 | Cell 1: `n_real = 200` with `n_off` of `P` / `Y1` against `y1` = `60 / 40`, against `y2` = `70 / 62`; `n_plac = 200` with `n_off` against `y1` = `60 / 40`, against `y2p` = `68 / 52`: `lead1_real = 10.000000`, `lead2_real = 4.000000`, `creek_real = 6.000000`, `lead1_plac = 10.000000`, `lead2_plac = 8.000000`, `creek_plac = 2.000000`, `net = 0.400000`, class `between`. Cell 2: as cell 1 with `y2p` counts `68 / 50`: `lead2_plac = 9.000000`, `creek_plac = 1.000000`, `net = 0.500000`, class `creek`. Cell 3: `y2p` counts `68 / 56`: `creek_plac = 4.000000`, `net = 0.200000`, class `real`. Cell 4: `P` / `Y1` against `y1` = `40 / 40` (`lead1_real = 0`): `net` blank, class `undefined`. Label: six `creek` -> `mostly creek water`; six `real` -> `mostly real`; five `creek` and one `real` -> `in between`; five `creek` and one `undefined` -> `not defined`; five `between` and one `creek` -> `in between` |
| U19_R4 | 8.4 | `off_hi = "-0.010000"` -> `cond_a` 1; `"0.000000"` -> 0; `"-0.000000"` -> 0; blank -> 0. `mae_hi = "0.099999"` -> `cond_b` 1; `"0.100000"` -> 0; `"-0.500000"` -> 1; blank -> 0. Label: twelve cells 1 -> `qualifies`; eleven 1 and one 0 -> `does not qualify` |
| U20_R5_label | 8.5 | twelve cell values all `at_or_above_h` -> `the cap holds back a number that was nearer`; all `below_h` -> `the cap was nearer`; eleven `at_or_above_h` and one `below_h` -> `mixed`; eleven `at_or_above_h` and one `blank` -> `mixed`; judged 0 -> `not judged`. Overall: band labels (`the cap holds back a number that was nearer`, same, `not judged`, `not judged`) -> `the cap suppresses` with `bands_holds_back` = the first two ids; (`the cap was nearer`, `the cap was nearer`, `not judged`, `not judged`) -> `the cap does its job`; (`the cap holds back a number that was nearer`, `the cap was nearer`, `not judged`, `not judged`) -> `mixed by band`; (`the cap holds back a number that was nearer`, `mixed`, ...) -> `mixed by band`; all `not judged` -> `no band judged`. Judged: `n = 100` and `100` -> 1; `n = 100` and `99` -> 0 |
| U21_paired | 6.3 | hours with `e(P) = -20.0, 5.0` and `e(X) = -10.0, 20.0`: `dm = -10.0, 15.0`, `d_mae = 2.500000`; `do = -1, 1`, `d_off = 0.000000`. Hours with `e(P) = -20.0, -20.0` and `e(X) = -10.0, -10.0`: `d_mae = -10.000000`, `d_off = -100.000000` (`(100.0 * -2) / 2`) |
| U22_bootstrap | 6.4 | `B = 2`, block sums `Sm = [1.0, 3.0]`, counts `N = [1, 1]`, draws with `c = [2, 0], [1, 1], [0, 2]`: `nm = 2.0, 4.0, 6.0`, `den = 2, 2, 2`, statistics `1.0, 2.0, 3.0`; percentiles `0.025` and `0.975` of these three: `1.050000` and `2.950000`. `B = 2`, `Sm = [0.0, 5.0]`, `N = [0, 1]`, draws `c = [2, 0], [1, 1]`: the first draw has `den = 0` and is skipped (`n_skipped` counts it), the valid statistic is `5.000000` and both percentiles are `5.000000` |
| U23_boot_index | `j = (n * B) // 10^12` | `B = 85, n = 0 -> 0`; `B = 85, n = 999999999999 -> 84`; `B = 83, n = 0 -> 0`; `B = 83, n = 999999999999 -> 82`; `B = 7, n = 500000000000 -> 3`; the first cell of the first data row of `boot` is `343638232196`, index `29` for `B = 85` and `28` for `B = 83` |
| U24_periods | 5.1, 3.1 | `2019-12-31T23:00:00.000Z` is design and `2020-01-01T00:00:00.000Z` is test; `2012-11-30T23:00:00.000Z` is burn-in and `2012-12-01T00:00:00.000Z` is design; `2026-06-13T23:00:00.000Z` is test and test_cut; `2026-06-14T00:00:00.000Z` is test and not test_cut; design month index of `2012-12` is 0 and of `2019-12` is 84; test month index of `2020-01` is 0 and of `2026-11` is 82 |
| U25_format | 3.7 | `"%.6f"` of `-0.0000001` is written `0.000000`; of `2.5` is `2.500000`; of `1.2749999999999999` is `1.275000`; of `100.0 * 1 / 3` is `33.333333`; of `100.0 * 2 / 3` is `66.666667`; an integer count `3` is written `3`; a missing value is the empty field |
| U26_accounting | 5.2 | one toy hour at a time through the steps: no estimate -> step 1; `T1 = 499.9` and `D` missing -> step 4 (only the first step that applies); `T1 = 4000.0`, `D` missing -> step 5; `T1 = 4000.0`, `D = 4000.0` -> step 6; `T1 = 4000.0`, `D = 135.4` and `truthDependentHard = "1"` -> step 7; `age_lf_h` blank -> step 8; `age_lf_h = 2.5` -> step 9 (group `old_readings`); `age_lf_h = 2.0` -> kept in the reading set |
| U27_lagE | `lagE`, `lagE_run` (3.8) | `lagE(Q)` (top 12050.0): `Q = 1000.0` and `1400.0`: `15.0643405828`; `3000.0`: `11.5117222328`; `6000.0`: `9.0137334102`; `12050.0`, `20000.0`, `50000.0`: `7.0474472977`. `lagE_run(Q)` (top 20000.0): `12050.0`: `7.0474472977`; `20000.0` and `50000.0`: `5.8935522733` (each 1e-9; Python `math.exp(5.268869 + (-0.352907) * math.log(Qc))`, R `exp(5.268869 + (-0.352907) * log(Qc))`) |
| U28_stage_read | `EF`, usable stage (3.8) | usable: `2.5` yes, `2.4999999` no, `20.0` yes, `20.0000001` no, missing no. Toy map `EF = {h * 3600000: 4.0 + 0.1 * h}` for `h = 0, 1, ..., 60` (key `h * 3600000`, value computed in doubles), `t = 172800000.0` (`h = 48`), `L = 3000.0`, `a = 1.0`: `lagE = 11.5117222328`, `tauS1 = 146276991.9755945`, `S1 = 8.0257497771`, `tauS2 = 127757799.9618664`, `S2 = 7.5113277767` (1e-9; `tauS` 1e-6). With the entry `h = 36` removed from the map: `S2 = 7.5` (only the lower neighbour is present and `tau - cLo` is below one hour: it is used). With the entry `h = 35` removed instead: `S2 = 7.6` (only the upper neighbour: `cHi - tau` is below one hour). With the entries `h = 20, ..., 36` removed: `S2` missing |
| U29_k_law | exponent `k` (3.8) | `temp = 10.0 -> 2.36`; `10.0000001 -> 2.46`; blank `-> 2.46`; `0.0 -> 2.36`; `-0.1 -> 2.36`; `24.9 -> 2.46` |
| U30_rho | `rho`, `rho_run`, validity (3.9) | with the map of U28 and `t = 172800000.0`, `(L, a, temp)`, written `rho` main / `rho_run`, valid (1e-9): `(3000.0, 1.0, blank)`: `1.1769865432` / `1.1769865432`, valid; `(3000.0, 1.0, 10.0)`: `1.1692156164` / `1.1692156164`; `(3000.0, 1.0, 10.5)`: `1.1769865432` / `1.1769865432`; `(3000.0, 2.0, blank)`: `1.2164391868` / `1.2164391868`; `(20000.0, 1.0, blank)`: `1.1129145352` / `1.0978227809`; `(500.0, 1.0, blank)`: `1.2354701274` / `1.2354701274` (the lag is held at 1400.0). With the entry `h = 36` removed, `(3000.0, 1.0, blank)`: `1.1813644721`; with `h = 35` removed: `1.1434921218`; with `h = 20, ..., 36` removed: fallback, `rho = 1.0`, not valid. `a` blank: fallback. A constant map (every entry the same value): `20.0`: valid, `rho = 1.0`; every entry `20.0000001`: fallback; `2.5`: valid; `2.4999999`: fallback; `19.0`: valid, `rho = 1.0`. A fallback hour has `rho = 1.0` exactly |
| U31_ye_cef | `YE`, `CEF` (4.5) | `(L, u, rho) -> (YE, CEF)`: `(1500.0, 2500.0, 1.1) -> (1650, 1980)` (`1500.0 * 1.1 = 1650.0000000000002`; `(1.2 * 1500.0) * 1.1 = 1980.0000000000002`); `(1500.0, 2500.0, 0.9) -> (1350, 1800)` (the factor is `max(1.0, 0.9) = 1.0`); `(1500.0, 1700.5, 1.3) -> (1950, 1701)` (`u` is below the cap: `rnd(1700.5) = 1701`); `(1500.0, 2500.0, 1.0) -> (1500, 1800)` (fallback or equal stages: `YE = Y0`, `CEF = P`); `(1500.0, 1800.0, 1.5) -> (2250, 1800)`; `(1000.0, 2000.0, 3.0) -> (3000, 2000)`; `(1000.0, 1300.0, 2.0) -> (2000, 1300)` |
| U32_groups_ef | G15 to G22 (5.7) | G15 `(u, L, rho)`: `(1800.5, 1500.0, 1.0000001)` yes; `(1800.0, 1500.0, 1.5)` no (`1800.0 > 1.2 * 1500.0 = 1800.0` is false); `(1800.5, 1500.0, 1.0)` no (`rho > 1.0` is strict); `(1800.5, 1500.0, 0.99)` no; `(1200.5, 1000.0, 1.2)` yes. G16: `rho = 1.10` yes, `1.0999999` no, `1.0` no. G22: `rho = 1.5` yes, `1.5000001` no, `1.0` (fallback) yes. G17 with `L = 1000.0`: `T = 1200.0` no, `1200.5` yes, `1199.9` no. G18 / G19: a G15 hour that is G02 is G18 and not G19; one that is G03 is G19 and not G18. G20: valid yes, fallback no; G21: valid and G02 yes, valid and not G02 no |
| U33_rho_bands | band of `rho` (7.1) | `(rho, valid) -> band`: `(0.9999999, yes) -> lt_1.0`; `(1.0, yes) -> 1.0_1.05` (a valid ratio of exactly 1.0); `(1.0499999, yes) -> 1.0_1.05`; `(1.05, yes) -> 1.05_1.10`; `(1.0999999, yes) -> 1.05_1.10`; `(1.10, yes) -> 1.10_1.20`; `(1.1999999, yes) -> 1.10_1.20`; `(1.20, yes) -> ge_1.20`; `(3.0, yes) -> ge_1.20`; `(1.0, no) -> fallback` (a fallback hour is in the band `fallback` whatever its `rho`, which is 1.0). Row statistics: `L = 1000.0` on each hour, `u = 1250.0, 1350.0`: `u_over_l_median = 1.300000`; `T = 1300.0, 1400.0`: `median = 1.350000`; `T = 1200.0, 1201.0`: `share_gt12 = 50.000000` |
| U34_ice | `ice(hour)` (3.8) | `(temp, month) -> ice`: `(5.0, 7) -> true`; `(5.0000001, 12) -> false`; `(-3.0, 7) -> true`; `(blank, 11) -> true`; `(blank, 12) -> true`; `(blank, 1) -> true`; `(blank, 2) -> true`; `(blank, 3) -> true`; `(blank, 4) -> false`; `(blank, 10) -> false`; `(blank, 7) -> false`; `(12.0, 12) -> false` (a known temperature decides) |
| U35_pairs | a pair `X-Z` (6.7) | `YE-Y0` on two hours with `e(YE) = -20.0, 5.0` and `e(Y0) = -10.0, 20.0`: `dm = 10.0, -15.0`, `d_mae = -2.500000`; `do = 1, -1`, `d_off = 0.000000`. `YE-Y1` with `e(YE) = -5.0, -5.0` and `e(Y1) = -20.0, -20.0`: `dm = -15.0, -15.0`, `d_mae = -15.000000`; `do = -1, -1`, `d_off = -100.000000`. `CEF-P` with `e(CEF) = 16.0` and `e(P) = 5.0`: `dm = 11.0`, `do = 1` |
| U36_R4_CEF | 8.6 | `off_hi = "-0.010000"` -> `cond_a` 1; `"0.000000"` -> 0; blank -> 0. `mae_hi = "0.099999"` -> `cond_b` 1; `"0.100000"` -> 0; blank -> 0. Label: twelve cells 1 -> `qualifies`; eleven 1 and one 0 -> `does not qualify`. `k_of_3` for the labels (`qualifies`, `qualifies`, `does not qualify`) is `2`; (`does not qualify` x3) is `0`; (`qualifies` x3) is `3` |
| U37_R6 | 8.8 | cells in the order `y1|design|central`, `y1|design|long`, `y1|design|short`, `y1|test|central`, ..., `y2|test|short`. Start from: all twelve `off` `below`, all twelve `mae` `below`, `n_g15` 150 and 150. (1) as is: `holds up where it acts`, `off_above_cells` empty, `mae_classes` `12:0:0:0`. (2) `mae` of `y1|test|short` is `neither`: `unclear`, `11:0:1:0`. (3) `off` `above` in `y2|design|central` and `y2|test|central`: `lets through more than it rescues`, `off_above_cells` `y2|design|central;y2|test|central`. (4) `off` `above` in `y2|design|central` and `y1|test|long` only: `unclear`, `off_above_cells` `y1|test|long;y2|design|central`. (5) `off` `above` in `y2|design|long` and `y1|test|short` only: `unclear harm at the long and short ends`, `off_above_cells` `y1|test|short;y2|design|long`. (6) `off` `above` in `y1|design|long` only: `unclear harm at the long end`. (7) `off` `above` in `y2|test|short` only: `unclear harm at the short end`. (8) `off` blank in `y1|design|short`: `unclear`. (9) `n_g15` of `design|central` is 99 (with any classes): `too few hours`, `gate` `not met`; 100 and 100: `met`. (10) all `off` `below` and all `mae` `above`: `unclear`, `mae_classes` `0:12:0:0`. (11) `mae` classes `below` x10, `above` x1, `neither` x1 and `blank` x0: `mae_classes` `10:1:1:0` |
| U38_R7_label | 8.9 | six `y2` classes `below` x6 -> `holds up` (pair `YE-P`), `beats Little Falls now` (`YE-Y0`), `Edwards Ferry adds` (`YE-Y1`); `below` x5 and `above` -> `does not hold up`, `does not beat Little Falls now`, `Edwards Ferry does not add`; `below` x5 and `neither` -> `unclear`; `below` x5 and `blank` -> `unclear`; `above`, `blank`, `below` x4 -> the "does not" label; `neither` x6 -> `unclear` |
| U39_creek_split | G06, G07, 5.3, 11.2 | toy units (limb hours): heavy `10..20`, light `15..30`, short_data `25..40`. Hour 12: G06 (not G07). Hour 18: G06 (heavy takes precedence), not G07. Hour 22: G07. Hour 28 (light and short_data): G07. Hour 35 (short_data only): in G04 only, neither G06 nor G07. Hour 50: not in G04. Over the hours `12, 18, 22, 28, 35`: `rl_rises` row `5:0:5`, `creek_heavy` row `5:2:3`, `no_usable_volume` row `3:1:2` |
| U40_cap_failed | 6.8 | four hours of G17 with `(T, CEF, in G15)`: `(1500.0, 1400, yes)`, `(1500.0, 1500, yes)`, `(1500.0, 1600, no)`, `(1500.0, 1000, no)`: `n = 4`, `n_in_g15 = 2`, `share_in_g15 = 50.000000`, `n_cef_below = 1` (`1500 < 1500.0` is false), `share_cef_below = 50.000000`. The same two hours with `in G15` no: `n_in_g15 = 0`, `share_cef_below` blank. An empty set: `n = 0`, every other value blank |
| U41_identities | 9.6 | hours `(L, u, rho, P, Y0, YE, CEF, valid)`: A `(1500.0, 2500.0, 1.1, 1800, 1500, 1650, 1980, yes)`; B `(1500.0, 1700.5, 1.0, 1701, 1500, 1501, 1701, no)`; C `(1500.0, 1700.5, 1.3, 1701, 1500, 1950, 1702, yes)`; D `(1500.0, 2500.0, 1.1, 1800, 1500, 1650, 1799, yes)`: `X01` counts 1 (C: not in G15 and `CEF != P`), `X02` counts 1 (B: fallback and `YE != Y0`), `X03` counts 1 (D); the set A only counts 0, 0, 0. `X04` on hours `(L, YE, CEF, YE_run, CEF_run)`: `(10000.0, 2000, 1800, 2000, 1800)` counts 0; `(10000.0, 2000, 1800, 2001, 1800)` counts 1; `(13000.0, 2000, 1800, 2001, 1800)` is not counted (`L` above 12050.0) |
| U42_first_look_reader | `lag`, `interp`, `efi` and the counts of check (d) (9.4) | `lag(q)`: `q = 500.0` and `1000.0`: `17.9540589598`; `3000.0`: `11.6460023305`; `50000.0`: `3.8438679994` (no upper limit; 1e-9). `interp(k0, h, col)` with the column value `1000.0` at hour key `10` and `2000.0` at hour key `11`: `interp(11, -0.5) = 1500.0`; `interp(11, -0.6) = 1400.0` (`floor(-0.6) = -1`, `f = 0.4`; 1e-9); with the value at key `10` missing, or the value at key `11` missing: missing; a value of `0.0` or below, or blank, is missing (for the temperature too). `efi` with `s = 5.0`: `tc = 10.0`: `7139.8517269065`; `tc = 10.0000001`: `6604.4515077955`; `tc` missing: `6604.4515077955`; `tc = 0.0` (missing in this check): `6604.4515077955` (1e-9). Counts with `lf0 = 1000.0` (`cap = 1200.0`) on three hours with `(tr, c3)` = `(1300.0, 1400.0)`, `(1500.0, 1400.0)`, `(1100.0, 1200.0)`: `n = 3`, `above_cap = 2`, `above_c3 = 1`, `loose = 2` (`c3 > 1200.12`), `loose_true = 2` |
| U43_R6_candidate | 8.8, the row `candidate` | `(R4 label, R6 label) -> candidate`: (`qualifies`, `holds up where it acts`) -> `yes`; (`qualifies`, `unclear`) -> `no`; (`qualifies`, `lets through more than it rescues`) -> `no`; (`qualifies`, `unclear harm at the long end`) -> `no`; (`qualifies`, `too few hours`) -> `no`; (`does not qualify`, `holds up where it acts`) -> `no` |

## 13. Statements the report may not make [PLAN 12, carried over from the earlier audits, and plan version 4 section 12]

The report is written from the files of section 11 and may not say:
1. that a tighter or a looser cap "is better" (a C110 row may not be reported as "a tighter cap is better"; the rows C110, C130, C140, F1 and `P_NEW` are description only, with no reading; `P_NEW` learned against a yardstick next to the central one and is a bracket, not a candidate);
2. that the cap causes the low readings on rises;
3. a one-sided share (only too low, only too high) as a benefit or a harm (the main measure is "badly off", both sides; the shares badly low and badly high are description);
4. anything from the scaled-up creek cases of the creek look (only the measured creek, yardstick 2, is used);
5. anything from the single rise of October 2026;
6. that yardstick 2 (Little Falls later minus the measured creek) is the flow at Great Falls, or that either yardstick is (there is no gauge at Great Falls; ungauged creeks would lower yardstick 2 further, the aqueduct's withdrawal would raise it);
7. anything about the live app's cap from a replay (the replay's Little Falls reading is about an hour old, the live job's 10 to 70 minutes);
8. that a result is a test (both periods are seen by the rule's inputs; the only real test is a later check on rises after 2026-11-09 from the app's own log; the sensitivity period `test_cut` is description only);
9. that any variant should be built, or "adjust now" (for C125 and F0, qualifying under R4 means "a candidate for the check on new rises" only; for CEF see item 25; no release follows from this study);
10. a judgement of the model from any group picked on the outcome side (G13 `creek_hours`: "the change on these hours is large by construction; it shows how much, not whether"), or from the old-reading group G14 (left out of every reading rule);
11. as findings, the directions that are forced by construction: against yardstick 2 every number's average signed error is higher, its too-high share higher and its too-low share lower than against yardstick 1; with the cap the average is lower than without; `Y1 >= Y0` on every hour; `C110 <= P <= C125 <= C130 <= C140 <= N` and `F0 >= P`, `F1 >= F0`-type orderings hour by hour; the creek part of R3 is positive wherever `Y1` is above `P` (only its size is read);
12. a reading that does not hold in both periods and at all clocks (R1 to R5), or a reading of a single cell, or an average over cells where the rule requires all;
13. that "holds up" (R1, R2) is a design: it says only what was found on this record against these yardsticks;
14. a proposal of a new warning or note on the card; any judgement of a rise by the app's own scoring; any condition scored on a yardstick that a relearned version learned against (these remain dead ends).
15. that the cap's assumption fails "about 21 times a year" as a fact about Great Falls (group G17 is a fact about Little Falls later, on an assumed clock, and it includes creek water from below the falls);
16. that the Edwards Ferry cap or the Edwards Ferry estimate catches creek-fed overshoots (the check of the plan found that the estimate carried the same creek water on 26 November);
17. that the Edwards Ferry numbers are out of sample, or that the later years test them or their lag: in effect they are in sample (between 1,400 and 12,050 cfs the early lag differs from the all-years lag by less than 5%, and above that only because it is held; the form of the rule, the 64 to 36 split and the clock were set with the whole record in view); the only test is the check on new rises;
18. anything general from the one rise of 28 to 29 November (it is not part of this study, nothing of it is read);
19. that a result on the hours of group G17 shows a looser cap to be better (the group is picked on the outcome: on these hours any looser cap looks better by construction); that CEF is "still below the yardstick" on more than half of them as a finding (largely known);
20. that R7 shows Edwards Ferry to improve the estimate of Great Falls (R7 is about Little Falls a few hours ahead); that R7 (b), "beats Little Falls now", says what the upstream gauge adds (it is largely known and partly forced by aim: YE aims at the yardstick's moment and Y0 at the time of the reading; only R7 (c) compares like with like); any label of R7 (c) on all hours;
21. any ranking of the three candidates of R4 (the report says "k of 3 qualified", and says it together with the `candidate` row of R6 for CEF);
22. as findings, the directions forced by construction of the new numbers: `CEF >= P` hour by hour (so its average signed error, too-high share and too-low share against P are forced, and only the mean absolute error and "badly off" can go either way); `YE = Y0` and `CEF = P` on every fallback hour; `CEF = P` outside G15;
23. a reading of R6 or R7 on hours other than those the rule names (R6 is on G15; R7 is labelled on the hours with a valid `rho`), or from the description numbers `YE_run`, `CEF_run`, from the row without the hours with `rho` above 1.5 (G22), or from `bands_ef.csv` (R5b has no label). Saying whether the plan's written guesses (plan section 9, outcomes 8 and 9) came true, from `bands_ef.csv` and `cap_failed.csv`, is allowed; it is a check of a guess, not a reading, and carries no label;
24. the count of old-reading hours as the plan's 871 (that is a count over all estimate hours); the report quotes this study's counts of group G14: 273, 140 and 210 hours at the central, long and short clocks (design plus test) (ruling 13 of plan section 23); the periods are called "earlier years" and "later years", never "design" and "test", and for the new numbers the report says that the later years are no test; check (c) is described as strong evidence that yardstick 2 is the creek look's, not as a proof (ruling 2).
25. that CEF is a candidate for the check on new rises unless the row `R6,CEF,candidate` is `yes`; if R6 reads `lets through more than it rescues`, the report says that the Edwards Ferry cap is closed in this form and today's cap stays on this record; if R6 reads `unclear` (with or without harm at one end), it says that CEF stays a lead and nothing is built on it (plan section 11);
26. that G04 to G08 are fixed at the hour of the estimate: they come from the rise list and the unit windows, which were built knowing the whole rise (its peak; for G06 and G07 also the creek volume of the rise). They are description; no reading uses them;
27. that YE is a candidate for the card or for the check on new rises; R7 (c) `Edwards Ferry adds` makes it only a lead for a separate question (a number to hold the card against), under its own plan;
28. any ranking of `C125`, `F0` and `CEF` from the description rows of `C125` and `F0` on G15 and G16 (`cells_ef.csv`, `paired_ef.csv`): these rows carry no label and no reading uses them.

The report must lead with the weaknesses stated in the plan's section 0, points 1 to 8: this is description, not a test; both yardsticks are built on Little Falls (a rule that reads Little Falls now is scored on the same gauge a few hours later); the clocks favour the rule (it carries its rise over the very moment the main yardstick is read, while today's app learned against its own, longer clock); the replay's Little Falls reading is about an hour old, which hurts the rule; **(5)** the Edwards Ferry estimate is built to forecast the main yardstick, so it starts with a larger built-in advantage than "Little Falls now" (the comparison against "Little Falls now plus its rise" and the long and short clocks take part of it out); **(6)** the new numbers are in effect in sample (point 17 above); **(7)** the early lag rests on 13 rises (6 storm rises and 7 small low-water rises, 3 above 6,000 cfs) and reaches only 12,050 cfs, above which it is held at 7.05 hours, so above 12,050 cfs the new numbers look up to about half an hour further ahead than the yardstick's central clock (0.1 hours at 12,050 cfs, about half an hour at 20,000); **(8)** a cap that reads Edwards Ferry can only show today's number or a higher one, and it does nothing where today's cap is too loose (rises fed by creeks below the falls).

The report also states the limits of plan section 10: whether any number is close to the real flow at Great Falls; anything about creeks without a gauge; the live job's fresher readings; anything outside 1,400 to 20,000 cfs where the clock is held; whether the 64 to 36 split is right; the Edwards Ferry numbers on an iced or faulty gauge (no hour is removed for ice, and a faulty stage passes into rho); whether the lag above 12,050 cfs is right; and that the cold-water exponent never applies in the earlier years, because the replay has no temperature before 2020 (I03). It also states that the time of the second Edwards Ferry stage takes the stamp of the Little Falls reading as the time of its water (3.9), as `Y1` does, so `YE` and `Y1` both aim about 22 minutes past the central yardstick moment; read at the placed time, the group G16 would hold about 13% fewer hours.

## 14. (section 14 is not used)

## 15. Rulings applied (the 19 open points of version 1.0; plan section 23)

All are technical; none changes a rule of plan section 7. "As written" means the option version 1.0 had marked provisional, which is now settled. The word "provisional" is removed from each of these points. The choices of this file that the plan left open are in section 16, all confirmed (plan section 24).

| # | Point of version 1.0 | Ruling | Where applied in 1.1 |
|---|---|---|---|
| 1 | Two wordings for the band label | The strings of plan section 7: "the cap holds back a number that was nearer", "the cap was nearer" | 8.5, U20 (unchanged) |
| 2 | Check (c) per hour or through the falls columns | As written: through the falls columns of check (a) and the seven listed hours. The report says that this is strong evidence and not a proof | 9.3; 13 item 24 |
| 3 | "In range" for yardstick 2 | As written: the range applies to yardstick 1; yardstick 2 must be above zero | 4.2, 5.2 |
| 4 | Creek hours at each clock or at the central one | As written: at each clock | 5.4 (G13) |
| 5 | Creek-heavy rises and "the rest" | (a) and (b) as written (the table row `clock == central`, `scenario == floor`; the limb is `[start_key, peak_key]`). **(c) changed:** "the rest" is the rises with a usable volume and a Difficult Run share below 10%; the limbs of the 8 rises without a usable volume belong to neither side and are counted in the row accounting | 5.3, 5.4 (G07), 5.6 (nine counts), 11.2, B06, AC, U39 |
| 6 | "Not Little Falls rising" | As written: the complement of G02, so that G02 and G03 add up to G01 | 5.4 (G03) |
| 7 | R3 across the six cells, and the placebo set | As written | 8.3 |
| 8 | R5 details (a) to (g) | As written | 8.5 |
| 9 | R4 margin and strictness | As written: 0.10 percentage points, strict; the 15% line only; a blank interval fails. CEF is judged by the same rule | 8.4, 8.6 |
| 10 | The sensitivity period | As written, **with CEF and YE added** to the numbers that get paired intervals there | 6.3 (unchanged), 6.7 (`paired_ef.csv`, `test_cut` rows) |
| 11 | The names `design` and `test` in the files | As written. The report says "earlier years" and "later years", and for the new numbers it says that the later years are no test | 5.1, 13 item 24 |
| 12 | Band by a quotient, other rules by a product | As written (the bands of 7 use `u / L`; the bands of 7.1 use `rho` itself) | 7, 7.1 |
| 13 | The count of old-reading hours | **The report quotes this study's counts** of group G14 (273, 140 and 210 hours at the three clocks), not the 871 of plan section 5 | 5.6, 13 item 24 |
| 14 | Hard flags of the NEW file | As written: the OLD file's flags only; P_NEW is a bracket row | 5.2, 9.2 |
| 15 | The per-year table | As written: every group, at the main line | 6.2 (and 6.6 for the new numbers) |
| 16 | `Y1` on the long and short clocks | As written; the same holds for YE and CEF | 4.3, 4.5 |
| 17 | Tolerance of the stopping checks | As written: counts exact; six-decimal values equal as strings or at most 1e-6 apart | 9, 9.4, 9.5 |
| 18 | Number of draws | As written: all 10,000. Version 1.2 adds 1,008 paired rows (2 statistics each) to the 1,728 of version 1.0; the longer run time is accepted | 6.4, 6.7 |
| 19 | The counts are the writer's own | Noted. The specification review and the analysts' count checks are the test; the new groups and the fallback hours get expected counts in the same way | 5.6, 5.8 |

## 16. Open points for the orchestrator (versions 1.1 and 1.2)

Each point is a place where the plan, its rulings or the audit left more than one reading, or where two sources disagree, or where the writer had to add a detail the plan does not give. All 13 points of version 1.1 are confirmed by the orchestrator (plan section 24) and agreed by the independent review; point 14, added in 1.2, is confirmed by the orchestrator. None was decided silently. A change of a rule here would change the expected counts of 5.8 and 7.1 only where said.

1. **Group numbers.** The plan's groups 12, 13, 14 are G15, G16, G17 here, because G12 to G14 of this file are the plan's groups 9 to 11. Five further groups are added for the readings that need them: G18 and G19 (group 12 split by Little Falls rising, plan section 5), G20 and G21 (the hours with a valid ratio, for R7, plan section 21 finding 10), G22 (the one description row of YE without the hours with `rho` above 1.5, finding 17). Confirmed (plan section 24): as written.
2. **R5b and fallback hours.** The plan sorts the capped hours into bands of `rho` and does not say where a fallback hour (`rho = 1.0` by rule) goes. Options: (a) into the band 1.0 to 1.05, (b) out of the table, (c) its own row. Confirmed (plan section 24): (c), a sixth band `fallback`, so that no band is polluted and nothing is hidden (counts in 7.1: 19 and 60 hours at the central clock).
3. **`rho` exactly 1.0 and "the two caps differ".** Two stages that are equal give `rho = 1.0` exactly on a valid hour (4,678 base rows). G15 uses `rho > 1.0`, strict. Where `rho` is barely above 1, `(1.2 * L) * rho` can round to the same whole number as `1.2 * L`, so `CEF = P` on a few hours of G15: the group is defined by the rule, not by the rounded numbers differing, and the paired difference there is exactly 0. The reviewer of version 1.1 counted 6 such base rows (information I07). Confirmed (plan section 24): as written.
4. **R6, the label rules.** The plan gives the labels but not the order of the rules nor "reported with the sign of (2)". Confirmed (plan section 24): the order of 8.8 (gate, holds up, lets through, harm at an end, unclear); "harm at an end" needs that no cell with class `above` has the central clock (one such cell at the central clock, but not the two cells that "lets through" requires, reads `unclear`); "reported with the sign of (2)" is the row `mae_classes` (the classes of the twelve cells of measure (2)). The counts `n_through` and `n_rescue` are added to the table (they add no rule: `d_off` is their difference).
5. **R7 labels.** The plan labels (a) and (b) "on Little Falls rising hours and on all hours" and (c) on Little Falls rising hours only. Confirmed (plan section 24): five labels (a: two groups, b: two groups, c: one group), each from the six `y2` cells of the version with a valid `rho`; the full-group versions and the `y1` cells are written without a label. The negative label of (b), which the plan writes "does not", is written `does not beat Little Falls now`.
6. **The new files and their number lists (6.5 to 6.7, 11.4).** The plan says "cells for the new numbers", "one table per year" and "paired differences for YE and CEF". Confirmed (plan section 24): new files `cells_ef.csv`, `years_ef.csv`, `paired_ef.csv` so that the files of version 1.0 keep their shape, with the number lists of 6.5 and 6.6 (the old numbers `P, N, Y0, Y1` repeated on the groups where the new numbers act, so that they can be read beside them), the run numbers on G09 and G10 only in `cells_ef.csv`, and no per-year rows for the run numbers and for G20 to G22. This departs from plan section 6 ("every number", about 5,900 intervals): the numbers `P_NEW, C110, C130, C140, F1` get no cell and no paired row on G15 to G22; `C125` and `F0` get cells and paired rows (`C125-P`, `F0-P`) on G15 and G16 only, as description (version 1.2); the specification has 5,472 intervals. No reading uses them.
7. **Paired pairs and `test_cut`.** Confirmed (plan section 24): the four pairs `CEF-P, YE-P, YE-Y0, YE-Y1` on G01 to G16, G18, G19; the three YE pairs on G20 and G21; in `test_cut` only `CEF-P` and `YE-P` on G01 and G02 (ruling 10 names CEF and YE against P; the pairs against Y0 and Y1 are not computed in the sensitivity period). Not computed: any pair on G17 and G22. On G15 and G16 only, `C125-P` and `F0-P` are added in design and test (description, no label).
8. **The temperature.** `tempC` is read as present when the field is non-blank, whatever the age of the reading and whatever its value (0.0 or below is present, so the cold law). The replay's `tempC` is blank on every hour before 2020, so in the earlier years `k` is 2.46 on every hour and the ice count uses the month. The first look treats a temperature of 0.0 or below as missing and reads `water_temp_c` of the hourly file; that choice is copied only into check (d). Confirmed (plan section 24): as written.
9. **Check (e) is "by hand" in the sense of written values.** The eleven hours were chosen and worked out with a program (the same functions the counts use), and then re-computed by a second, independent program in R (all eleven agree). The text of 9.5 gives every intermediate value so that anyone can redo them with a calculator and the hourly file. They are not an independent derivation of the rule. Confirmed (plan section 24): as written; the reviewer may add or replace hours.
10. **The row accounting of the creek split (11.2).** Plan section 23 says the limbs of the 8 rises without a usable volume "are counted in the row accounting". The accounting file counts dropped hours of one list of steps; the split is not a drop. Confirmed (plan section 24): three new scopes `creek_split_central`, `creek_split_long`, `creek_split_short` with the steps `rl_rises`, `creek_heavy`, `no_usable_volume` (design plus test together). An hour in the limb of both a light and a short_data unit is in G07 (it has a usable volume on one of its rises); an hour in the limb of both a heavy and a light unit is in G06 (heavy takes precedence, as G07 was "not in G06" in version 1.0).
11. **Identities.** The four identities of 9.6 are computed over all base rows (a clock-free, yardstick-free set), not over the reading set of a clock. The fourth, `YE_run = YE` and `CEF_run = CEF` wherever `L <= 12050.0`, is a stopping check, `X04_run_equals_main_low` (the id `I06` of version 1.1 is not used). Confirmed (plan section 24): as written.
12. **Cap-failed shares (6.8).** "Still below the yardstick" is `CEF < T` strict on the whole number; the denominator of the second share is the hours of G17 inside G15 (audit finding 8). The count of the intersection of G17 and G15 is not stated as an expected count (it would be a count of hours that shows part of a result). Confirmed (plan section 24): as written.
13. **Expected counts.** The audit's rough counts of fallback hours (about 1,360 and 2,430) differ from the writer's (600 and 2,262 over base rows) because the audit's reader placed the hourly values at integer hours; this file places them at +22.5 minutes and uses one neighbour within one hour, as for Little Falls. Not a fork of the rule; stated so that nobody is surprised.
14. **The time of `S2` (confirmed by the orchestrator).** `S2` is read at `t - a - lag`, taking the stamp of `L` as the time of its water, not the placed time `t - a + 0.375` hours (3.9). The review checked that `lfCap` equals the hourly `lf_discharge` stamped `t - a` on all 129,534 estimate hours. This is the convention of `Y1`, so `YE` and `Y1` aim at the same moment and R7 (c) stays like for like. Read at the placed time, G16 would hold 3,964 base rows instead of 4,563 (about 13% fewer; the reviewer's count). Confirmed by the orchestrator (plan section 24): keep the rule, name it.
