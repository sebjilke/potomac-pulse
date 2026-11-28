# Analysis specification: the step replay, S against R (version 1.1)

Version 1.1, 2026-11-28, written before any analyst started. Version 1.0 is kept as `ANALYSIS_SPEC_v1.0.md`; the changes are listed at the end (from the independent review `SPEC_REVIEW.md`). Authority: `PLAN.md` (version 2), section 3 Part 5 and sections 4 and 5, and the orchestrator's brief for this specification where section 15 names it. This file adds nothing the plan does not name, except the checks that keep the machinery sound and the day rows of 1 to 7 October (a baseline, and check T03). It defines computations and states no expectation about what any number will show. Parts 1, 3 and 4 of the plan are not covered here.

Two analysts, one in Python and one in R, work from THIS FILE and the input files of 1.1 ONLY. They cannot see each other. The aim is output files that are byte for byte identical (compare contract in 12.2).

Rules copied from the clock build specification (`analysis/clock_build_2026-11-27/ANALYSIS_SPEC.md` v1.2 with its clarifications) are marked `[clk n]`. The analysts cannot read that file; the text here is the whole rule.

Two lessons built in everywhere: every count names its exact set of hours; every file states its full row order.

## 0. Conduct

1. Read only this file and the input files of 1.1. Do NOT read `PLAN.md` (any section), `PLAN_v1.md`, `PLAN_AUDIT.md`, `FACTS.md`, the READMEs, the files `part1_*` and `part3_*`, `tools/`, or anything in the other analyst's folder (`py/` or `r/`). No audit, no earlier study folder.
2. Write only into your own folder: `analysis/version_review_2026-11-28/py/` (Python) or `.../r/` (R). No network, no installs.
3. If a definition does not compute (a column is missing, a count differs, a rule is silent or contradicts itself), STOP and report. Do not improvise. Where this file is silent on a small point, take the most literal and simplest choice and write it in `REPORT.md` under "Judgment calls". A failed check stops the run (13); never work around it.
4. You state no opinion on what a number means. The label of Table 2 is computed mechanically.
5. Write `REPORT.md` with the headings `## What was run`, `## Row counts`, `## Judgment calls`, `## Deviations from the specification`, `## Checks`; and a short `README.md`.
6. One driver each: `python3 -I py/run_all.py` or `Rscript --vanilla r/run_all.R`, run from the folder `analysis/version_review_2026-11-28/`. One file each: `py/run_all.py`, `r/run_all.R`.

## 1. Environment and inputs

### 1.0 Environment [clk 1.0]
- Python 3, standard library only, `python3 -I`. Never `sum()`, `math.fsum`, `statistics.*`.
- R 4.5.2 (`/opt/homebrew/bin/Rscript`), base R only (the package `tools` only for `tools::sha256sum`), `Rscript --vanilla`. First line: `Sys.setlocale("LC_COLLATE", "C")`.
- No `round()` anywhere. The only rounding is `floor(x + 0.5)`.
- Python reads CSV with the `csv` module and `newline=''` (strip a trailing `\r`; the files use `\n`). R reads a shadow file with `read.csv(header = TRUE, colClasses = <named vector: "character" for the columns of 1.3, "NULL" for all others>, quote = "", comment.char = "", na.strings = character(0), stringsAsFactors = FALSE)` and converts numbers with `as.numeric`; vectors, not row loops over a data frame. To count fields per line use `count.fields(path, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)` (it includes the header line). Read the other CSV files with `readLines`; split a line with `strsplit(line, ",", fixed = TRUE)` after appending one sentinel character (a trailing empty field survives); a blank field stays a blank field and the field count is exact. Base R has no JSON reader, so no analyst reads `tick_log.json` (checksum only, S10).
- Blank = the empty string = missing. Never turn a blank into 0. No file has quotes or commas inside a field.
- **R index trap:** a vector index of 0 or a negative index does not mean "missing". Every look-up by hour goes through one function that returns missing when the key is outside the array. Every epoch millisecond, `tau`, `lo0` and hour key is a double (never `as.integer`, never the `L` suffix). The hourly map is a numeric vector indexed by `epoch_ms / 3600000 - K0h + 1` (`K0h` = first hour key of the hourly file), NA for absent hours and blank `lf_discharge`.
- **Parsing note [clk 2.6].** R's `as.numeric` is not correctly rounded for long decimals; `rawUnc`, `corrUsed` and `emaMeanError` can differ from Python in the last bit. Accepted: the files are written with 6 decimals and compared by 12.2 (tolerance 0.01 for decimals). Use exactly the expressions written, in the order written (products first).

### 1.1 Input files (paths relative to `analysis/version_review_2026-11-28/`)
Bytes and SHA-256 are checked FIRST (S01 to S10); stop on any difference.

