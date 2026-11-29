# Analysis specification: the simple rule built on Little Falls, and the cap, judged against two yardsticks (version 1.0)

Version 1.0, 2026-11-28, written BEFORE any analyst started. Nothing in this file is a result. It defines computations and states no expectation about what any error, share, mean or comparison will show. The only numbers it quotes are counts of hours and rows (data coverage), counted by the writer with small scripts that compute no error and no comparison, and values copied from earlier studies' output files (the targets of the three stopping checks, section 9).

Authority: `PLAN.md` of this folder (version 2; the owner's confirmation is its section 16: "1. yes 2. ok 3. same", with the six notes of the orchestrator). The audit `PLAN_AUDIT.md` (findings 1 to 20) is carried in `PLAN.md` section 14. The facts about the earlier studies are in `FACTS.md`. This file adds no analysis that the plan does not name, except what keeps the machinery sound (checks, sensitivity period), and drops none that it names. Where the plan, its notes or an earlier specification allowed more than one reading, or two of them disagree, the choice written here is PROVISIONAL and is listed in section 15 ("Open points for the orchestrator").

This is ANALYSIS ONLY. Nothing in the app changes. No rule, setting or lower limit computed here is a proposal for the estimate.

Words. A **yardstick** is what a number is measured against; neither yardstick is the real flow at Great Falls (there is no gauge there). A **lower limit** is a rule that keeps the shown number from going below some value (F0 and F1). Where this file copies a rule word for word from an earlier specification the source is marked `[source: ...]`: `cb` = `analysis/clock_build_2026-11-27/ANALYSIS_SPEC.md` (version 1.2) with its clarifications C1, C2; `ck` = `analysis/creek_look_2026-11-27/ANALYSIS_SPEC.md` (version 1.2) with its clarifications C1 to C3; `cap` = `analysis/cap_study_2026-11-26/ANALYSIS_SPEC.md` (version 1.2). The analysts cannot read those files; the text here is the whole rule. Names change in one place only: what `cb` calls "the truth" and `ck` calls "the truth" or "the flow at the falls" is called here a yardstick: yardstick 1 is `cb`'s common truth (Little Falls at the exact time `t + c`), yardstick 2 is `ck`'s "floor" case (yardstick 1 minus the Difficult Run flow read earlier by its share of the clock). `ck`'s "floor" is NOT the lower limit of this study.

Two analysts, one in Python (standard library) and one in R (base), work from THIS FILE and the input files of section 2 ONLY. They cannot see each other. The aim is output files that are byte for byte identical (section 11). Every number must agree within 0.01.

## 0. Conduct (rules for the analysts) [source: cb 0, ck 0, adapted]

1. Read only: this file and the input files of section 2.1. Do NOT read `PLAN.md`, `PLAN_v1.md`, `PLAN_AUDIT.md`, `FACTS.md`, nor any other file in the folder `analysis/lf_rule_study_2026-11-28/` except this file; do not read the earlier studies' specifications, reports or output tables (the targets of the stopping checks are written in section 9 and are the only earlier results you see); do not read any tool or replay program, and nothing in the other analyst's folder (`py/` or `r/`).
2. Write ONLY into your own folder: `analysis/lf_rule_study_2026-11-28/py/` (Python) or `analysis/lf_rule_study_2026-11-28/r/` (R). No network. No installs.
3. If a definition does not compute (a column is missing, a count differs, a rule is silent or contradicts itself, a toy value of section 12 does not come out), STOP and report. Do not improvise. Where this file is silent on a small point, make the most literal and simplest choice and write it in `REPORT.md` under "Judgment calls". A check that fails stops the run (section 10); never work around it, never bend a rule to make a number come out. An analyst whose stopping check fails stops and reports; he does not adjust.
4. You state no opinion on what any number means. Every number is computed mechanically and written to a file. The only labels written anywhere are the ones defined in section 8.
5. Write `REPORT.md` in your folder with the headings `## What was run`, `## Row counts`, `## Judgment calls`, `## Deviations from the specification`, `## Checks`; and a short `README.md`. Do not paste results into the report beyond row counts and the check rows.
6. One command rebuilds all your outputs from the raw files: `python3 -I py/run_all.py` or `Rscript --vanilla r/run_all.R`, run from the folder `analysis/lf_rule_study_2026-11-28/`. One driver script each: `py/run_all.py` (a single file) and `r/run_all.R`. Each driver writes its files into its own folder. Expected run time: the Python driver several minutes to an hour (the bootstrap of 6.4 dominates); do not shorten the draws.
7. If a stopping check fails, only `checks.csv` is written (section 10) and the run exits with a non-zero status.

## 1. Environment [source: cb 1.0, ck 1.0]

- Python 3 (as installed), standard library only (no numpy, no pandas), run as `python3 -I script.py`. Never `sum()`, `math.fsum`, `statistics.*` (see 3.2). `hashlib` and `csv` are allowed.
- R 4.5.2 (`/opt/homebrew/bin/Rscript`), base R only (packages base, stats, utils; the package `tools` only for `tools::sha256sum`). Run as `Rscript --vanilla r/run_all.R`. First line of the script: `Sys.setlocale("LC_COLLATE", "C")`.
- Do not use `round()` in either language anywhere in the rules (R rounds halves to even). The only rounding of a number is `floor(x + 0.5)`; the other rounding is the printing of six decimals by `%.6f` (3.7).
- Python reads CSV with the `csv` module and `newline=''`; strip a trailing `\r` if present (the files use `\n`). R reads each shadow file with `read.csv(header = TRUE, colClasses = <named vector: "character" for the columns of 2.2, "NULL" for all others>, quote = "", comment.char = "", na.strings = character(0), stringsAsFactors = FALSE)`, then converts numbers itself with `as.numeric`. Use vectors, not row loops over a data frame. To count the fields per line use `count.fields(path, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)` (it includes the header line, which is not a data row). Read the other CSV files with `readLines`; split a CSV line with `strsplit(line, ",", fixed = TRUE)` after appending one sentinel character to the line (`strsplit` drops a trailing empty field); a blank field must stay a blank field and the field count must be exact.
- Blank = the empty string = missing. Never turn a blank into 0. Files are unquoted; no field contains a comma.
- **R index trap:** a vector index of 0 or a negative index does not mean "missing" in R. Every look-up of the row `k` hours earlier, of an hourly value, and of a month block goes through ONE function that returns "absent" when the key or index is outside the array.
- In R every hour key, epoch millisecond, `tau`, `lo0`, `xDR` is a double (exact below 2^53); never `as.integer` or the `L` suffix for them. An hourly map is a numeric vector indexed by `epoch_ms / 3600000 - K0h + 1` (with `K0h` the hour key of the first stamp of that file), never a named vector or an environment keyed by `as.character`. The vector holds NA for hours absent from the file and for blank values. Every look-up goes through one function that returns missing for an index below 1, above the length, or NA.
- A time is a double number of epoch milliseconds in every formula. Literals such as `3600000.0` are doubles. Every expression is evaluated in the order and with the parentheses written here ("the product first" means: form the product, then compare).
- Parsing note [source: cb 2.6]. R's `as.numeric` is not correctly rounded for long decimals: `rawUnc` (up to 17 digits) and `corrUsed` (up to 20 digits) can differ by one unit in the last place between Python and R. This study uses them only through `u = rawUnc - corrUsed` and then through `floor(. + 0.5)`, comparisons and the ratio `u / L` (bands). The information rows M01 to M03 (section 10) count the hours where a last-digit difference could change a result; the writer's count is zero for each. `lfCap`, `age_lf_h`, `predictedCFS` and every hourly value are short decimals and parse identically.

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

### 2.2 Columns used
- `shadow_OLD` (names exact, case sensitive, each exactly once; all read as text, numbers converted by the analyst): `predTs, predictedCFS, rawUnc, corrUsed, lfCap, age_lf_h, flowState, truthDependentHard`. Numbers (64-bit floating point; Python `float(s)`, R `as.numeric(s)`): `predictedCFS, rawUnc, corrUsed, lfCap, age_lf_h`. Text: `predTs, flowState, truthDependentHard`.
- `shadow_NEW`: `predTs, predictedCFS, truthDependentHard, clockQ` (names exact, once each; numbers `predictedCFS`, `clockQ`).
- `hourly`: column 0 `timestamp`, column 4 `lf_discharge`. `drh`: column 0 `timestamp`, column 1 `dr_discharge`.
- `units`: `unit_id, kind, start_key, peak_key, a, b` (integers except `unit_id`, `kind`; `start_key` blank only for `recession` rows). `events`: `event_t0, event_class, rl_start, rl_end, kept` (read as text). `b5`: `unit_id, clock, scenario, status, b_ge10` (text). `boot`: `u1`..`u85`.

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

### 5.4 The groups
Membership is decided on the OLD row of the hour (`L = lfCap`), on the hours of the reading set (G14: on the old-reading hours of the set). Fourteen groups, in this order. The ids are the labels written to the files. "Plan" is the number of the group in the plan's section 5.

| # | Id | Plan | Rule |
|---|---|---|---|
| G01 | `all` | 1 | every hour of the reading set |
| G02 | `lf_rising` | 2 | Little Falls rising: `Row(6)` exists, its `lfCap` is non-blank, and `L >= 1.10 * lfCap(Row(6))` (the product first, then the comparison) [source: cb 3.2] |
| G03 | `lf_not_rising` | 3 | every hour of the reading set that is not G02 (it includes hours whose `Row(6)` is absent or blank) |
| G04 | `rl_rises` | 4 | the hour key lies in `[start_key, peak_key]` (both ends included) of at least one row of `units` with `kind` equal to `event` or `small` [source: cb 3.2, group `rl_rises`] |
| G05 | `rl_large` | 5 | the hour lies in the rising limb of a selected large rise (5.5) |
| G06 | `creek_heavy` | 6 | the hour key lies in `[start_key, peak_key]` of at least one creek-heavy unit (5.3) |
| G07 | `creek_rest` | 6 | the hour is in G04 and not in G06 |
| G08 | `low_water` | 7 | `L < 3000.0` and the hour key lies in NO window `[a, b]` (both ends included) of any of the 225 rows of `units` (all four kinds). Hours that are Little Falls rising are NOT excluded [source: cb 3.2, group `low_water`] |
| G09 | `high_12_20` | 7 | `L >= 12000.0` and `L < 20000.0` |
| G10 | `high_20plus` | 7 | `L >= 20000.0` |
| G11 | `upstream_rising` | 8 | `flowState == "rising"` (the model's own state, from Point of Rocks) and the hour is not G02 |
| G12 | `app_ahead` | 9 | `u >= 1.10 * L` (the product first) and the hour is not G02 |
| G13 | `creek_hours` | 10 | `D >= 0.05 * T1` (the product first) at THIS clock (picked on the outcome side; every table on it says "the change on these hours is large by construction"; `D` is present on every hour of the set) [source: ck 3.2, group `creek_hours`, but evaluated at each clock, see open point 4] |
| G14 | `old_readings` | 11 | the old-reading hours of the set (step 9 of 5.2); reported alone and left out of every reading rule |

Groups overlap; an hour can be in several. The group G03 is the plan's "not Little Falls rising"; G02 and G03 together are G01. G06 and G07 are the plan's "creek-heavy rises, and the rest, side by side". In the files the groups appear in the order G01 to G14; the extra row group `lf_rising_placebo` appears only in `groups.csv` (11.3).

### 5.5 Selected large rises [source: cb 3.2.1]
The rows of `events` with `event_class == "GATE"` and `kept == "1"` (exact strings). 21 rows are expected; 8 belong to the design period (`event_t0 < "2020-01-01 00:00"`, string comparison) and 13 to the test period (check B05). An hour is in the rising limb of a rise when `rl_start <= predTs <= rl_end` after converting `rl_start` and `rl_end` to the `predTs` form (3.1); both ends included. The period of the hour is its own, not the rise's. No hour may lie in two limbs (check B05).

### 5.6 Expected counts of hours (the writer's counts; a different count STOPS the run, checks G001 to G135)
How they were obtained: the writer ran counting scripts in his scratch area (not in the repository) that apply the rules of sections 3 to 5 to the input files (hour sets, groups, periods, accounting steps; no error, share, mean or comparison of any number was computed). The scripts were validated against two earlier studies' sets by comparing hour counts only: the set of check (a) (no hard-flag and no age step) gives exactly the `n` of all 36 target rows of section 9.1 (18 distinct values, for example 4,464 for `lf_rising`, test, central), and the set of check (b) gives exactly the `n` of all 36 target rows of 9.2 (18 distinct values).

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
| `creek_rest` | 2,053 | 2,554 | 2,423 |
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
| `creek_rest` | 2,053 | 2,549 | 2,418 |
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
| `creek_rest` | 2,052 | 2,537 | 2,406 |
| `low_water` | 10,115 | 15,512 | 13,549 |
| `high_12_20` | 10,642 | 7,271 | 7,228 |
| `high_20plus` | 11,623 | 4,480 | 4,459 |
| `upstream_rising` | 6,803 | 7,020 | 6,487 |
| `app_ahead` | 3,432 | 4,363 | 3,939 |
| `creek_hours` | 1,009 | 1,428 | 1,274 |
| `old_readings` | 31 | 179 | 175 |
| `lf_rising_placebo` | 4,292 | 4,410 | 4,138 |

Other counts (checks B05, I01): selected large rises design 8, test 13 (`got` `8:13`); creek-heavy units 17, of them design 3 and test 14 (`got` `17:3:14`); estimate hours with `age_lf_h > 2.0` in the base rows (before any other step) 871 and with `age_lf_h` exactly `2` 713 (information row I01); estimate hours with `age_lf_h` blank 0.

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

## 7. The calibration table by the model's claim (`bands.csv`) [PLAN 7, R5]

For each split `rising` (the hours of G02) and `not_rising` (the hours of G03) of the reading set of a clock, per period (`design`, `test`; no `test_cut`) and clock: the claim of an hour is `r = u / L` (one division of doubles). The **band** of the hour is the number of the edges `0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.0` (the literals, in this order) with `r >= edge` (so a value exactly on an edge belongs to the band that starts at that edge, and `r < 0.9` is band 0; `u <= 0` falls in band 0). Band ids, in order of band 0 to 7: `lt_0.9`, `0.9_1.0`, `1.0_1.1`, `1.1_1.2`, `1.2_1.3`, `1.3_1.5`, `1.5_2.0`, `ge_2.0`. The comparison is `r >= edge` on the quotient, not a product of the edge with `L` (a different rule from G12 and from "capped"; see open point 12).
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

## 8. The reading rules R1 to R5 [PLAN 7, section 16 notes 2 to 5]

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

### 8.4 R4, the two candidates (subjects `C125`, then `F0`)
For a subject `X`, each yardstick (`y1`, `y2`), period, clock (twelve cells): `cond_a` = 1 if the row of `paired.csv` with group `lf_rising` and number `X` has `off_hi` non-blank and `mic(off_hi) < 0` (the candidate is badly off less often than P on Little Falls rising hours, the whole interval below zero), else 0; `cond_b` = 1 if the row with group `all` and number `X` has `mae_hi` non-blank and `mic(mae_hi) < 100000` (on all hours the upper end of the interval of the difference in mean absolute error lies below +0.10 points), else 0; `cell` = 1 if both are 1, else 0. Rows written: for yardstick, for period, for clock, in this order `R4,<X>,cond_a|<yardstick>|<period>|<clock>,<0 or 1>`, then `cond_b|...`, then `cell|...`. Then `R4,<X>,label,<label>`: `qualifies` if all twelve `cell` values are 1, else `does not qualify`. A `blank` interval fails its condition. Qualifying means "a candidate for the check on new rises"; it never means "adjust now".

### 8.5 R5, the owner's claim (calibration by the model's claim)
Read from `bands.csv` (section 7). For each split (`rising`, `not_rising`) and each band above 1.2, in order `1.2_1.3`, `1.3_1.5`, `1.5_2.0`, `ge_2.0`:
- **judged** = 1 if the `n` of the row (split, `design`, `central`, band) is at least 100 AND the `n` of the row (split, `test`, `central`, band) is at least 100 (note 4 of section 16: at least 100 hours in both periods at the central clock), else 0.
- For each of the twelve cells (yardstick `y1`, `y2`; period `design`, `test`; clock `central`, `long`, `short`), on the row (split, period, clock, band): `blank` if its `n` is 0; else `at_or_above_h` if `mic(<y>_median) >= mic(h)` (the written median of `T / L` of the yardstick against the written `h` of that same cell, which is built from that cell's own `r_median`), else `below_h`.
- **band label**: `not judged` if judged is 0; else `the cap holds back a number that was nearer` if all twelve cells are `at_or_above_h`; else `the cap was nearer` if all twelve are `below_h`; else `mixed`. (A cell that is `blank` makes the label `mixed`.)
- **overall label** of the split, over its judged bands: `no band judged` if none is judged; `the cap suppresses` if every judged band has the label `the cap holds back a number that was nearer`; `the cap does its job` if every judged band has the label `the cap was nearer`; else `mixed by band`. The band ids by label are listed.
Rows written, split outer (`rising`, `not_rising`): first for each band in the order above: `R5,<split>|<band>,judged,<0 or 1>`, then the twelve rows `R5,<split>|<band>,cell|<yardstick>|<period>|<clock>,<value>` (yardstick, period, clock in the usual orders), then `R5,<split>|<band>,label,<band label>`; after the four bands: `R5,<split>,overall,<overall label>`, `R5,<split>,bands_holds_back,<band ids joined by ;>`, `R5,<split>,bands_cap_nearer,<...>`, `R5,<split>,bands_mixed,<...>`, `R5,<split>,bands_not_judged,<...>` (band ids in band order, empty field if none). The two splits are read separately; the label is NOT combined across them.

Rows of `readings.csv`: R1 13, R2 26, R3 61, R4 74, R5 122; 296 in all, in the order R1, R2, R3, R4, R5.

## 9. The three stopping checks [PLAN 8]

Each check is on its OWN declared set of hours and is a reproduction of an earlier study's numbers by this study's code. They are computed BEFORE any table is written. A mismatch stops the run: write `checks.csv` only (rows computed so far, result `F` on the failing rows) and report; do not adjust anything. **Tolerance** for all three: counts (`n`, `n_capped`, `n_low`) must be equal as integers; a number written with six decimals must be equal as a written string, or differ by at most 1 in `mic` (one unit of 1e-6; this allows a last-digit difference in parsing); any larger difference fails.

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
The plan says yardstick 2 must equal the creek look's "on every common hour". The creek look wrote no per-hour table except a short listing, so this study reads the check through two things, which the orchestrator may overrule (open point 2):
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

## 10. Checks (`checks.csv`) and the order of work

Columns `id,description,expected,got,result`. `result` is one letter: `P` pass, `F` fail (stops the run), `I` information (never stops; its `expected` is blank). `description` is the id itself, character for character; no other text is written in that column. For a check that counts violations `expected` is `0` and `got` the count; for a check of numbers `expected` and `got` are the values joined by `:`; for the sha rows `<sha256>:<bytes>`. 294 rows after a complete run, in this order (rows not reached after a stop are absent):

| Id | Test (violations unless said) | Expected |
|---|---|---|
| `U01_round` to `U26_accounting` | the unit tests of section 12, one row each; `got` the number of failed toy cases | 0 |
| `S01_sha_shadow_OLD`, `S02_sha_shadow_NEW`, `S03_sha_hourly`, `S04_sha_drh`, `S05_sha_units`, `S06_sha_events`, `S07_sha_boot`, `S08_sha_b5` | SHA-256 and bytes of the files of 2.1, in table order | the table of 2.1 |
| `S09_rows` | data rows of OLD and NEW; `got` `<OLD>:<NEW>` | `130987:130987` |
| `S10_fields` | every data row of OLD has exactly 87 fields and every row of NEW exactly 89 | 0 |
| `S11_header_grid` | each name of 2.2 occurs exactly once in its header; the NEW header equals the OLD header followed by `,clockQ,clockHrs`; `predTs` of every row has the form `dddd-dd-ddTdd:00:00.000Z` and `K` is the previous row's plus 1, first row 367421, last row 498407, in both files | 0 |
| `S12_other_rows` | `hourly` 130,416 data lines of 12 fields, timestamps of the form `dddd-dd-dd dd:00`, strictly increasing, every non-blank `lf_discharge` a number above 0; `drh` 130,987 lines of 2 fields; `units` 225 lines with the header of 2.1 and kinds event 53, small 33, bump 86, recession 53; `events` 87 lines of 47 fields; `boot` 10,000 lines of 100 fields; `b5` 774 lines of 15 fields | 0 |
| `B01_inputs_wellformed` | on every estimate hour of OLD: `predictedCFS`, `rawUnc`, `corrUsed`, `lfCap` non-blank, `lfCap > 0`, `predictedCFS > 0`, `flowState` one of `rising`, `steady`, `falling` (one violation per hour) | 0 |
| `B02_same_hours` | `predTs` of NEW equals that of OLD on every row, and OLD and NEW have an estimate at exactly the same hours | 0 |
| `B03_shown_recomputed` | on every estimate hour of OLD, `rnd(min(u, 1.2 * L))` differs from `predictedCFS` (number equality) | 0 |
| `B04_clock_equal` | on every estimate hour, `clockQ` of NEW differs from `lfCap` of OLD (number equality; the plan takes the clock from `lfCap` of OLD) | 0 |
| `B05_rises` | selected large rises design:test, creek-heavy units, of them design:test, then hours lying in two limbs of selected rises; `got` `8:13:17:3:14:0`; the creek-heavy ids must be exactly those of 5.3 (otherwise `got` is `ids_differ`) | `8:13:17:3:14:0` |
| `G001_...` to `G135_...` | the 135 counts `n` of `groups.csv` (11.3) against the tables of 5.6, in the row order of `groups.csv`; id `G<nnn>_<period>_<group>_<clock>` (for example `G001_design_all_central`); `got` the count, `expected` the table's | 5.6 |
| `BD01_...` to `BD32_...` | the 32 central-clock counts of the table of section 7 (`bands.csv` column `n`), in the order split (`rising`, `not_rising`), period, band; id `BD<nn>_<split>_<period>_<band>` | section 7 |
| `CA01_...` to `CA36_...` | check (a), 9.1; id `CA<nn>_<group>_<period>_<number>_<clock>` | 9.1 |
| `CB01_...` to `CB36_...` | check (b), 9.2; id `CB<nn>_<group>_<period>_<number>_<clock>` | 9.2 |
| `CC01_...` to `CC07_...` | check (c), 9.3, the seven per-hour rows; id `CC<nn>_<clock>_<predTs>` | 9.3 |
| `M01_u_round_near` | information: base rows with `abs((u + 0.5) - floor((u + 0.5) + 0.5)) < 1e-9` (0 included); `got` the count (the writer's count is 0) | blank |
| `M02_cap_near` | information: pairs (base row, `k`), `k` in `1.10, 1.2, 1.25, 1.3, 1.4`, with `abs(u - k * L) < 1e-6` (the writer's count is 0) | blank |
| `M03_band_edge_near` | information: pairs (base row, edge of section 7) with `abs(r - edge) < 1e-9` (the writer's count is 0) | blank |
| `M04_lfrise_margin` | information: base rows with `Row(6)` present and non-blank and `abs(L - 1.10 * lfCap(Row(6))) < 1e-9 * max(1.0, L)` (the writer's count is 24; this is the trap of the product rule, 3.7) | blank |
| `I01_old_readings_total` | information: base rows with `age_lf_h > 2.0` and base rows with `age_lf_h` exactly 2.0, before any other step; `got` `<first>:<second>` (the writer's counts are `871:713`) | blank |

(`CA`, `CB` ids: `<group>` is `all`, `lf_rising`, `rl_large` or `rl_rises`; `<number>` is `P`, `N`, `Y0`, `Y1`; the nn runs in the order of the target tables.) Any `F` stops (write `checks.csv` only).

**Order of work:** (1) unit tests U; (2) the file checks S01 to S08, then read the files, then S09 to S12; (3) B01 to B05; (4) build the sets, groups and accounting, then the G rows; (5) compute the band counts and the BD rows; (6) the three stopping checks CA, CB, CC; (7) only then the tables of section 11 (`cells`, `years`, `paired`, `bands`, `readings`, `groups`, `row_accounting`); (8) the information rows M and I; (9) write `checks.csv` last in a complete run. If any `F` occurs at step (1) to (6), write `checks.csv` only and exit non-zero.

## 11. Output files, formats, order

Conventions: 3.7 (UTF-8, `\n`, `%.6f`, no `-0.000000`, integers plain, missing is the empty field, no timestamps or paths inside any file). Eight files, identical names in `py/` and `r/`, in this order:

1. `row_accounting.csv` (11.2): `scope,step,condition,rows_in,rows_dropped,rows_left`; 60 rows.
2. `groups.csv` (11.3): `period,group,clock,n`; 135 rows.
3. `cells.csv` (6.1): `period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,low10,high10,off10,low25,high25,off25`; 2,772 rows.
4. `years.csv` (6.2): `year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15`; 13,860 rows.
5. `paired.csv` (6.3): `period,group,clock,yardstick,number,n,d_mae,mae_lo,mae_hi,d_off,off_lo,off_hi,n_valid,n_skipped`; 1,728 rows.
6. `bands.csv` (7): `split,period,clock,band,n,r_median,h,y1_mean,y1_median,y1_share_gt12,y2_mean,y2_median,y2_share_gt12`; 96 rows.
7. `readings.csv` (8): `reading,subject,detail,value`; 296 rows.
8. `checks.csv` (10): `id,description,expected,got,result`; 294 rows after a complete run.

Integer columns: `year`, `step`, `rows_in`, `rows_dropped`, `rows_left`, `n`, `n_valid`, `n_skipped`, and the values of the `readings.csv` rows that are counts or 0/1 flags (`n_real`, `n_plac`, `judged`, `cond_a`, `cond_b`, `cell` of R4). Everything else numeric is `%.6f`. The `readings.csv` `value` of a count or flag row is an integer, of a statistic row `%.6f`, of a label or class row the text.

### 11.1 Row order
Never a sort. Every order is the fixed list written in the section that defines the file: periods `design, test, test_cut`; groups G01 to G14 (and `lf_rising_placebo` last, `groups.csv` only); clocks `central, long, short`; yardsticks `y1, y2`; numbers `P, N, Y0, Y1, P_NEW, C125, F0, C110, C130, C140, F1`. Rows of an empty set are still written.

### 11.2 `row_accounting.csv`
Per scope, in the order `central`, `long`, `short`, `placebo_central`, `placebo_long`, `placebo_short`, the ten steps of 5.2 in order (step 0 to 9; `condition` is the name of the table of 5.2, with `creek_placebo_missing` and `y2_placebo_not_positive` in place of steps 5 and 6 in the placebo scopes); step 0 has `rows_dropped` 0 and `rows_in = rows_left = 130987`; `rows_in` of step `k` is `rows_left` of step `k-1`. The `rows_left` of step 9 is the reading set. 6 x 10 = 60 rows. The expected counts are in 5.6.

### 11.3 `groups.csv`
For each period (`design`, `test`, `test_cut`), each group G01 to G14 and then `lf_rising_placebo`, each clock: `n` = hours of the group in that period at that clock (5.4, 5.6). Order: period, group, clock. 3 x 15 x 3 = 135 rows. Rows G001 to G135 of the checks are these rows in this order. (For G14 `old_readings` the hours are the old-reading hours of the set; `lf_rising_placebo` is defined in 5.2.)

## 12. Unit tests (checks `U01` to `U26`; any failed toy case stops the run)

Every toy value was computed in BOTH Python and R floating point by the writer before it was written down; the expected value is what the rule gives, also where a decimal literal would suggest otherwise (`1.10 * 100.0` is `110.00000000000001` in both languages; `1.10 * 1500.0` is `1650.0000000000002`; `1.10 * 1000.0` is `1100.0`; `0.05 * 100.0` is `5.0`). "(1e-9)" means within 1e-9 absolute; written strings are exact.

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

## 13. Statements the report may not make [PLAN 12, carried over from the earlier audits]

The report is written from the files of section 11 and may not say:
1. that a tighter or a looser cap "is better" (a C110 row may not be reported as "a tighter cap is better"; the rows C110, C130, C140, F1 and `P_NEW` are description only, with no reading; `P_NEW` learned against a yardstick next to the central one and is a bracket, not a candidate);
2. that the cap causes the low readings on rises;
3. a one-sided share (only too low, only too high) as a benefit or a harm (the main measure is "badly off", both sides; the shares badly low and badly high are description);
4. anything from the scaled-up creek cases of the creek look (only the measured creek, yardstick 2, is used);
5. anything from the single rise of October 2026;
6. that yardstick 2 (Little Falls later minus the measured creek) is the flow at Great Falls, or that either yardstick is (there is no gauge at Great Falls; ungauged creeks would lower yardstick 2 further, the aqueduct's withdrawal would raise it);
7. anything about the live app's cap from a replay (the replay's Little Falls reading is about an hour old, the live job's 10 to 70 minutes);
8. that a result is a test (both periods are seen by the rule's inputs; the only real test is a later check on rises after 2026-11-09 from the app's own log; the sensitivity period `test_cut` is description only);
9. that any variant should be built, or "adjust now" (qualifying under R4 means "a candidate for the check on new rises" only; no release follows from this study);
10. a judgement of the model from any group picked on the outcome side (G13 `creek_hours`: "the change on these hours is large by construction; it shows how much, not whether"), or from the old-reading group G14 (left out of every reading rule);
11. as findings, the directions that are forced by construction: against yardstick 2 every number's average signed error is higher, its too-high share higher and its too-low share lower than against yardstick 1; with the cap the average is lower than without; `Y1 >= Y0` on every hour; `C110 <= P <= C125 <= C130 <= C140 <= N` and `F0 >= P`, `F1 >= F0`-type orderings hour by hour; the creek part of R3 is positive wherever `Y1` is above `P` (only its size is read);
12. a reading that does not hold in both periods and at all clocks (R1 to R5), or a reading of a single cell, or an average over cells where the rule requires all;
13. that "holds up" (R1, R2) is a design: it says only what was found on this record against these yardsticks;
14. a proposal of a new warning or note on the card; any judgement of a rise by the app's own scoring; any condition scored on a yardstick that a relearned version learned against (these remain dead ends).

The report must lead with the weaknesses stated in the plan's section 0: this is description, not a test; both yardsticks are built on Little Falls (a rule that reads Little Falls now is scored on the same gauge a few hours later); the clocks favour the rule (it carries its rise over the very moment the main yardstick is read, while today's app learned against its own, longer clock); the replay's Little Falls reading is about an hour old, which hurts the rule.

## 15. Open points for the orchestrator

Each point is a place where the plan, its notes or an earlier specification left more than one reading, or where two sources disagree. None is decided silently: the option written into this file is marked "provisional". The orchestrator may overrule any of them before the analysts start; a change of a rule here changes the expected counts of 5.6 and section 7 only where said.

1. **Two wordings for the band label (plan section 7 against note 4 of section 16).** Section 7 of the plan names the two outcomes of a band "the cap holds back a number that was nearer" (median of `T / L` at or above `h`) and "the cap was nearer" (below `h`). Note 4 of section 16 calls the first one "the model was nearer". Options: (a) the plan's section 7 strings; (b) the note's. Provisional: (a), because the overall labels ("the cap suppresses", "the cap does its job") are phrased in the same terms; the strings are in 8.5 and U20, so a change touches only those two places.
2. **Check (c) per hour or through the falls columns.** The plan says yardstick 2 must equal the creek look's "on every common hour". The creek look wrote no per-hour table, only seven listed hours (scenario `floor`). Options: (a) read (c) through the falls columns of check (a) plus the seven listed hours (9.3); (b) add a new reproduction of the creek look's `B2_errors.csv` rows for more groups; (c) ask for a per-hour dump from the creek look's analysts (their code, not their spec). Provisional: (a). Why it is sufficient: this study's set is a subset of the creek look's set, the falls columns are sums over every hour of the creek look's set at six decimals for 36 rows, and an hour dropped differently changes `n`. Why it is not a proof: a compensating pair of differences, or a difference below the sixth decimal of a mean over thousands of hours, would pass.
3. **"In range" for yardstick 2.** Plan section 2: "both yardsticks are present and in range; yardstick 2 is above zero". The range 500 to 500,000 cfs is defined in the earlier studies for Little Falls only; the creek look applies only "`T_falls` above zero" to yardstick 2. Options: (a) range on yardstick 1 only, yardstick 2 above zero (the creek look's rule); (b) also require `T2 >= 500.0`. Provisional: (a). The writer's count of the hours where `0 < T2 < 500` in the reading set is 3 (central), 0 (long), 3 (short), so (b) would drop at most three hours per clock; a change to (b) shifts the counts of 5.6 and 11.2 by those hours.
4. **Group G13 `creek_hours` at each clock or at the central clock only.** The creek look defined it at the central clock and did not recompute it for other clocks; the plan says "Difficult Run at least 5% of Little Falls at the yardstick's time". Options: (a) evaluated at each clock (`D` and `T1` of that clock); (b) at the central clock only, one group for all clocks. Provisional: (a). The central-clock hours of (a) equal (b); the counts of the long and short clocks differ by a few (955 and 1,009 against 962 in the design years).
5. **Groups G06 and G07 (creek-heavy rises and the rest).** The plan: rising limbs of the rises on which Difficult Run made up at least 10% of the volume (the creek look's table), "and the rest". Choices written: (a) the table row `clock = central`, `scenario = floor`; the creek-heavy units are the 17 of 5.3 (3 design, 14 test, the plan's report: 14 of 48 test rises); the table gives the same 17 at the long clock and 20 at the short clock (the three further units `S9`, `S12`, `S71` among them); (b) the rising limb of a unit is `[start_key, peak_key]` of `units` (the clock build's group `rl_rises`), not the window `[a, b]` of the volume table; (c) "the rest" is the hours of G04 that are not in G06, so it includes the limbs of the 8 units with status `short_data` (no usable volume), which are neither heavy nor shown to be light. Alternatives: the clock of the table; the window `[a, b]`; "the rest" restricted to units with `status == "ok"` and `b_ge10 == "0"`. Provisional: (a), (b), (c) as written.
6. **G03 "not Little Falls rising".** Written as the complement of G02 within the reading set, so it includes hours whose `Row(6)` is absent or blank (the 10% test cannot be made there). Alternative: only hours where the test can be made. Provisional: the complement, so that G02 plus G03 is G01.
7. **R3 across the six cells, and the placebo set.** The plan defines the lead, the creek part, the net share and the thresholds (50% and 25%) for a cell, but not the label over the period and clock cells; the owner's notes do not settle it either. Written: all six cells required (as every reading), `not defined` if any cell is undefined (plan: "not defined where the lead against yardstick 1 is zero or below"), `mostly creek water` only if all six are `creek`, `mostly real` only if all six are `real`, else `in between`. Alternatives: judge only the central clock; label by the median cell. Also the placebo: the plan says "built and restricted to its hours as that specification does"; written: the placebo's own reading set (same steps, placebo creek value), group G02 evaluated on the real data, `lead1_plac` computed on the placebo's own hours. The denominator `lead1_real` is the real set's. Thresholds are compared on the written fraction (`0.500000`, `0.250000`).
8. **R5 details.** (a) `r_tilde` and `h` are taken per cell from that cell's own hours (so `h` differs between periods and clocks), and the same `h` serves both yardsticks of a cell; (b) the comparison "at or above" is made on written six-decimal strings, so an exact tie at six decimals counts as at or above; (c) a band with a cell that has no hours is `mixed` (it cannot be all twelve); (d) the 100-hour test counts hours of the reading set at the central clock; (e) the overall label treats a band label `mixed` as mixed; (f) the overall labels `no band judged` (no band reaches 100 hours) is added for completeness; (g) in the file the label "mixed, by band" is written `mixed by band` because the files are unquoted. The writer's expected counts make the bands `1.2_1.3`, `1.3_1.5`, `1.5_2.0` judged and the band `ge_2.0` not judged (65 and 80 hours in the test years) on both splits; that is a count, stated so the orchestrator can see which bands the reading will cover.
9. **R4 margin and strictness.** "+0.10 points" is read as 0.10 percentage points of mean absolute error (the unit of the error in percent); strict (`mic(mae_hi) < 100000`); the "badly off less often" condition is on the 15% line only; a blank interval fails. Alternative: non-strict at 0.10; the 10% and 25% lines also required.
10. **The sensitivity period `test_cut`.** Written as the later years with `predTs < "2026-06-14T00:00:00.000Z"`. The yardsticks read Little Falls up to about 14 hours after the hour, so some hours before the cut read values after it. Paired intervals for `test_cut` are limited to the numbers `Y0`, `Y1`, `C125`, `F0` on the groups `all` and `lf_rising` (the numbers of R1, R2 and R4 on the plan's two groups); the cells table has `test_cut` for every number and group. Alternative: all numbers and groups (adds about 1,000 rows and run time).
11. **Names `design` and `test` for the earlier and the later years.** The plan says neither period is a test; the names are kept only so that the month blocks (85 and 83) and the bootstrap columns are those of the clock build. The report should say "earlier years" and "later years".
12. **Band assignment by a quotient, other rules by a product.** The band uses `r = u / L` compared with the literal edges (the plan's `r = u / L`); the cap and G12 use the product first (`u > 1.2 * L`, `u >= 1.10 * L`). On an hour with `u` exactly at an edge the two forms could in principle disagree in the last bit. The writer's information counts M02 and M03 are 0 (no base row within 1e-6 or 1e-9 of an edge or a cap), so no hour is affected now; the rule is written as the plan states it.
13. **The count of old-reading hours.** The plan quotes 871 hours with a Little Falls reading more than 2 hours old (the auditor's count over all estimate hours of both periods). The writer reproduces 871 over the base rows, but in the set of this study (after yardstick, hard-flag and burn-in steps) group G14 holds 273, 140 and 210 hours at the central, long and short clocks (design plus test). The report must quote the set's numbers. "More than 2 hours" is strict: 713 base rows with an age of exactly 2.0 stay in the reading set.
14. **Hard flags of the NEW file.** The plan's one set drops hours hard-flagged in the OLD file only; the bracket number `P_NEW` is therefore scored on hours that NEW may have hard-flagged. Alternative: also drop hours hard-flagged in NEW (the clock build's rule), which would make the sets differ from check (a)'s and from the plan's text. Provisional: OLD only, NEW read for check (b) only.
15. **The per-year table.** The plan says "one table per year"; written as the measures at the main line (15%, no 10% and 25% sensitivity columns) for every group, clock, yardstick and number (13,860 rows). Alternative: only the groups `all` and `lf_rising`, or only the numbers of the readings, which is a small file.
16. **`Y1` on the long and short clocks.** `Y1` carries the rise over `clock0 + a` with the central clock on all three clocks (the clock build's rule: one fixed estimator judged on three yardsticks), so its horizon matches the central yardstick only; this is a stated weakness of the plan (section 0.3), not changed here.
17. **Tolerance of the stopping checks.** The plan asks for "the tolerance" without a value. Written: counts exact; six-decimal values equal as strings or at most 1e-6 apart (the earlier files were written to six decimals). A stricter exact-string rule would stop on a one-unit difference of a last digit that is a parsing difference between languages.
18. **Number of draws and cost.** The bootstrap uses all 10,000 draws of the uniforms file, as the clock build does (the creek look used 2,000). With 1,728 paired rows and two statistics each, the Python driver may need up to an hour; the allowed shortcut of skipping `c_j = 0` is identical in value.
19. **The counts are the writer's, not independently checked.** The counting scripts reproduce the hour counts of two earlier studies exactly (5.6), which supports the set, group and clock code, but the counts of the new rules (age, hard flag, G06 to G13, placebo, bands) have only the writer's own count behind them; the specification review and the analysts' checks G001 to G135 and BD01 to BD32 are their test.