| Id | Path | Bytes | SHA-256 |
|---|---|---|---|
| shadow_S | `replay_S/shadow_L.csv` | 110337085 | `0e79470fdb8426d67654c7a2437ed90894042874eeab11f0f56ae38570347e21` |
| shadow_R | `replay_R/shadow_L.csv` | 110336805 | `d3489b7febf693152f155af08c5eeb66a08b0264c47bf97bb3757c3482796e72` |
| learn_S | `replay_S/learn_L.csv` | 5204406 | `8ef347a1cb7de1e86716c5fa83f81d551feba09358c127974979b28a75680127` |
| learn_R | `replay_R/learn_L.csv` | 5205782 | `2940143e6e66948fabc2a1cfe470a37a802a82dea796095f1008dc5bb7b4bc57` |
| bins_S | `replay_S/bins_L.csv` | 1660895 | `2ba9a8027303e6977f7e025207b1ee85007cbd5421455b2884034855f0e08c6c` |
| bins_R | `replay_R/bins_L.csv` | 1661282 | `ea1a3613808ca8f57189be7435f521289d471931eb9b406f2e0b0c2454881843` |
| hourly_S | `data/hourly_S.csv` | 10164240 | `24a793c5676cfbb21467dcaf31762190ace079b7c389f16fc2406dc03b86d73f` |
| hourly_R | `data/hourly_R.csv` | 10164409 | `ae1997951c031e34b22d9dc30a6957e599179d07fe18a3e2323fc4fdf2b91634` |
| fidelity | `data/fidelity_S_vs_log.csv` | 126077 | `6345c0262a365b872752d3059d5c80e6f8dda6995682e2d9b49370991362fbb1` |
| tick_log | `data/raw/supabase/tick_log.json` | 1060176 | `931341e89c8603c94398896a0bb0bea38348a6ebf7c8eec3ecf310ed0955874b` (checksum only, not read) |

Facts of the files. Shadow: 131,431 data rows, 87 columns, one row per hour from `2011-12-01T05:00:00.000Z` (K0 = 367421) to `2026-11-28T11:00:00.000Z` (K1 = 498851), file order. Learn header `predTs,valHourTs,dueTs,tauTs,arm,inputArm,cell,outcome,learned,clamped,softFlagged,rawResidualCFS,learningErrorCFS,emaBefore,countBefore,emaAfter,countAfter,chk1_ef,chk2_stage,chk3_lowflow_ice,chk4_largeerr,chk5_outlier,truthDependentHard`; S 23,722 data rows, R 23,728. Bins header `ts,arm,cell,emaMeanError,count,clamped`; S 23,685 data rows, R 23,691. Hourly header `timestamp,por_now,por_lagged,ef_stage,lf_discharge,lf_stage,water_temp_c,monocacy,goose,broad_run,seneca,travel_time_h`, 130,860 data rows each, last stamp `2026-11-28 11:00`. Fidelity: 452 data rows, one per logged run of the job (the rows of `tick_log.json`), 29 columns.

### 1.2 Constants [clk 1.2]
`HOUR = 3600000.0`, `CENTER = 1350000.0` ms (an hourly value is placed at the start of its hour plus 22.5 minutes). All times UTC.

### 1.3 Columns used
- Shadow: `predTs, predictedCFS, rawUnc, corrUsed, lfCap, porQ` (text for `predTs`, numbers for the rest; `porQ` only for B03). Each name exactly once. For E01 and E02 every line is compared as raw text (all 87 fields): R reads both shadow files also with `readLines`; Python splits the file text on `\n` and drops the empty element after the final newline.
- Learn: `valHourTs, cell, outcome` (text). Bins: `ts, cell, emaMeanError, count` (`emaMeanError` a number; `count` text, an integer).
- Hourly: column 0 `timestamp` (`YYYY-MM-DD HH:MM`) and column 4 `lf_discharge`.
- Fidelity: `run_hour, log_out, log_in_lf_q, log_in_por_q, log_raw_cfs, log_corr_c, log_final_cfs, replay_rawUnc, replay_corrUsed, replay_predictedCFS, replay_lfCap, replay_porQ` (text; numbers where a rule says).

## 2. Basic functions

### 2.1 Time [clk 2.1]
`predTs` has the form `YYYY-MM-DDTHH:00:00.000Z` (24 characters); period and stretch tests use string comparison. Hour key `K = days_from_civil(Y, M, D) * 24 + HH` (integers): `y = Y - (M <= 2 ? 1 : 0); era = y // 400; yoe = y - era * 400; doy = (153 * (M + (M > 2 ? -3 : 9)) + 2) // 5 + D - 1; doe = yoe * 365 + yoe // 4 - yoe // 100 + doy; days = era * 146097 + doe - 719468` (floor division; R `%/%`). Test values: `K(2020-01-01T00) = 438288`, `K(2026-11-09T23) = 498407`, `K(1970-01-01T00) = 0`. Epoch ms of `predTs` = `K * 3600000`; of the hourly `YYYY-MM-DD HH:00` the same.

### 2.2 Sums, means, medians, percentiles [clk 2.2]
- Sum: `s = 0.0`, then `s = s + x` in the stated order (file order of the shadow file unless said). A mean is that sum over the count. Counts are exact integers. A measure over an empty set is blank.
- Median of `n >= 1` numbers: sort ascending; odd `n`: `x[(n-1)/2]`; even: `(x[n/2 - 1] + x[n/2]) / 2.0`.
- Percentile `p` of `m >= 1` numbers: sort ascending; `pos = (m - 1) * p`, `i = floor(pos)`, `frac = pos - i`, value `x[i] + frac * (x[i + 1] - x[i])`; if `i + 1 > m - 1` the value is `x[i]`. By hand in both languages. Only `p = 0.9` is used.

### 2.3 The hourly Little Falls record and the truth at an exact time [clk 2.3]
Read the hourly file as text, strip whitespace at both ends, split on `\n`, first line header, split on `,` (12 fields). For every data line with a non-blank `lf_discharge`: `map[epoch ms of timestamp] = float(lf_discharge)`. Blank values are not in the map. For a time `tau` in epoch ms (a double):
```
lo0 = floor((tau - CENTER) / HOUR) * HOUR
cLo = lo0 + CENTER ; cHi = lo0 + HOUR + CENTER
lo = map[lo0] (or missing) ; hi = map[lo0 + HOUR] (or missing)
if lo and hi present:                         v = lo + (hi - lo) * ((tau - cLo) / HOUR)
else if lo present and (tau - cLo) <= HOUR:   v = lo
else if hi present and (cHi - tau) <= HOUR:   v = hi
else:                                         missing
```
A value is **in range** when `v >= 500.0` and `v <= 500000.0`.

### 2.4 Stretches and days
By the UTC date of the estimate, `predTs[0:10]`:
- stretch 1: `2026-10-08` to `2026-11-13` inclusive;
- stretch 2: `2026-11-14` to `2026-11-26` inclusive;
- stretch 3: `2026-11-27` and `2026-11-28` (the last hour of the runs is `2026-11-28T11:00`);
- no stretch (blank): every date before `2026-10-08`.
A **day row** is one UTC date from `2026-10-01` to `2026-11-28` (59 dates). The stretch of a learn row or bins row is found the same way from the date of its `valHourTs` or `ts`.

### 2.5 Hours, shown value, errors
- An **estimate hour** of a run: a shadow row with `predictedCFS`, `rawUnc` and `corrUsed` all non-blank (status `predicted` or `no_truth`) [clk 3.1]. Every count of hours below runs over estimate hours of the named run from `2026-10-01T00:00:00.000Z` on, unless stated.
- **The number shown** = `predictedCFS`. **The model before correction** = `rawUnc`. **The correction** = `corrUsed`. **The Little Falls value the model holds** = `lfCap` (the value the cap uses; the clock build called it `clockQ`) [clk 2.5].
- `u = rawUnc - corrUsed`; `L = lfCap`. The hour is **capped** when `u > (1.2 * L)` (the product first, strict). `shownP = floor(min(u, 1.2 * L) + 0.5)` must equal `predictedCFS` (B02) [clk 2.5].
- For a value `x` (the number shown, or `rawUnc`) and a yardstick `Y` (cfs): `ratio = (x / Y) * 100.0` (percent; 100 = equal) and `err = ((x - Y) / Y) * 100.0` (percent). Mean absolute percent error (MAPE) = mean of `abs(err)`.
- `floor(x + 0.5)` is the only rounding.

## 3. The two yardsticks (every estimate hour of a run, estimate hour `t`)

**Yardstick 1, "Little Falls at the same hour".** `Y1 = map[epoch ms of predTs]`: the hourly Little Falls value (2.3) whose stamp is the hour of the estimate (no interpolation, no placement at 22.5 minutes). The hourly files S and R hold the same `lf_discharge` in every row (S14), so `Y1` is the same for both runs. If the stamp is absent from the file or its value is blank, `Y1` is missing. `Y1` is valid when present and in range.

**Yardstick 2, the central truth.** `Qc = min(max(lfCap, 1400.0), 20000.0)`; `clock = 98.2 * (Qc ^ -0.3935)` hours (Python `98.2 * (Qc ** -0.3935)`, R `98.2 * Qc^-0.3935`); `tau = t + clock * 3600000.0` (`t` = epoch ms of `predTs`, a double, not rounded); `Y2 = truth(tau)` by 2.3 (exact time, no rounding up to a whole hour, no 11 minutes) [clk 4]. `Y2` is valid when present and in range. If `lfCap` is blank, `Y2` is missing. Both runs hold the same `lfCap` (B01), so `Y2` is the same for both.

**Which hours count.** `hours` counts every estimate hour of the run. A number against yardstick `k` counts only the estimate hours where `Yk` is valid (`n_y1`, `n_y2`). Cap share and mean correction run over all estimate hours. Hard flags are not used: the plan names none. (The clock build dropped an hour hard-flagged in either run; this specification does not.)

## 4. Table 1 (`table1_daily_stretch.csv`)

One row per (scope, key, run). Row order: first the 59 day rows in date order, each date with run `S` then run `R`; then the three stretch rows, key `1`, `2`, `3` in that order, each with `S` then `R`. 124 rows. Columns, in order:

`scope,key,stretch,run,n_hours,n_y1,shown_y1_ratio_median,shown_y1_ratio_mean,shown_y1_mape,raw_y1_ratio_median,raw_y1_ratio_mean,raw_y1_mape,n_y2,shown_y2_ratio_median,shown_y2_ratio_mean,shown_y2_mape,raw_y2_ratio_median,raw_y2_ratio_mean,raw_y2_mape,n_capped,cap_share,corr_mean`

- `scope` is `day` or `stretch`; `key` the date `YYYY-MM-DD` or `1`, `2`, `3`; `stretch` the stretch of a day row (blank before `2026-10-08`) and equal to `key` on stretch rows; `run` is `S` or `R`.
- `n_hours`: estimate hours of that run in the set (the day, or the stretch). `n_y1`, `n_y2` as in 3.
- `shown_y1_*`: `ratio` median and mean (2.2) and MAPE of `predictedCFS` against `Y1`, over the `n_y1` hours. `raw_y1_*`: the same for `rawUnc`. `shown_y2_*`, `raw_y2_*`: against `Y2` over the `n_y2` hours.
- `n_capped`: capped hours (2.5) among the `n_hours`; `cap_share = n_capped / n_hours` (a fraction from 0 to 1).
- `corr_mean`: mean of `corrUsed` over the `n_hours` (the sign of the column; `rawUnc - corrUsed` is what is shown before the cap).
- A measure over an empty set is blank.

## 5. Table 2, the reading rule (`table2_reading.csv`)

Stretch 2 only (key `2` of Table 1). 4 rows in this order: `shown` on `y1`, `shown` on `y2`, `raw` on `y1`, `raw` on `y2`. Columns: `measure,yardstick,n_S,n_R,mape_S,mape_R,ratio_R_over_S,fidelity_pass,label`.
- `n_S`, `n_R`: the `n_y1` or `n_y2` of the stretch-2 rows of Table 1 for S and R; `mape_S`, `mape_R` the matching MAPE (the unrounded doubles; written with 6 decimals).
- `ratio_R_over_S = mape_R / mape_S` (unrounded doubles), blank when `mape_S` or `mape_R` is blank, or `mape_S` is `0.0`.
- `fidelity_pass`: `1` or `0`, the `pass` of Table 4 (6), the same on all four rows.
- `label` is written on the first row only (`shown`, `y1`); blank on the other three. Rule, applied to the WRITTEN ratio string `r` (convert with `mic`, 12.1), in this order:
  1. `ratio_R_over_S` blank: `no conclusion (no data)`.
  2. `fidelity_pass` is `0`: `no conclusion (fidelity)`.
  3. `mic(r) < 500000`: `step caused it`.
  4. `mic(r) >= 800000`: `step did not cause it`.
  5. otherwise: `in between`.
B01 requires S and R to have the same estimate hours, so `n_S = n_R` and the ratio compares like with like.

## 6. Table 4, the fidelity check (`table4_fidelity.csv`; defined before Table 3 because Table 2 uses it)

Source: the fidelity table only. **Base set:** its data rows with `run_hour >= "2026-11-10 21:00"` (string comparison), `log_out == "predicted"`, `log_final_cfs` non-blank, and a replay estimate (`replay_predictedCFS`, `replay_rawUnc`, `replay_corrUsed` all non-blank). The table has one row per logged run; two runs of one hour share one replay row, and each run counts. **Splits** by `run_hour`, in this order:
1. `all`: the whole base set;
2. `before_switch`: `run_hour <= "2026-11-13 19:00"`;
3. `switch_to_nov26`: `run_hour > "2026-11-13 19:00"` and `run_hour < "2026-11-27 00:00"` (this takes the runs of 13 November 20:00 to 23:00 as well);
4. `nov27_28`: `run_hour >= "2026-11-27 00:00"`.

**Variables**, in this order, as (replay column, log column): `model_before_correction` (`replay_rawUnc`, `log_raw_cfs`); `little_falls_held` (`replay_lfCap`, `log_in_lf_q`); `point_of_rocks` (`replay_porQ`, `log_in_por_q`); `number_shown` (`replay_predictedCFS`, `log_final_cfs`); `correction_cfs` (`replay_corrUsed`, `log_corr_c`, difference in cfs).

For a base-set run in the split, a variable with replay value `a` and log value `b`, both non-blank: `d = (abs(a - b) / abs(b)) * 100.0` (percent); a run with `b = 0.0` is skipped for that variable. For `correction_cfs`: `d = abs(a - b)`, no division, no skipping. `n` = runs used; `median`, `p90` (percentile 0.9) and `max` of `d` over them. Columns: `split,variable,n,median,p90,max,pass`; 20 rows (split outer loop, variable inner). Empty set: blank statistics.

**`pass`** is written on the row (`all`, `model_before_correction`) only, blank elsewhere: `1` when `n >= 1` and `mic(median written) <= 3000000` (median at most 3.000000), else `0`.

## 7. Table 3, the learning path

**Cells.** The union of the cells having at least one bins row with `ts >= "2026-10-08T00:00:00.000Z"` in bins S or bins R. T04 and G05 require exactly these 14, in this fixed order: `0-3000_rising, 0-3000_steady, 0-3000_falling, 3000-6000_rising, 3000-6000_steady, 3000-6000_falling, 6000-12000_rising, 6000-12000_steady, 6000-12000_falling, 12000-25000_rising, 12000-25000_steady, 12000-25000_falling, 25000-50000_steady, 25000-50000_falling`. The first three are the low-water cells (0 to 3,000 cfs).

**Definitions.** A **scored estimate** of a cell is a learn row of that cell with `outcome == "learned"`; a **hard-skipped** estimate has `outcome == "hard_skipped"` (any other outcome stops the run, T01). Each is dated by the UTC date of its `valHourTs` (when it was scored). The **learned value** of a cell at the end of a day is `emaMeanError` of the LAST bins row (file order, which is `ts` order, with no duplicate `(ts, cell)`) of that cell whose `ts[0:10]` is on or before that day, and `count_end` is its `count`. On a day with no row of that cell the value of the earlier day is carried forward; before the cell's first bins row in the whole file both fields are blank.

**`table3_learning_path.csv`**: columns `day,cell,run,ema_end,count_end,n_scored,n_hard_skipped`. One row per day, cell and run, for the 52 dates `2026-10-08` to `2026-11-28`; order: day ascending (outer), cell in the fixed order, run `S` then `R` (inner). 1,456 rows. `n_scored`, `n_hard_skipped`: learn rows of that run, cell and day (0 if none). `ema_end` is `%.6f`; `count_end` and the two counts are integers.

**`table3_stretch_totals.csv`**: columns `cell,stretch,run,n_scored,n_hard_skipped`; order: cell in the fixed order (outer), stretch `1`, `2`, `3`, then run `S`, `R` (inner); 84 rows. Counts over learn rows dated (by `valHourTs`) in the stretch (2.4).

## 8. Table 5, the outage (`table5_outage.csv`)

Columns `item,value`, 7 rows in this order, all integers. The window is `run_hour >= "2026-11-16 18:00"` and `run_hour <= "2026-11-17 16:00"` in the fidelity table (all rows, whatever `log_out`); it covers 23 whole UTC hours. A **failed run** is a row with `log_out == "error"` (in the job's log the field `out` is `error`, with `err` set and `why` `usgs_fetch_failed`; a run that finished has `out` `predicted`).
1. `runs`: rows in the window.
2. `runs_failed`: rows with `log_out == "error"`.
3. `runs_predicted`: rows with `log_out == "predicted"`.
4. `hours_in_window`: 23.
5. `hours_without_predicted_run`: of the 23 hours (`run_hour` values `2026-11-16 18:00` to `2026-11-17 16:00`), the number with no row of `log_out == "predicted"`.
6. `scored_in_window_S`: rows of learn_S with `outcome == "learned"` and `valHourTs >= "2026-11-16T18:00:00.000Z"` and `valHourTs <= "2026-11-17T16:00:00.000Z"` (any cell). The replay has no outage (it estimates every hour of the window), so this is the number of scored estimates a job without the outage would have had in the window, not a count of what the live job lost.
7. `hard_skipped_in_window_S`: the same with `outcome == "hard_skipped"`.

## 9. The runs equal where they must be
E01 (stopping): the raw text of every shadow line of S and of R (all 87 fields) is identical for every row with `predTs < "2026-10-08T21:00:00.000Z"` (violations = lines that differ). E02 (information): the `predTs` of the first data line (file order) at which the two lines differ in any field; empty if none. T03 requires the Table 1 day rows of `2026-10-01` to `2026-10-07` to be equal between S and R in every column except `run`.

## 10. Output files (`py/` and `r/`, identical names, 8 files), in this output order
1. `table1_daily_stretch.csv` (4): 124 rows.
2. `table2_reading.csv` (5): 4 rows.
3. `table3_learning_path.csv` (7): 1,456 rows.
4. `table3_stretch_totals.csv` (7): 84 rows.
5. `table4_fidelity.csv` (6): 20 rows.
6. `table5_outage.csv` (8): 7 rows.
7. `checks.csv` (13): 43 rows after a complete run.
8. `row_accounting.csv` (11): 30 rows.
If a stopping check fails, only `checks.csv` is written (the rows so far, `F` on the failing row) and the run exits non-zero.

## 11. Row accounting (`row_accounting.csv`)
Columns `scope,step,condition,rows_in,rows_dropped,rows_left`. Each row meeting a condition is dropped; later steps see only the rows left; step 0 has `rows_dropped = 0`; `rows_in` of step `k` is `rows_left` of step `k-1`. Scopes in this order:
- `shadow_S`, `shadow_R`: 0 `read` (131,431); 1 `no_estimate`; 2 `before_2026-10-01` (`predTs < "2026-10-01T00:00:00.000Z"`). 3 rows each.
- `y1_S`, `y1_R`: 0 `start` (the `rows_left` of step 2 of the shadow scope); 1 `y1_missing`; 2 `y1_out_of_range`. 3 rows each.
- `y2_S`, `y2_R`: 0 `start`; 1 `lfcap_blank`; 2 `y2_missing`; 3 `y2_out_of_range`. 4 rows each.
- `learn_S`, `learn_R`: 0 `read`; 1 `before_2026-10-08` (`valHourTs < "2026-10-08T00:00:00.000Z"`); 2 `after_2026-11-28` (`valHourTs[0:10] > "2026-11-28"`). 3 rows each.
- `fidelity`: 0 `read` (452); 1 `before_2026-11-10_21:00` (`run_hour < "2026-11-10 21:00"`); 2 `log_not_predicted` (`log_out != "predicted"` or `log_final_cfs` blank); 3 `no_replay_estimate`. `rows_left` is the base set of Table 4. 4 rows.
Rows: 6 + 6 + 8 + 6 + 4 = 30. The `rows_left` of the last step of `y1_*` equals the sum of `n_y1` over the 59 day rows of that run; likewise `y2_*` and `n_y2`.

## 12. Formats and compare contract
### 12.1 Format [clk 13.1]
UTF-8 without BOM, `\n`, final newline, comma separated, no quotes, header first. Decimals `%.6f` (Python `"%.6f" % x`; R `sprintf("%.6f", x)`); `-0.000000` is written `0.000000`. Never `NA`, `NaN`, `Inf`, exponents. Integers plain (R `sprintf("%d", x)` for whole numbers; never `paste`, `format`, `write.csv`, `cat` of a number). Missing: the empty field. Integer columns: `n_hours, n_y1, n_y2, n_capped, n_S, n_R, fidelity_pass, count_end, n_scored, n_hard_skipped, n, pass, step, rows_in, rows_dropped, rows_left`, and `value` of Table 5. All other numbers `%.6f`. Text columns (written as given, never as numbers): `scope, key, stretch, run, measure, yardstick, label, day, cell, split, variable, item, id, description, expected, got, result, condition`. `stretch` and `key` hold `1`, `2`, `3` as text. The format guard of 12.2 item 4 applies to every column that is neither a text column nor empty. Rows in the stated fixed orders, also when a set is empty.

**`mic(s)`** (micro-units): from a written decimal `[-]d+.dddddd`, remove the point and read an integer: `mic("0.500000") = 500000`, `mic("-0.020000") = -20000`, `mic("10.000000") = 10000000`; the written form of `-0.0000001` is `0.000000`, with `mic = 0`.

### 12.2 `compare_analysts.py` (written separately; `python3 -I compare_analysts.py py r` from this folder)
1. Looks at the 8 `.csv` files of 10 (another `.csv` on one side only, or a file missing, empty or with another header, is a difference). Row counts as in 10.
2. Key columns, equal in the expected order on both sides: Table 1 `scope,key,run`; Table 2 `measure,yardstick`; Table 3 path `day,cell,run`; stretch totals `cell,stretch,run`; Table 4 `split,variable`; Table 5 `item`; `checks.csv` `id`; `row_accounting.csv` `scope,step`.
3. `checks.csv`, `row_accounting.csv` and `table5_outage.csv` must be equal as text, and in `table2_reading.csv` the columns `measure, yardstick, n_S, n_R, fidelity_pass, label`, or the result is `DIFFER`; the decimal columns of `table2_reading.csv` are compared like the other files. (F02 in `checks.csv` rests on `rawUnc` too; a last-digit difference there is an accepted risk and shows as DIFFER, never silently.) The other files: first byte for byte; if not, every text and integer column equal as text and every `%.6f` column within 0.01 (a different number of decimals is a FORMAT difference; a blank against a number is a difference).
4. Format guards: no leading or trailing space, no quote, no CR, no BOM, final newline; every numeric cell empty or `^-?[0-9]+(\.[0-9]{6})?$`; never `-0.000000`.
5. Prints one line per file `BYTE-IDENTICAL: yes|no` and last `AGREE` or `DIFFER` (exit 0 only for AGREE). If the analysts differ, stop and find the cause; never average or pick one.

## 13. Checks (`checks.csv`) and order of work
Columns `id,description,expected,got,result`; `description` is the id itself. `result`: `P` pass, `F` fail (stops), `I` information (`expected` blank). A check of violations: `expected` `0`, `got` the count. A two-run count: `expected` and `got` are `<S>:<R>`. Hash rows: `<sha256>:<bytes>`. Order of work: unit tests U, then S01 to S10 (a mismatch stops), then read the files, then S11 to S14, B, E, G, then the tables, then T and F. The 43 rows, in this order:

| Id | Test | Expected |
|---|---|---|
| U01_shown_cap | with `L = 1000.0`: `u = 1200.0` is NOT capped (`1200.0 > 1.2 * 1000.0` is false; `1.2 * 1000.0` is `1200.0` in double arithmetic) and `floor(min(1200.0, 1200.0) + 0.5) = 1200`; `u = 1300.0` is capped, shown `1200`; `u = 1100.4` not capped, shown `1100` | 0 |
| U02_error | `ratio` and `err` of (x, Y): (1250, 1000) give 125 and 25; (750, 1000) give 75 and -25; (1000, 800) give 125 and 25 (all exact in double arithmetic); over those three: ratio mean written `108.333333`, ratio median `125`, MAPE written `25.000000` | 0 |
| U03_stretch | `2026-09-30T23:00:00.000Z` and `2026-10-07T23:00:00.000Z` blank; `2026-10-08T00:00:00.000Z` 1; `2026-11-13T23:00:00.000Z` 1; `2026-11-14T00:00:00.000Z` 2; `2026-11-26T23:00:00.000Z` 2; `2026-11-27T00:00:00.000Z` 3; `2026-11-28T11:00:00.000Z` 3; and `K(2026-11-09T23) = 498407`, `K(2026-11-28T11) = 498851` | 0 |
| U04_label | with `pass = 1`: written ratio `0.499999` gives `step caused it`; `0.500000` `in between`; `0.799999` `in between`; `0.800000` `step did not cause it`; blank ratio `no conclusion (no data)`; with `pass = 0`: `0.400000` and `0.900000` both `no conclusion (fidelity)` | 0 |
| U05_clock | `98.2 * (Qc ^ -0.3935)` after clamping to 1400 and 20000, tolerance 1e-9: `lfCap` 1400 gives `5.676885120`; 500 the same; 20000 gives `1.993683362`; 30000 the same; 5000 gives `3.440066128` | 0 |
| U06_truth | map `{0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}`: `truth(2250000) = 1250`; `truth(1350000) = 1000`; `truth(5400000) = 2000`; `truth(8100000) = 2000` (only the lower neighbour); `truth(8550000) = 4000` (only the upper neighbour, `cHi - tau` equal to one hour); `truth(19350005)` is missing (neither neighbour present); range: `500.0` in, `499.9` out, `500000.0` in, `500000.1` out | 0 |
| U07_stats | median of `1,2,3,4` is `2.5`; of `1,...,11` is `6`; percentile 0.9 of `1,...,11` is `10`; of `1,...,10` is `9.1` (1e-9); `d` of (a, b) = (105.0, 100.0) is `5` and of (-90.0, -100.0) is `10` (1e-9) | 0 |
| U08_mic | the four `mic` values of 12.1 | 0 |
| S01_sha_shadow_S, S02_sha_shadow_R, S03_sha_learn_S, S04_sha_learn_R, S05_sha_bins_S, S06_sha_bins_R, S07_sha_hourly_S, S08_sha_hourly_R, S09_sha_fidelity, S10_sha_tick_log | SHA-256 and bytes of 1.1 (one row each) | `<sha>:<bytes>` |
| S11_headers | each name of 1.3 occurs exactly once in its file's header; the hourly headers S and R are exactly the header of 1.1; shadow S and R have 87 fields in the header and in every line (`count.fields`); violations | 0 |
| S12_rows | data rows: shadow 131431 each; learn 23722 and 23728; bins 23685 and 23691; hourly 130860 each; fidelity 452; violations | 0 |
| S13_grid | `predTs` of every shadow row has the form of 2.1 and its `K` is the previous row's plus 1, first row `367421`, last `498851`, both files; plus, in each bins file, rows whose `ts` is less than the previous row's and `(ts, cell)` pairs that occur more than once; violations | 0 |
| S14_hourly_lf_equal | `timestamp` and `lf_discharge` of hourly S and hourly R are equal on every line; violations | 0 |
| B01_est_sets_equal | rows (all dates) that are estimate hours in one shadow file and not in the other, plus estimate hours whose `lfCap` differs as text between the two files | 0 |
| B02_shown_rule | estimate hours (all dates, both files) where `floor(min(u, 1.2 * L) + 0.5)` differs from `predictedCFS` (numeric equality) | 0 |
| B03_fidelity_join | fidelity rows with `replay_predTs` non-blank where `replay_predTs` is not `run_hour` with the space replaced by `T` and `:00.000Z` appended, or where any of `replay_rawUnc, replay_corrUsed, replay_predictedCFS, replay_lfCap, replay_porQ` differs as text from `rawUnc, corrUsed, predictedCFS, lfCap, porQ` of the shadow S row of that `predTs`; plus fidelity rows with `replay_predTs` blank whose hour has an estimate hour in shadow S; violations | 0 |
| E01_equal_before_change | section 9 | 0 |
| E02_first_differing_hour | section 9, information | |
| G01_hours_s1 | estimate hours of stretch 1 | `888:888` |
| G02_hours_s2 | estimate hours of stretch 2 | `312:312` |
| G03_hours_s3 | estimate hours of stretch 3 | `36:36` |
| G04_hours_oct1_7 | estimate hours `2026-10-01` to `2026-10-07` | `168:168` |
| G05_cells | number of cells of Table 3 (7) | `14` |
| T01_learn_scored | learn rows (both runs) with `outcome` neither `learned` nor `hard_skipped`; plus, per run, `abs(sum of n_scored in table3_learning_path.csv - learn rows with outcome learned and valHourTs date from 2026-10-08 to 2026-11-28)`, summed over the two runs | 0 |
| T02_bins_reconcile | per run, `abs(bins rows with ts date from 2026-10-08 to 2026-11-28 - sum of n_scored)`, summed over the two runs | 0 |
| T03_equal_oct1_7 | cells of Table 1 day rows `2026-10-01` to `2026-10-07` that differ between S and R (every column except `run`) | 0 |
| T04_cells_rule | 1 if the union rule of 7 does not give the 14 cells in the fixed order, else 0 | 0 |
| T05_outage_sum | `runs - runs_failed - runs_predicted` of Table 5 | 0 |
| T06_totals_reconcile | per run, `abs(sum of n_scored in table3_stretch_totals.csv - sum of n_scored in table3_learning_path.csv)`, summed over the two runs | 0 |
| F01_fidelity_base_n | `n` of Table 4, split `all`, variable `model_before_correction` (information) | |
| F02_fidelity_median | written `median` of that row (information) | |
| F03_fidelity_pass | `pass` of that row, `1` or `0` (information) | |
| F04_runs_failed | `runs_failed` of Table 5 (information) | |
| F05_label | the label of Table 2 row 1 (information) | |

Count: U 8, S 10 + 4, B 3, E 2, G 5, T 6, F 5 = 43.

## 14. The order of the owner's report
1. The fidelity check first: Table 4 and its `pass`, with the splits. Say what it tests: whether the replay under S holds the same model before correction as the live job's runs from 10 November 21:00 on, that is, whether the inputs were assembled right and the code is the same. Say what it does not test: the correction (the rows `correction_cfs` and `number_shown` of Table 4 show by how much the replay's correction and number shown differ from the job's; give their medians beside the pass), the replay before 10 November (nothing measures it), and the runs before the switch on their own (give the median of each split beside the pass; the pass reads the split `all` only). If the check fails, say that no conclusion is drawn from the replay (Tables 1 to 3 and items 6 and 7 of Table 5).
2. Then Table 2 with its label and its limits (plan section 5). The label is computed from row 1 only (the number shown against Little Falls at the same hour); rows 2 to 4 carry no label, and if the ratio of row 2 falls in another band than row 1, say so without a label. Say with the label: from 13 November 18:00 the inputs of S and R are the same, so in 14 to 26 November the runs differ only through the corrections they learned before and the Point of Rocks history the model looks back on; the rows `raw` are near 1 by construction and say nothing about the cause. The number shown is capped at 120% of a Little Falls reading, which limits the error of an overestimate against Little Falls at the same hour and pulls the ratio toward 1. The replay is not the live app (hourly values, readings one to two hours old, an hourly scoring grid); nothing measures it before 10 November. Its corrections were learned since 2011, the live app's since 6 May: the comparison of S and R holds this equal on both sides, but the level of the error can differ from what the app showed. The corrected record is provisional and may be revised. From 10 November the as-seen file takes one logged reading per hour where the record before holds hourly medians, and 28 hours have no logged reading and carry the last value. The label rests on one stretch, one yardstick and a ratio of two means. The browser is not tested.
3. Then the learning path (Tables 3 and 5): how the three low-water cells moved day by day under S and R, and the scored estimates they received. Then the outage: first `hours_without_predicted_run` (hours in which no run of the live job finished), then `runs_failed` (failed runs, retries included). Say that the replay has no outage and that items 6 and 7 are the scored estimates a job without the outage would have had in the window.
No verdict beyond the mechanical label.

## 15. Open points for the orchestrator (choices between two readings of the plan)
1. The label when the fidelity check fails: the brief gives `no conclusion (fidelity)`, which here overrides also "step did not cause it" (plan section 4 conditions only the first label on the check; plan section 3 says no conclusion is drawn). Rule 2 of section 5 enforces the brief; the consequence reaches the whole replay (14.1).
2. The ratio is computed from the unrounded MAPEs; the label is read on the written ratio.
3. "Same hour" is the hourly stamp value of the estimate hour, not the value the model holds (`lfCap`, which can be an older reading). Both yardsticks need an in-range value (500 to 500,000). Hard-flagged hours are not excluded in Table 1 (the flag depends on the run's own estimate).
4. Yardstick 2 takes the clock from `lfCap` (= `clockQ` of the clock build).
5. "Model before correction" is `rawUnc` (unrounded), set against `log_raw_cfs` (the job's value, one decimal) in Table 4; the Little Falls value held is `lfCap` against `log_in_lf_q`.
6. Table 4: a percent difference of a correction is nearly meaningless near zero, so the correction is compared in cfs only (`correction_cfs`, not in the brief). The runs of 13 November 20:00 to 23:00 go into the middle split. Each logged run counts, also when two runs of one hour share a replay row (retries); the plan says "over the logged hours", so this is a departure, named here.
7. "Scored estimate" = a learn row with outcome `learned`, dated by `valHourTs` (the hour stamp of scoring, not the due time); hard-skipped rows are counted apart. "Learned value" = `emaMeanError` and `count` of the bins file at the end of the day, carried forward on a day without a row. This is the EMA state, not the corrected value the app applies (which blends bins with fewer than 5 observations).
8. Cell list: the union over S and R of cells with a bins row from 8 October (14 expected). The plan names the three low-water cells; the others are added so that no cell's learning is hidden (the brief).
9. Table 5 reads the failed runs from the fidelity table (one row per log row), because base R cannot read the JSON; "failed" = `out` is `error`. Scored estimates of the outage are dated by `valHourTs` between the first and last hour of the window. The plan's "runs lost" is given as `runs_failed` and as `hours_without_predicted_run`.
10. Stretch 1 starts at 00:00 on 8 October although the inputs differ only from 8 October 21:00 and the shadow lines later still (E02); the brief's "whole UTC days".
11. "Mean absolute error" is read as mean absolute percent error (the brief), not cfs.
12. The plan's "applied correction" is read as `corrUsed`.
13. A stop on B01 (different estimate-hour sets) is added so that the S and R means of Table 2 are over the same hours.

## 16. Changes from 1.0 to 1.1
Findings of `SPEC_REVIEW.md`; all accepted, replacement texts applied word for word. Totals after the changes: 8 files; checks 43; Table 4 20 rows; other row counts unchanged (124, 4, 1,456, 84, 7, 30).

| Finding | What changed | Section |
|---|---|---|
| 1 (major) | What the fidelity check tests and does not test; medians of `correction_cfs`, `number_shown` and each split beside the pass | 14.1 |
| 2 (major) | Limits to say with the label (inputs identical from 13 November 18:00, `raw` rows, cap, replay before 10 November, level of error, rows 2 to 4 unlabelled) | 14.2 |
| 3 (major) | The replay has no outage; items 6 and 7 of Table 5 reworded; report leads with the hours | 8 item 6, 14.3 |
| 4 (major) | List of text columns; `key` and `stretch` as text; format guard | 12.1 |
| 5 (major) | New stopping check `B03_fidelity_join`; `porQ` added to the shadow columns; `readLines` for E01; checks 43 | 1.3, 13, 10 item 7 |
| 6 | A failing check stops conclusions from the whole replay | 14.1, 15.1 |
| 7 | Percent `correction` row of Table 4 dropped (20 rows) | 6, 10 item 5, 15.6 |
| 8 | B01 extended to `lfCap` | 13, 3 |
| 9 | Corrected reason about hard flags | 3 |
| 10 | Authority sentence; text of 15.8 | header, 15.8 |
| 11 | Wording of 15.10 | 15.10 |
| 12 | Blank ratio rule also for a blank `mape_R` | 5 |
| 13 | Condition of step 1 of `fidelity` | 11 |
| 14 | S11 requires the hourly headers to equal the header of 1.1 | 13 |
| 15 | S13 checks order and uniqueness of the bins files | 13 |
| 16 | Table 2 compared as text only in its text and integer columns; decimals with tolerance | 12.2 item 3 |
| 17 | U06 gets the two one-neighbour cases (`truth(8100000) = 2000`, `truth(8550000) = 4000`) | 13 |
| 18 | Counting each run named as a departure from "over the logged hours" | 15.6 |
| 19 | Day rows of 1 to 7 October named as an addition | header |
