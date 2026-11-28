# Analysis specification: the water that joins below Great Falls, and the truth at Little Falls (version 1.2)

Version 1.2, 2026-11-28, written BEFORE any analyst started. Versions 1.0 and 1.1 are kept as `ANALYSIS_SPEC_v1.0.md` and `ANALYSIS_SPEC_v1.1.md`; the changes are listed in section 16 (from the independent review `SPEC_REVIEW.md`, all findings accepted by the orchestrator). Nothing in this file is a result. It defines computations and states no expectation about what any number will show. Every count it quotes is a count of rows or files (data coverage), never a count of a result.

Authority: `PLAN.md` of this folder (version 2, approved by the owner on 2026-11-28, section 12 of the plan), sections 2, 3, 4 and the rulings of section 10. The audit `PLAN_AUDIT.md` is read only for its finding F8 (twelve definitions to settle); none of its rough counts is used here. This file adds no analysis that the plan does not name and drops none that it names. Where the plan allows more than one reading, the choice is in section 14 (open points for the orchestrator).

This is ANALYSIS ONLY. Nothing in the app changes. No `k`, lag, clock or share computed here is a proposal for the estimate, the learning or the scoring.

Two analysts, one in Python (standard library) and one in R (base), work from THIS FILE and the data files of section 1.1 ONLY. They cannot see each other. The aim is output files that are byte for byte identical (section 12). Every number must agree within 0.01.

Where a rule is reused from the clock build's specification it is marked `[source: cb <section>]`. `cb` = `analysis/clock_build_2026-11-27/ANALYSIS_SPEC.md` (version 1.2) together with its `ANALYSIS_SPEC_CLARIFICATIONS.md` (C1, C2). The analysts cannot read that file; the text here is the whole rule.

**The weak spot, stated first (the report leads with it).** There is no gauge at Great Falls. Of the land between the falls and the Little Falls gauge, only Difficult Run (57.8 square miles) and Dead Run (2.05) have a flow gauge. Every case beyond the measured creek is a SCENARIO OF AREA, not a bound on water: per square mile, neighbouring gauged creeks shed very different amounts in one storm. The floor scenario (`k = 1.0`, the measured creek alone, measured up to its timing) is the result that can be trusted most. The checks that can fail (section 4.6, 6.5, 7.8) can throw a scenario out; a scenario thrown out is reported as refuted and is part of no range.

## 0. Conduct (rules for the analysts) [source: cb 0, adapted]

1. Read only: this file and the input files of section 1.1. Do NOT read `PLAN.md`, `PLAN_v1.md`, `PLAN_AUDIT.md`, `FACTS.md`, nor any other file in the folder `analysis/creek_look_2026-11-27/` except this file and the files named in 1.1. Do not read the clock build's folder, the replay tool, any other tool or study folder, or anything in the other analyst's folder (`py/` or `r/`).
2. Write ONLY into your own folder: `analysis/creek_look_2026-11-27/py/` (Python) or `analysis/creek_look_2026-11-27/r/` (R). No network. No installs.
3. If a definition does not compute (a column is missing, a count differs, a rule is silent or contradicts itself), STOP and report. Do not improvise. Where this file is silent on a small point, make the most literal and simplest choice and write it in `REPORT.md` under "Judgment calls". A check that fails stops the run (section 11); never work around it, never bend a rule to make a number come out.
4. You state no opinion on what any number means. Every number is computed mechanically and written to a file. No label other than the ones defined here is written anywhere.
5. Write `REPORT.md` in your folder with the headings `## What was run`, `## Row counts`, `## Judgment calls`, `## Deviations from the specification`, `## Checks`; and a short `README.md`.
6. One command rebuilds all your outputs from the raw files: `python3 -I py/run_all.py` or `Rscript --vanilla r/run_all.R`, run from the folder `analysis/creek_look_2026-11-27/`. One driver script each: `py/run_all.py` (a single file) and `r/run_all.R`. Each driver writes its files into its own folder.
7. If a stopping check fails, only `checks.csv` is written (section 9.2) and the run exits with a non-zero status.

## 1. Environment and inputs

### 1.0 Environment [source: cb 1.0]
- Python 3 (as installed), standard library only (no numpy, no pandas), run as `python3 -I script.py`. Never `sum()`, `math.fsum`, `statistics.*` (see 2.2). `hashlib` and `csv` are allowed.
- R 4.5.2 (`/opt/homebrew/bin/Rscript`), base R only (packages base, stats, utils; the package `tools` only for `tools::sha256sum` and `tools::md5sum`). Run as `Rscript --vanilla r/run_all.R`. First line of the script: `Sys.setlocale("LC_COLLATE", "C")`.
- Do not use `round()` in either language anywhere in the rules (R rounds halves to even). The only rounding is `floor(x + 0.5)`.
- Python reads CSV with the `csv` module and `newline=''`; strip a trailing `\r` if present (the files use `\n`). R reads the shadow file with `read.csv(header = TRUE, colClasses = <named vector: "character" for the columns of 1.2, "NULL" for all others>, quote = "", comment.char = "", na.strings = character(0), stringsAsFactors = FALSE)`, then converts numbers itself with `as.numeric`. Use vectors, not row loops over a data frame. To count the fields per line use `count.fields(path, sep = ",", quote = "", comment.char = "", blank.lines.skip = FALSE)` (it includes the header line, which is not a data row). Read the other CSV files with `readLines`; split a CSV line with `strsplit(line, ",", fixed = TRUE)` after appending one sentinel character to the line (`strsplit` drops a trailing empty field); a blank field must stay a blank field and the field count must be exact.
- Blank = the empty string = missing. Never turn a blank into 0. Files are unquoted; no field contains a comma.
- **R index trap:** a vector index of 0 or a negative index does not mean "missing" in R. Every look-up of a row `k` hours earlier, of an hourly value, and of an event reading goes through ONE function that returns "absent" when the key or index is outside the array.
- In R every hour key, epoch millisecond, `tau`, `lo0` and `dueMs` is a double (exact below 2^53); never `as.integer` or the `L` suffix for them. An hourly map is a numeric vector indexed by `epoch_ms / 3600000 - K0h + 1` (with `K0h` the hour key of the first stamp of that file), never a named vector or an environment keyed by `as.character`. The vector holds NA for hours absent from the file and for blank values. Every look-up goes through one function that returns missing for an index below 1, above the length, or NA.
- A time is a double number of epoch milliseconds in every formula. Literals such as `3600000.0` are doubles. Every expression is evaluated in the order and with the parentheses written here.

### 1.1 Input files (paths relative to `analysis/creek_look_2026-11-27/`)

SHA-256 and byte size, checked FIRST by both analysts (checks S01 to S08; S09 is the MD5 of the log extract): stop on any difference.

| Id | Role | Path | Bytes | SHA-256 |
|---|---|---|---|---|
| hourly | hourly record (Little Falls, Seneca, Broad Run, others) | `../rising-limb-travel-backtest/hourly_backtest_data_v39.csv` | 10133893 | `d1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f` |
| drh | Difficult Run hourly | `../clock_study_2026-11-27/data/difficult_run_hourly.csv` | 2879671 | `fc35a7fc5440823b04cfb287e52d212cc48eef6e7b69489ec8901f1cea17f4e0` |
| shadow | replay of today's app, run OLD | `../onset_correction_2026-11-25/replay_L/shadow_L.csv` | 109952178 | `dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba` |
| units | clock study's rises | `../clock_study_2026-11-27/py/units.csv` | 27619 | `9f912c545d4645b870749a1169dc82a8b08984e412d863a74fd368738040b883` |
| boot | resampling draws | `../onset_correction_2026-11-25/tools/boot_uniforms.csv` | 13000392 | `71d75af9b10c1ba4d3d9492f0e07d17497a35e01d3568d9b3ed8ab8fe528d515` |
| event | event readings, ten series (UTC) | `data/event_15min.csv` | 336465 | `90b801c07aad970ca2ffa2208ec07dd91d460bf4f1de29340c16d751cb0a720b` |
| ticks | the app's log for the event (64 hourly runs) | `data/tick_log_event.csv` | 17320 | `4b1ac17634482b3b0f7abc6b7b2c5616deaed2b8037feba5225fb09ae0104adf` |
| events | the rise list (needed only to pick the large rises, 3.2.1; added by the specification writer, open point 1) | `../rising-limb-travel-backtest/rising_limb_events_python_v39.csv` | 24205 | `978c6c2f98a522ad98ff54cd3f172df534ed2a4c552a29490739ba0f5d7cac44` |

The MD5 of `ticks` is `46c312dc79d5f436d03cbe0561cb6df8` (equal to the MD5 computed in the database; length 17,320 characters). The file `data/tick_log_event.sql` describes the columns and is not an input. The files `data/fetch_event.py` and `data/raw/` are not read.

Facts of the files (checked by S10 to S28):
- `shadow`: 130,987 data rows, 87 columns, one row per hour from hour key `K0 = 367421` (2011-12-01T05) to `K1 = 498407` (2026-11-09T23), file order, LF line ends. 129,534 rows have an estimate (3.1).
- `hourly`: 130,416 data rows, 12 columns, header `timestamp,por_now,por_lagged,ef_stage,lf_discharge,lf_stage,water_temp_c,monocacy,goose,broad_run,seneca,travel_time_h`. `timestamp` has the form `YYYY-MM-DD HH:MM` (minutes `00`), UTC, start of the hour. 571 hours of the grid from 2011-12-01 05:00 to 2026-11-09 23:00 have no row.
- `drh`: header `timestamp,dr_discharge`; 130,987 data rows, one for every hour from 2011-12-01 05:00 to 2026-11-09 23:00, none absent; 1,136 blank `dr_discharge` (1,102 before 2020-01-01 and 34 from 2020-01-01); minimum 3.0.
- `units`: 225 data rows, header `unit_id,kind,event_id,cluster,onset_key,peak_key,start_key,a,b,n_hours,q,qclass,period,lf_start,lf_peak,share_lower,share_upper,share_whole,dr_fallback`; kinds `event` 53, `small` 33, `bump` 86, `recession` 53. `period` has the two values `pre2020` and `from2020`.
- `boot`: 10,000 data rows, columns `u1`..`u100`, every cell a 12-digit zero-padded integer.
- `event`: header `time_utc,site,parameter,value,qualifier`; 8,654 data rows; `time_utc` has the form `YYYY-MM-DD HH:MM` (UTC); ten series, each a (`site`,`parameter`) pair, listed in 1.2; qualifier `P` on every row; within a series the rows are in ascending time with no duplicate time.
- `ticks`: header `tick,lf_q,lf_qT,por_q,por_qT,ef_h,ef_hT,dr_q,dr_t,dr_why,sen_q,br_q,goose_q,mono_q,raw_cfs,corr_c,corr_unc,corr_bin,corr_st,ceil_lim,ceil_bound,final_cfs,trv_gf2lf,trv_stop,trv_t,due,slot,out,ver,adv_ef,adv_lfr,adv_lfe` (32 columns); 64 data rows in ascending `tick`, from `2026-11-25T12:01:02.013Z` to `2026-11-28T03:01:01.661Z`. `lf_qT`, `dr_t` are epoch milliseconds (integers); `tick` and `due` have the form `YYYY-MM-DDTHH:MM:SS.mmmZ`; `ceil_bound` is the text `true` or `false`.

### 1.2 Columns used
- `shadow` (names exact, case sensitive, each exactly once; all read as text, numbers converted by the analyst): `predTs, predictedCFS, rawUnc, corrUsed, lfCap, lfQ, truthDependentHard`. Numbers (64-bit floating point; Python `float(s)`, R `as.numeric(s)`): `predictedCFS, rawUnc, corrUsed, lfCap`. `lfQ` and `truthDependentHard` are read only for checks B01 and I01.
- `hourly`: column 0 `timestamp`, column 4 `lf_discharge`, column 9 `broad_run`, column 10 `seneca`.
- `drh`: column 0 `timestamp`, column 1 `dr_discharge`.
- `units`: `unit_id, kind, start_key, peak_key, a, b, period, share_lower`.
- `events`: `event_id, event_t0, event_class, rl_start, rl_end, kept` (names exact; read as text). 87 data rows, 47 columns; `event_t0`, `rl_start`, `rl_end` have the form `YYYY-MM-DD HH:MM`.
- `event`: all columns. The ten series, in the order used for output (ascending `site`, then `parameter`, as text):

| Key | site | parameter | Name | Used in the analysis |
|---|---|---|---|---|
| s1 | 01638500 | 00060 | Point of Rocks flow | A4 only |
| s2 | 01643000 | 00060 | Monocacy flow | A4 only |
| s3 | 01644000 | 00060 | Goose Creek flow | A4 only |
| s4 | 01644148 | 00065 | Edwards Ferry stage | A4 only |
| s5 | 01644280 | 00060 | Broad Run flow | A3, A4 |
| s6 | 01645000 | 00060 | Seneca Creek flow | A3, A4 |
| s7 | 01646000 | 00060 | Difficult Run flow (`DRev`) | A1 to A5 |
| s8 | 01646305 | 00060 | Dead Run flow (`DEADev`) | A1 (Dead Run shape), A3, A4, A5 |
| s9 | 01646500 | 00060 | Little Falls flow (`LFev`) | A1 to A5 |
| s10 | 01646500 | 00065 | Little Falls stage | A4 only |

- `ticks`: `tick, lf_q, lf_qT, dr_q, dr_t, corr_unc, ceil_lim, ceil_bound, final_cfs, due` (text, converted by the analyst); the other columns are not used.

## 2. Basic functions

### 2.1 Time [source: cb 2.1]
All times are UTC. `predTs` of `shadow` has the fixed form `YYYY-MM-DDTHH:00:00.000Z` (24 characters). Period tests use string comparison with the boundary strings of 3.1.
- **Hour key** `K(s) = days_from_civil(Y, M, D) * 24 + HH`, integers, from the characters `Y = s[0:4], M = s[5:7], D = s[8:10], HH = s[11:13]` of any of the forms `YYYY-MM-DDTHH...` and `YYYY-MM-DD HH:MM`: `y = Y - (M <= 2 ? 1 : 0); era = y // 400; yoe = y - era * 400; doy = (153 * (M + (M > 2 ? -3 : 9)) + 2) // 5 + D - 1; doe = yoe * 365 + yoe // 4 - yoe // 100 + doy; days = era * 146097 + doe - 719468` (floor division on integers; Python `//`, R `%/%`). Test values: `K(2020-01-01T00) = 438288`, `K(2012-12-01T00) = 376200`, `K(2019-12-31T23) = 438287`, `K(2026-11-09T23) = 498407`, `K(1970-01-01T00) = 0`.
- **Epoch milliseconds** of a time string `YYYY-MM-DDTHH:MM:SS.mmmZ`, `YYYY-MM-DD HH:MM` (then `SS = 0`, `mmm = 0`) = `(days * 86400 + HH * 3600 + MM * 60 + SS) * 1000 + mmm` (integer). Epoch ms of `predTs` = `K * 3600000`. Epoch ms of an hour key `h` = `h * 3600000`.
- **Time to text** (only for the columns that hold a time): `r = floor(x + 0.5)` (integer milliseconds), `days = r // 86400000` (floor division), `rem = r - days * 86400000`; `HH = rem // 3600000`, `MM = (rem % 3600000) // 60000`, `SS = (rem % 60000) // 1000`, `mmm = rem % 1000`; the civil date from `days` by `z = days + 719468; era = z // 146097; doe = z - era * 146097; yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365; y = yoe + era * 400; doy = doe - (365 * yoe + yoe // 4 - yoe // 100); mp = (5 * doy + 2) // 153; d = doy - (153 * mp + 2) // 5 + 1; m = mp + (mp < 10 ? 3 : -9); y = y + (m <= 2 ? 1 : 0)`. Written `YYYY-MM-DDTHH:MM:SS.mmmZ`, every field zero padded (year 4, others 2, `mmm` 3).
- **Month index** of an hour = `(Y * 12 + M) - (2012 * 12 + 12)` for design hours (0 to 84, `B = 85` blocks) and `(Y * 12 + M) - (2020 * 12 + 1)` for test hours (0 to 82, `B = 83`).

### 2.2 Sums, means, medians, percentiles [source: cb 2.2]
- **Sums:** `s = 0.0`, then `s = s + x` for each term in the stated order (hours in file order, grid points in time order, unless said otherwise). Python: explicit loop. R: explicit loop, or `sum()` on a plain double vector in that order (never `mean()`, `%*%`, `crossprod`, `colSums`, `rowSums`; this holds on arm64 macOS, where R's `sum()` accumulates in plain doubles; on another machine use the loop). A mean is that sum divided by the count. Counts are exact integers. A measure over an empty set is blank.
- **Median** of `n >= 1` numbers: sort ascending `x[0..n-1]`; odd `n`: `x[(n-1)/2]`; even `n`: `(x[n/2 - 1] + x[n/2]) / 2.0`.
- **Percentile** `p` of `m >= 1` numbers: sort ascending `x[0..m-1]`; `pos = (m - 1) * p` (double), `i = floor(pos)`, `frac = pos - i`, value = `x[i] + frac * (x[i + 1] - x[i])`; if `i + 1 > m - 1` the value is `x[i]`. By hand in both languages. The percentiles used: `0.90`, `0.99` (B1) and `0.025`, `0.975` (the intervals of B2). The literals are parsed by the language.
- **mic** [source: cb 8.1]: the written six-decimal string with the decimal point removed, read as an integer in units of 1e-6 (`"0.500000"` gives 500000, `"-0.020000"` gives -20000); a written `-0.000000` is first normalised to `0.000000`. In R read the digit string with `as.numeric`, not `as.integer`. Used by the label rule (8.3) and check B11.

### 2.3 An hourly series read at a time [source: cb 2.3; the replay tool's `interpAt`]
An **hourly map** `map` takes the epoch ms of the start of an hour to a number. There are three maps: `LFmap` (from `hourly`, column `lf_discharge`), `DRmap` (from `drh`, column `dr_discharge`), and, for check B5 only, `SENmap` and `BRmap` (from `hourly`, columns `seneca` and `broad_run`). Parse each file: read the whole file as text, remove leading and trailing whitespace, split on `\n`, first line header, split every line on `,`. For every data line with a non-blank value: `map[epoch ms of timestamp] = float(value)`. Blank values are not in the map (no gap is filled). Then for a time `tau` (epoch ms, any double):
```
lo0 = floor((tau - CENTER) / HOUR) * HOUR       (HOUR = 3600000.0 ; CENTER = 1350000.0 ; double floor of the double quotient)
cLo = lo0 + CENTER ; cHi = lo0 + HOUR + CENTER
lo = map[lo0] (or missing) ; hi = map[lo0 + HOUR] (or missing)
if lo and hi present:                         v = lo + (hi - lo) * ((tau - cLo) / HOUR)
else if lo present and (tau - cLo) <= HOUR:   v = lo
else if hi present and (cHi - tau) <= HOUR:   v = hi
else:                                         missing
```
Hourly values are placed at the start of the hour plus 22.5 minutes; between two present neighbours the value is linear; with one neighbour missing the other is used if it lies within one hour of `tau`; with none the value is missing. This function is written `H(map, tau)`. `LF(tau) = H(LFmap, tau)`, `DR(tau) = H(DRmap, tau)`. The Little Falls value is **in range** when `v >= 500.0` and `v <= 500000.0`.

### 2.4 An event series read at a time (the event only)
A series of `event` is a list of readings `(r_j, v_j)`: `r_j` = epoch ms of `time_utc`, `v_j` = `float(value)`, ascending. Reading a series `S` at the time `x` (double), written `E(S, x)`:
```
if x equals some r_j exactly:                        v = v_j        (also when that reading borders a gap)
else if x < r_first or x > r_last:                   missing        (no extrapolation, ever)
else with r_j < x < r_(j+1) the two neighbours:
     if (r_(j+1) - r_j) > 3600000.0:                 missing        (a gap of more than 60 minutes is not bridged)
     else:  v = v_j + (v_(j+1) - v_j) * ((x - r_j) / (r_(j+1) - r_j))
```
`LFev(x)`, `DRev(x)`, `DEADev(x)` are `E` of the series s9, s7, s8 of 1.2. Only the flow series (parameter `00060`) are used as values; stage series appear only in A4. The only gap in the event data of more than 15 minutes is one 30 minute gap in the Edwards Ferry stage (not used as a value), so the rule never bridges anything in practice; it is written so that a different file stays defined.

### 2.5 The clock, the timing and the below-falls water B

**The clock** [source: cb 4]: for the Little Falls flow `Q` the estimate holds,
```
Qc    = min(max(Q, 1400.0), 20000.0)
clock = 98.2 * pow(Qc, -0.3935)            hours   (Python: 98.2 * (Qc ** -0.3935); R: 98.2 * Qc^-0.3935)
central: c = clock ;  long: c = 1.23 * clock ;  short: c = 0.30 * clock
```
Ids: `central`, `long`, `short`, in that order. On the record `Q = lfCap` of the OLD shadow row of the estimate hour (3.1; `lfCap` and `lfQ` are equal as text on every estimate hour, check B01). On the event `Q = lf_q` of the log row of the run.

**The truth time:** `tau = t + c * 3600000.0`, with `t` the epoch ms of the estimate (record: `predTs`; event: `tick`, with its seconds and milliseconds). No rounding, no staircase, no 11 minutes. In A1 there is a fourth clock `app` (6.1): `c = (dueMs - t) / 3600000.0` and `tau = dueMs`.

**The timing of the two parts** (tied to the clock):
```
fDR  = 7.3 / 9.1 ;  fN = 2.3 / 9.1                       (double quotients)
lagDR = (fDR * c) * 3600000.0 ;  lagN = (fN * c) * 3600000.0       (milliseconds)
xDR = tau - lagDR ;  xN = tau - lagN
```
(9.1 miles Great Falls to the gauge; 7.3 miles from the mouth of Difficult Run; 2.3 miles from the mouth of Cabin John Creek.)

**The three scenarios of `k`** (scenarios of AREA, never a bound on water): `floor` `k = 1.0` (the measured creek alone, measured up to its timing), `central` `k = 2.0` (about 116 square miles), `ceiling` `k = 2.25` (130 square miles, which includes some land above the falls and is good to about 10 square miles either way). Ids: `floor`, `central`, `ceiling`.

**The below-falls water `B`** at the truth time, from a creek function `F` (record: `F = DR`; event: `F = DRev`; placebos: 4.4):
```
scenario floor (k = 1.0):         B = F(xDR)                                   (the N part is not evaluated: a missing N value does not matter)
scenario central, ceiling:        B = F(xDR) + (k - 1.0) * Nf(xN)              (B is missing if either value is missing)
```
`Nf` is the function of the creeks without a gauge: on the record `Nf = F` (Difficult Run's own flow); on the event `Nf = F` in the main view and `Nf = Ndead` in the second view (6.2). `B` is missing when a needed value is missing.

**Sensitivity: one fixed lag** (version 1 timing): for a lag `L` in hours (`1`, `3`, `5`), at the central clock only, `x = tau - L * 3600000.0`, and `B = F(x)` for `k = 1.0`, `B = F(x) + (k - 1.0) * F(x)` for `k = 2.0`. Case ids `L1_k1`, `L1_k2`, `L3_k1`, `L3_k2`, `L5_k1`, `L5_k2`, in that order.

**Case ids.** The nine main cases are `<clock>_<scenario>`: `central_floor, central_central, central_ceiling, long_floor, long_central, long_ceiling, short_floor, short_central, short_ceiling` (clock is the outer loop). The fifteen record cases are these nine, then the six sensitivity cases. A **source** is `real` (F = DR), `p1` or `p2` (4.4). Source is the outermost loop wherever it appears.

### 2.6 The two truths, errors, classes [source: cb 2.5 and 4]
- `T_LF = LF(tau)` (the Little Falls flow at the truth time) and `T_falls = T_LF - B` (the flow at the falls).
- `shown` = `predictedCFS` of the OLD row (what the page shows, after the correction and the cap). `u = rawUnc - corrUsed` (one subtraction), `L = lfCap`; `precap = floor(u + 0.5)` (the number before the cap: what would be shown without the cap). The hour is **capped** when `u > 1.2 * L` (strict; `1.2 * L` one multiplication). `floor(x + 0.5)` is the only rounding (halves go up, negative halves too). On the event `shown = float(final_cfs)`, `precap = float(corr_unc)`, `capped = 1` when `ceil_bound == "true"` and 0 when `"false"`, `ceil_lim = float(ceil_lim)`.
- `err(x, T) = ((x - T) / T) * 100.0` (percent; "points" are percentage points). **Badly low**: `err <= -15.0`. **Badly high**: `err >= 15.0`. **Within**: neither. `e_lf = err(number, T_LF)` and `e_falls = err(number, T_falls)`, for `number` = `shown` or `precap` ("the number", column `number` with the values `shown`, `precap`).
- **The floor, per row.** `m24(tau)` is the lowest Little Falls value of the 24 hours before the truth time. Record: with `q_hi = floor((tau - 1350000.0) / 3600000.0) * 3600000.0`, the 24 keys `q_hi - j * 3600000.0` for `j = 0, ..., 23` (their placed times `q + 1350000.0` lie in the half-open interval `(tau - 86400000.0, tau]`), and `m24` is the least `LFmap[q]` over the keys that are present; no key present gives `m24` missing. Event: the least `v_j` over the readings of the series s9 (`LFev`) with `tau - 86400000.0 < r_j` and `r_j <= tau` (raw readings, not interpolated); none gives missing. **Floor state** of a row with a `T_falls`: `ok` if `m24` is present and `T_falls >= m24`; `break` if `m24` is present and `T_falls < m24`; `unknown` if `m24` is missing. A row with `T_falls <= 0.0` is `impossible`; a row without `T_falls` is `na`. A row whose state is not `ok` can never count as "explained" (7.5). `T_LF < m24` is the **LF-also-below** property of a row (on a falling river `T_LF` itself lies below the lowest value of the 24 hours before, so a break there is not caused by `B`; the count of such breaks is reported beside).
- **Impossible rows:** a row with `T_falls <= 0.0` is left out of every error statistic and of every set (5.1), counted, and listed (7.9).


## 3. Rows, periods, groups

### 3.1 Rows, estimate hours, periods [source: cb 3.1 and 2.4]
`shadow` has one row per hour from `K0 = 367421` to `K1 = 498407` in file order (check S12). The row `k` hours earlier, `Row(k)`, is the row whose hour key is `K - k`; found by key, never by position; if no such row exists it is "absent".

**Has an estimate** (an "estimate hour"): `predictedCFS`, `rawUnc` and `corrUsed` are all non-blank. 129,534 rows have an estimate (check B03).

**Periods**, by `predTs` of the hour of the estimate (string comparison):

| Name | Condition |
|---|---|
| burnin | `predTs < "2012-12-01T00:00:00.000Z"` (not used in any table; its rows are used only as `Row(6)` for the groups `lf_rising` and `falls_rising`) |
| design | `"2012-12-01T00:00:00.000Z" <= predTs < "2020-01-01T00:00:00.000Z"` (2012-12 to 2019), shown beside |
| test | `predTs >= "2020-01-01T00:00:00.000Z"` (the file ends 2026-11-09T23), in front |

Every table has the period in its key; the order is `design`, `test`. Periods are always those of the estimate, not of the truth time.

The **base set** is the estimate hours of the periods design and test, in file order: 60,663 design hours and 60,120 test hours (check B03).

### 3.2 The groups
Group membership is decided on the OLD shadow row `i` of the hour (`L = lfCap`), once, from the REAL data (never from a placebo, never from a scenario other than the one named). Seven groups, in this order (an eighth, `rl_large_shareunk`, appears only in `groups.csv`):

| # | Name | Rule |
|---|---|---|
| 1 | `all` | every hour of the base set (then limited by the set rules of 5.1) |
| 2 | `lf_rising` | `Row(6)` exists, its `lfCap` is non-blank, and `L >= 1.10 * lfCap(Row(6))` (the product first, then the comparison; the literal `1.10`) [source: cb 3.2] |
| 3 | `falls_rising` | the central clock, central scenario `T_falls` (written `Tc(i)`, 4.3) is defined for the hour and for `Row(6)`, and `Tc(i) >= 1.10 * Tc(Row(6))` (the product first). This is the second view of "rising", picked on the flow at the falls instead of on a reading that the creek water itself raises |
| 4 | `creek_hours` | the central clock: `T_LF` present and in range, `DR(xDR)` present, and `DR(xDR) >= 0.05 * T_LF` (the product first). Free of `k`: it uses the measured creek alone. The change on these hours is large by construction |
| 5 | `rl_large` | the hour lies in the rising limb of a selected large rise (3.2.1) |
| 6 | `rl_large_creekfed` | as 5, and the creek share of that rise is above 0.15 (3.2.2) |
| 7 | `rl_large_notcreek` | as 5, and the creek share of that rise is defined and not above 0.15 |
| (8) | `rl_large_shareunk` | as 5, and the creek share of that rise is blank or the rise has no unit |

Groups overlap; an hour can be in several. Group 3 and group 4 are defined with the central clock and the real source and are NOT recomputed for other clocks, scenarios or sources.

#### 3.2.1 Selected large rises [source: cb 3.2.1]
The rows of `events` with `event_class == "GATE"` and `kept == "1"` (exact strings). 21 rows are expected; 8 belong to the design period (`event_t0 < "2020-01-01 00:00"`, string comparison) and 13 to the test period (check G13). An estimate hour is in the rising limb of a rise when `rl_start <= predTs <= rl_end` after converting `rl_start` and `rl_end` to the `predTs` form (`2015-06-20 12:00` becomes `2015-06-20T12:00:00.000Z`); both ends included. The period of the hour is its own, not the rise's. No hour may lie in two limbs (check G14).

#### 3.2.2 The creek share of a rise [source: cb 3.2.2]
The unit of a selected rise is the row of `units` whose `unit_id` equals the text `E` followed by the rise's `event_id`. The share used is the column `share_lower` as written in `units` (6 decimals), parsed as a number. A rise is **creek-fed** when `share_lower > 0.15` (strict), **not creek-fed** when it is defined and `<= 0.15`, and **unknown** when it has no unit or `share_lower` is blank. (Limit, for the report: the lower leg of the clock study includes Seneca and Broad Run, which join above Great Falls; "creek-fed" here is not "fed below Great Falls".)

#### 3.2.3 Expected group counts (data coverage; reused from the clock build; a different count STOPS the run)
Counts of the base set by group, before any truth is needed (checks G01 to G12): `all` 60,663 design and 60,120 test; `lf_rising` 4,428 and 4,514; `rl_large` 275 and 452; `rl_large_creekfed` 167 and 159; `rl_large_notcreek` 108 and 293; `rl_large_shareunk` 0 and 0. Selected rises: 8 design and 13 test; creek-fed 5 and 5; not creek-fed 3 and 8; unknown 0 and 0 (check G13, `got` `8:13:5:5:3:8:0:0`). The groups `falls_rising` and `creek_hours` have no expected count.

## 4. The record: what is computed for every estimate hour

### 4.1 Per estimate hour and clock
For every estimate hour `i` of `shadow` (all periods, burn-in included, because `Row(6)` and the group `falls_rising` need them) and each clock `kappa` in `central, long, short`:
```
Q = lfCap(i) ; t = epoch ms of predTs(i) ; c, tau, xDR, xN from 2.5
LFt = LF(tau) ; LFt_ok = (LFt present) and (500.0 <= LFt <= 500000.0)
DRpart = DR(xDR) ; Npart = DR(xN)
B per scenario or lag case, per source (2.5, 4.4, 4.5)
m24 = m24(tau)       (2.6; from LFmap)
```
Values are computed lazily if the analyst prefers, with identical results. A missing value stays missing; nothing is filled.

### 4.2 The sets and the accounting steps
For a source and a case (clock `kappa` with a scenario, or a fixed-lag case) the hours of the base set go through these steps, in this order; each hour meeting a condition is dropped and later conditions see only the hours left. These steps are the rows of `row_accounting.csv` (10):
- 0 `read`: all 130,987 rows of `shadow`;
- 1 `no_estimate`: the row has no estimate;
- 2 `burn_in`: the period is burn-in;
- 3 `lf_truth_missing`: `LFt` missing;
- 4 `lf_truth_out_of_range`: `LFt` present and outside 500.0 to 500000.0;
- 5 `b_missing`: `B` missing (a needed creek value is missing);
- 6 `t_falls_not_positive`: `T_falls = LFt - B` is at most 0.0 (these are the impossible rows).
The hours left after step 6 are the **set** of the case. The hours left after step 5 are the **B set** of the case (used for B1 and B4, where `B` is judged against `T_LF` and `T_falls` is not needed). A set or B set limited to a group is the intersection with the hours of the group (3.2). Both sets are in file order.

### 4.3 The central `T_falls` of an hour, `Tc(i)`
`Tc(i)` is `T_falls` of the hour `i` at the central clock, central scenario, real source, when the hour has an estimate, `LFt_ok` holds, `B` is present and `T_falls > 0.0`; otherwise `Tc(i)` is undefined. It is defined for burn-in hours too.

### 4.4 The two placebos (B6) [plan 3, B6]
A placebo replaces the Difficult Run flow `F` in `B` (both the `xDR` part and the `xN` part, 2.5) by a series that carries no storm water of the day. The timing, `k`, the clock, the truths, the floor, the sets, the classes and the groups are unchanged; the group memberships are those of the real data (3.2). Source `p1` and source `p2`:
- **P1, the median of the 720 hours before.** For a time `x`: `q_hi(x) = floor((x - 1350000.0) / 3600000.0) * 3600000.0`; the 720 keys `q_hi(x) - j * 3600000.0` for `j = 0, ..., 719` (their placed times lie in `(x - 2592000000.0, x]`); the values `DRmap[q]` of the keys that are present; if at least 360 are present `P1(x)` is their median (2.2), else `P1(x)` is missing. `P1(x)` depends on `q_hi(x)` only, so it may be computed once per key and cached; the result must be identical.
- **P2, the value 336 hours earlier.** `P2(x) = DR(x - 336.0 * 3600000.0)` by 2.3 (present or missing).
A row whose placebo value is missing is dropped at step 5 (`b_missing`) of its own scope.

### 4.5 Fixed-lag cases (sensitivity only)
The six cases of 2.5 at the central clock, each for the three sources. They are used only by the reading rule (8) and row accounting; they have no group tables. Their sets follow 4.2 with `B` from the fixed-lag rule.

### 4.6 Checks that can fail on the record (what may be reported)
They decide what may be reported; their outcome is shown before any result.
1. **Floor, per row** (2.6): for every row of every set the floor state is computed. The counts per period, group and case are in `floor_check.csv` (7.9). A row whose state is not `ok` never counts as "explained" (7.5). The rows of the group `lf_rising` that are within 15% of `T_falls` but whose state is not `ok` are listed (`listing_rows.csv`, 7.9). The listing is limited to those hours of `lf_rising` that would otherwise be explained; a full listing would hold every falling-river hour.
2. **Impossible rows** (`T_falls <= 0.0`): left out of every set (4.2 step 6), counted per period, group and case in `floor_check.csv`, and every one listed (`listing_rows.csv`).
3. **Volume, per rise** (7.8): the number of rises that break it, per scenario and clock, is in `B5_summary.csv`.
4. **Refuted for the event** (6.5): a case whose `T_falls` on the event lies below the pre-storm flow for more than 60 minutes. The refuted cases are named in `A5_refuted.csv`; a refuted case is part of no range (7.3).

## 5. Sets and measures

### 5.1 The sets of a table
Every table row on the record names a source, a period, a group, and (where it applies) a number, a clock and a scenario. The hours of the row are: the hours of the group (3.2) that are in the **set** of the case (4.2), whose period is the row's period, in file order. The hours of the row are the same for the number `shown` and the number `precap`, and the same for the comparison against `T_LF` and against `T_falls` (the creek effect is always a paired difference on the same hours, at one clock). Exceptions are named: B1 and B4 use the B set (4.2); the volume check (7.8) uses its own windows.

### 5.2 Per-hour values and the shares
For an hour in the set and a number `x` (`shown` or `precap`): `e_lf = err(x, T_LF)`, `e_falls = err(x, T_falls)` (2.6). For a set of `n` hours:
- `n_low_lf` = hours with `e_lf <= -15.0`; `n_high_lf` = hours with `e_lf >= 15.0`; `n_low_falls`, `n_high_falls` likewise;
- `low_lf = (100.0 * n_low_lf) / n`, `high_lf`, `low_falls`, `high_falls` likewise (percent of the hours);
- `bias_lf` = (sum of `e_lf` in file order) / `n`; `bias_falls` likewise (mean signed error, percent);
- the paired differences: `d_low = (100.0 * (n_low_falls - n_low_lf)) / n`, `d_high = (100.0 * (n_high_falls - n_high_lf)) / n`, `d_bias` = (sum over the hours of `(e_falls - e_lf)`, each difference formed first, in file order) / `n`. A negative `d_low` means fewer badly low hours against the flow at the falls.
- `n_capped` = hours of the set with `capped` (2.6).
An empty set gives `n = 0` and blank values.

## 6. Part A: the event, 24 to 28 November 2026 (public readings, all provisional; a later USGS revision can move every number)

Time grid and function of the event: 2.4 (`E`, `LFev`, `DRev`, `DEADev`), 2.5 (clock, timing, `B`), 2.6 (truths, errors, floor). All event times are UTC. Event series are read from `event` (1.2); the app's numbers from `ticks`.

### 6.1 A1: one row per hourly run of the app and clock (`A1_event_rows.csv`)
**Runs.** The rows of `ticks` whose `tick` string is `>= "2026-11-25T18:00:00.000Z"`, in file order: 58 runs (step 1 of the scope `event_a1` in 10 drops the 6 earlier ones). Per run: `t` = epoch ms of `tick` (with seconds and milliseconds); `Q = float(lf_q)` (the Little Falls flow the run held; the clock uses it); `dueMs` = epoch ms of `due`; `shown`, `precap`, `ceil_lim`, `capped` from `final_cfs`, `corr_unc`, `ceil_lim`, `ceil_bound` (2.6). The estimate time is the `tick` time, not the whole hour.

**Clocks.** For each run four clocks, in this order: `central`, `long`, `short` (2.5, from `Q`), and `app` (the app's own clock from the log, shown beside the measured one): `c = (dueMs - t) / 3600000.0` and `tau = dueMs`. For the first three `tau = t + c * 3600000.0`. The lags `lagDR`, `lagN` follow 2.5 from the `c` of the row.

**Columns and values** (blank wherever a needed value is missing; `LFev`, `DRev` of 2.4; a time beyond the last reading is missing, so the rows run "as far as the readings reach" and are kept with blanks beyond):
- `tick` the text of the log; `clock`; `c_hours = c`; `tau` the time of `tau` as text (2.1);
- `lf_q = float(lf_q)`; `lf_age_min = (t - float(lf_qT)) / 60000.0` (age of the Little Falls reading the run held); `lf_at_t = LFev(t)`;
- `lf_rising`: let `R6` be the log row 6 positions earlier in file order (any row of the 64, also one before 25 November 18:00); it is absent when it does not exist or when `abs((t - t6) - 21600000.0) > 600000.0` (`t6` its epoch ms); else `lf_rising = 1` if `Q >= 1.10 * float(lf_q of R6)` (product first) and 0 if not; blank when `R6` is absent. The value is the same on the four clock rows of a run (the Little Falls reading the run holds is at least 10% above that of the run 6 hours earlier);
- `dr_q = float(dr_q)` (the Difficult Run reading the run held), `dr_age_min = (t - float(dr_t)) / 60000.0` (its age), `dr_part = DRev(xDR)`, `n_part = DRev(xN)` (main view, 2.5);
- `t_lf = LFev(tau)`; `m24` (the event rule of 2.6), blank when `tau > r_last` of the series s9 (the window is then incomplete) or when `t_lf` is missing;
- `shown`, `precap`, `ceil_lim`, `capped` (the cap holds);
- for each scenario `floor`, `central`, `ceiling` (in that order), four columns `b_<scenario>` (`B` of 2.5 with `F = DRev`, `Nf = DRev`), `share_<scenario> = (B / t_lf) * 100.0` (the share of Little Falls that came in below the falls, percent; blank if `t_lf` missing), `tf_<scenario> = t_lf - B`, `state_<scenario>` (the floor state of 2.6: `ok`, `break`, `unknown`, `impossible`, `na`; `na` when `t_lf` or `B` is missing). `tf_<scenario>` is written also when it is at most 0 (state `impossible`);
- errors: `e_shown_lf = err(shown, t_lf)`, `e_precap_lf = err(precap, t_lf)`; and per scenario `e_shown_falls_<scenario> = err(shown, tf)`, `e_precap_falls_<scenario> = err(precap, tf)`, blank when `tf` is missing or at most 0.0.
On rows with `clock = app` only `tick, clock, c_hours, tau, lf_q, lf_age_min, lf_at_t, lf_rising, dr_q, dr_age_min, t_lf, shown, precap, ceil_lim, capped, e_shown_lf, e_precap_lf` are written; `dr_part`, `n_part`, `m24` and every `b_`, `share_`, `tf_`, `state_` and `e_*_falls_` column is blank. (The plan asks of the app's own clock only the truth it would use, not creek water; no check covers a flow at the falls on that clock.)
Row order: runs in file order (outer), clocks in the order above (inner). 58 x 4 = 232 rows.

### 6.2 The Dead Run shape, the second view (`A1_deadshape_rows.csv`)
On the event there is a second view in which the creeks without a gauge (`N`) have the shape of Dead Run (the only fast, built-up creek with readings), scaled so that its storm volume equals Difficult Run's. Definitions:
- `x0d` = epoch ms of `2026-11-26 00:00` (= 1795651200000); the grid `g_i = x0d + 300000.0 * i` for `i = 0, 1, ..., 576` (every 5 minutes up to `2026-11-28 00:00`).
- `DR0 = DRev(x0d)`, `Dead0 = DEADev(x0d)`. `V_DR = (sum over i of max(0.0, DRev(g_i) - DR0)) / 12.0` and `V_Dead = (sum over i of max(0.0, DEADev(g_i) - Dead0)) / 12.0` (cfs-hours; grid points where the series is missing are skipped; check E05 requires none skipped). If `V_Dead <= 0.0` the run stops (check E06). `s = V_DR / V_Dead`.
- `Ndead(x) = DR0 + s * max(0.0, DEADev(x) - Dead0)`, missing when `DEADev(x)` is missing (Dead Run's excess over its start, scaled to Difficult Run's volume, on top of Difficult Run's own starting flow).
The view changes the `N` part only: `B = DRev(xDR) + (k - 1.0) * Ndead(xN)`. The `floor` scenario has no `N` part and is identical to the main view, so the view has the scenarios `central` and `ceiling` only. Same 232 (run, clock) rows in the same order as A1. On rows with `clock = app` only `tick, clock, c_hours, tau, t_lf` are written and every other column is blank. Columns: `tick, clock, c_hours, tau, t_lf, n_dead` (`Ndead(xN)`), then for `central` and for `ceiling` (in that order) `b_<scenario>, share_<scenario>, tf_<scenario>, state_<scenario>, e_shown_falls_<scenario>, e_precap_falls_<scenario>` with the definitions of 6.1. The floor check on the event uses 2.6 (event rule).

### 6.3 A2: by volume (`A2_volume_share.csv`)
Of the rise at Little Falls above its flow at 26 November 12:00 UTC, the share that came in below the falls. `x0 = ` epoch ms of `2026-11-26 12:00` (= 1795694400000). Two window ends: `e1 = ` epoch ms of `2026-11-27 12:00` and `e2 = ` epoch ms of `2026-11-28 00:00` (the second because Little Falls was still high at the first). The grid is `x_i = x0 + 300000.0 * i` for `i = 0, 1, ..., (end - x0) / 300000.0` (both ends included; 289 and 433 points; check E07). Both window ends are the same instants on the grid of arrival times at Little Falls (no time shift of the Little Falls window).
- `LF0 = LFev(x0)`; `V_LF(end) = (sum over i of max(0.0, LFev(x_i) - LF0)) / 12.0` (cfs-hours).
- The creek bases are their flows at 26 November 12:00 UTC: `DR0b = DRev(x0)`. At each grid point the clock is read at the Little Falls flow at that arrival time, `Q = LFev(x_i)` (the estimate time that would set it is not known on a grid of arrival times; open point 6), `c` from 2.5 for each clock, `lagDR`, `lagN` from `c`.
- `V_B(end, clock, scenario) = (sum over i of term_i) / 12.0` with `term_i = max(0.0, DRev(x_i - lagDR) - DR0b)` for `floor`, and `term_i = max(0.0, DRev(x_i - lagDR) - DR0b) + (k - 1.0) * max(0.0, DRev(x_i - lagN) - DR0b)` for `central` and `ceiling`. A grid point where a needed value is missing is skipped for every sum of that clock and scenario and counted in `n_skipped`; `n_grid` = the points used.
- `share = (100.0 * V_B) / V_LF` (percent of the rise volume at Little Falls that came in below the falls; blank if `V_LF <= 0.0`). `V_LF` of a row is the sum over the same used points as `V_B` of that row.
- `refuted` = the `refuted` of the row of `A5_refuted.csv` with `view = main` and the same clock and scenario (6.5).
Columns: `end, clock, scenario, n_grid, n_skipped, v_lf, v_b, share, refuted`. `end` is the window end as text (2.1): `2026-11-27T12:00:00.000Z` or `2026-11-28T00:00:00.000Z`. Order: end (e1, e2), clock, scenario. 18 rows.

### 6.4 A3 and A4
**A3 (a footnote, not a result): water shed per square mile** (`A3_per_sqmi.csv`). Grid `g_i` of 6.2 (577 points, 26 November 00:00 to 28 November 00:00 UTC). For each series `S` in this order: `Dead Run` (s8, 2.05 square miles), `Difficult Run` (s7, 57.8), `Seneca Creek` (s6, 101.0), `Broad Run` (s5, 76.1): `S0 = E(S, x0d)`; `V = (sum over i of max(0.0, E(S, g_i) - S0)) / 12.0` (cfs-hours above the flow at the start; grid points with a missing value skipped); `per_sqmi = V / area`. Columns: `series, site, area_sqmi, n_grid, n_skipped, v_cfs_hours, per_sqmi_cfs_hours`. 4 rows in the order above (`area_sqmi` as `%.6f`).

**A4: times of the peaks** (`A4_peaks.csv`). For each of the ten series of 1.2 in their order (ascending `site`, then `parameter`): over ALL readings of the series in `event`: `n_readings`, `first_time` and `last_time` (the `time_utc` text), `peak_value` (the greatest `value`), `peak_time` (the `time_utc` of the FIRST reading with that value), `peak_is_last` = 1 if the peak is the last reading (the series was still rising when pulled) else 0. Columns: `site, parameter, n_readings, first_time, last_time, peak_value, peak_time, peak_is_last`. 10 rows.

### 6.5 A5: which cases are refuted for the event (`A5_refuted.csv`) [plan 2, checks that can fail]
A case is refuted for the event when its `T_falls` lies below the flow before the storm for more than 60 minutes in total between 26 November 12:00 and 28 November 00:00 UTC. The choices that the plan leaves open are fixed here (open point 5):
- **The flow before the storm:** `P0 = LFev(x0)` with `x0` of 6.3 (Little Falls at 2026-11-26 12:00 UTC).
- **The time grid** is a grid of ESTIMATE times `t_j = epoch ms of 2026-11-25 12:00 + 300000.0 * j`, `j = 0, 1, ..., 720` (every 5 minutes up to 2026-11-28 00:00; 721 points). For each point: `Q = LFev(t_j)`; the clock `c` and `tau = t_j + c * 3600000.0`, `lagDR`, `lagN` from 2.5; `T_LF = LFev(tau)`; `B` for the scenario (`F = DRev`; `Nf = DRev` in the main view and `Ndead` in the Dead Run view); `T_falls = T_LF - B`. The clock is set by the Little Falls reading at the estimate time itself (in A1 it is the reading the run held, about 11 minutes older), and the window is on the TRUTH time.
- A point is **missing** if `Q`, `T_LF` or `B` is missing (counted in `n_missing`); it is **outside** if `tau < x0` or `tau > epoch ms of 2026-11-28 00:00` (counted in `n_outside`); otherwise it is **evaluated** (`n_eval`). Every point is exactly one of the three (`n_outside + n_missing + n_eval = 721`; missing is tested first).
- `n_below` = evaluated points with `T_falls < P0` (strict). `minutes_below = 5 * n_below`. `refuted = 1` if `minutes_below > 60` (that is, `n_below > 12`), else 0. Each point stands for 5 minutes of estimate time.
- `n_below_lf_alone` = evaluated points with `T_LF < P0` (the same points; the count of points that lie below P0 with no creek water taken off). `n_below_truthgrid` = for the main view and the dead-shape view, on the grid of truth times `x_i = x0 + 300000.0 * i`, `i = 0, ..., 432`, with `Q = LFev(x_i)`, `c` from 2.5, `T_LF = LFev(x_i)`, `B` at `x_i` by 2.5 (`tau = x_i`), the number of points with `T_falls < P0` (points with a missing value are skipped). Both are information; `refuted` is decided by `n_below` alone.
- `min_tf` = the least `T_falls` over the evaluated points and `min_tau` the time (text, 2.1) of `tau` at the first point (in `j` order) that has it; both blank if `n_eval = 0`.
Views and rows: `view` `main` (the two-part timing, `Nf = DRev`) for the nine cases (clock outer: `central, long, short`; scenario inner: `floor, central, ceiling`), then `view` `dead_shape` for the six cases `central, long, short` x `central, ceiling` (the floor scenario is identical to the main view). Columns: `view, clock, scenario, n_outside, n_missing, n_eval, n_below, minutes_below, n_below_lf_alone, n_below_truthgrid, p0, min_tf, min_tau, refuted`. 15 rows. A refuted case is reported as refuted in every place the report shows that case and is part of no range of the event (the column `refuted` of A2 carries it).

## 7. Part B: the record, December 2012 to 9 November 2026

All sets are those of 5.1 (hours of the group in the set of the case, by the period of the estimate). The clock for a case is the one of the case. Unless a table says otherwise the source is `real`.

### 7.1 B1: the share of Little Falls that is below-falls water (`B1_share.csv`)
Central clock only. Per source (`real`, `p1`, `p2`), period, group (seven, 3.2), scenario (`floor`, `central`, `ceiling`): the hours of the group in the **B set** of the case `central_<scenario>` (4.2; here `B` may exceed `T_LF`). Per hour `s = (B / LFt) * 100.0` (percent). Columns: `source, period, group, scenario, note_id, n, median, mean, p90, p99, n_ge5, n_ge10, n_ge20, share_ge5, share_ge10, share_ge20` (`note_id` is `creek_by_construction` on every row of the group `creek_hours`, blank elsewhere: on those hours the share is at least 5% by construction): `median` (2.2), `mean` = (sum of `s` in file order) / `n`, `p90` and `p99` (percentiles 0.90 and 0.99, 2.2), `n_ge5` = hours with `s >= 5.0`, `n_ge10` with `s >= 10.0`, `n_ge20` with `s >= 20.0`, `share_ge5 = (100.0 * n_ge5) / n` and likewise. Empty set: `n 0`, others blank (counts 0). Order: source, period, group, scenario. 3 x 2 x 7 x 3 = 126 rows. The rows with source `p1` and `p2` are part of B6 (7.10).

### 7.2 B2: the app's number against the two truths (`B2_errors.csv`)
Per source (`real`, `p1`, `p2`), period, group (seven), number (`shown`, `precap`), clock, scenario: the hours of 5.1; the measures of 5.2. Columns: `source, period, group, number, clock, scenario, note_id, refuted_event, n, n_capped, low_lf, high_lf, bias_lf, low_falls, high_falls, bias_falls, d_low, d_high, d_bias`. `note_id` is `creek_by_construction` on every row of the group `creek_hours` and blank on the others (the report prints the line "the change on these hours is large by construction; it shows how much, not whether." wherever a row with this `note_id` is shown). `refuted_event` is the `refuted` of `A5_refuted.csv` with `view = main` and the same clock and scenario. Order: source, period, group, number, clock, scenario. 3 x 252 = 756 rows. The rows with source `p1` and `p2` are part of B6 (7.10). `B2_envelope.csv` and `B2_intervals.csv` use the rows with source `real` only.

### 7.3 Creek and clock together (`B2_envelope.csv`)
For each period, group, number and each of the nine statistics `low_lf, high_lf, bias_lf, low_falls, high_falls, bias_falls, d_low, d_high, d_bias` (in this order): over the nine cases (clock x scenario) of the rows of `B2_errors.csv` with source `real` and that period, group and number, the smallest and the largest value of the statistic (a case with `n = 0` has no value and is left out). Columns: `period, group, number, stat, n_cases, min_all, max_all, n_cases_unrefuted, min_unrefuted, max_unrefuted`; `n_cases` = cases with a value; `n_cases_unrefuted` = those that are not refuted in A5 (`view main`, same clock and scenario); the `_unrefuted` columns use only those cases (a refuted case is part of no range); blank when there are no such cases. Values are the unrounded statistics, written `%.6f`. Order: period, group, number, stat. 2 x 7 x 2 x 9 = 252 rows. The envelope covers the B2 statistics only (the plan's "each reported statistic"); the shares of B3 appear per case and the reading rule per clock, so nothing is lost. This is the only place where the clock and the creek are mixed, and its label says so; every other creek effect is a paired difference at one clock (5.1).

### 7.4 Intervals for the paired differences (`B2_intervals.csv`)
Central clock only, scenarios `floor` and `central` only, source `real`. Per period, group (the seven groups of 3.2), number, scenario and statistic (`d_low`, `d_high`, `d_bias`, in this order): the hours of 5.1 for the case `central_<scenario>`; the per-hour value `x_i`: for `d_low`, `x_i = (1 if e_falls <= -15.0 else 0) - (1 if e_lf <= -15.0 else 0)`; for `d_high`, `x_i = (1 if e_falls >= 15.0 else 0) - (1 if e_lf >= 15.0 else 0)`; for `d_bias`, `x_i = e_falls - e_lf`. The differences are formed inside the hour, never between intervals (a paired difference).
Resampling over calendar months [source: cb 8.2], with **2,000 resamples: data rows 1 to 2000 of `boot`** (file order; draw `r` is data row `r`). Month blocks only. Design rows use the 85 design months (`B = 85`, columns `u1..u85`), test rows the 83 test months (`B = 83`, columns `u1..u83`). The block of an hour is the month index (2.1) of its `predTs`. The cell `n` in column `uk` is an exact integer (read as a number); for `k = 1..B` the `k`-th drawn block (0-based) is `j = (n * B) // 10^12` (Python integers; R `(n * B) %/% 1e12`, exact since `n * B < 1e14 < 2^53`). Build per draw the counts `c_j` (how many times block `j` was drawn). Per interval row, once before the draws: `S_j` = sum of `x_i` over the hours of the set in block `j` (file order), `N_j` = their count. For a draw: `num` and `den` start at 0 and add `c_j * S_j` and `c_j * N_j` for `j = 0, 1, ..., B-1`, EVERY `j` included (plain loop, that order; a 2000 x B matrix of counts with a vectorised loop over `j` is allowed and identical; not allowed: `%*%`, `rowSums`, `crossprod`). The statistic of the draw is `(100.0 * num) / den` for `d_low` and `d_high` and `num / den` for `d_bias`. If `den == 0` the draw is skipped (counted in `n_skipped`); `n_valid = 2000 - n_skipped`. If `n_skipped > 100` or the set is empty, `lo` and `hi` are blank. Otherwise sort the valid statistics ascending and take the percentiles `p = 0.025` and `0.975` by 2.2: `lo` is the 0.025 value, `hi` the 0.975 value. The point estimate `point` is the plain statistic of the set: `(100.0 * (sum of x_i in file order)) / n` for `d_low` and `d_high`, `(sum of x_i in file order) / n` for `d_bias` (equal to the columns `d_low`, `d_high`, `d_bias` of `B2_errors.csv` for the same row).
Columns: `period, group, number, scenario, stat, n, point, lo, hi, n_valid, n_skipped`. Order: period, group (seven), number (`shown`, `precap`), scenario (`floor`, `central`), stat. 2 x 7 x 2 x 2 x 3 = 168 rows. Empty set: `n 0`, `point`, `lo`, `hi` blank, `n_valid 0`, `n_skipped 2000`. No label is written; the report reads the interval.

### 7.5 B3: the transition table (`B3_transition.csv`)
Per source (`real`, `p1`, `p2`), period, group (`lf_rising`, `falls_rising`, `creek_hours`), number (`shown`, `precap`), clock, scenario: the hours of 5.1 (the set of the case limited to the group). For each hour with `e_lf` and `e_falls` of the number:
- the hour is **badly low against Little Falls** if `e_lf <= -15.0` (`n_bl` hours). Each such hour goes to exactly one of four rows:
  - `stays_low`: `e_falls <= -15.0`;
  - `turns_high`: `e_falls >= 15.0` (never counted as explained, whatever the floor state);
  - `explained`: `e_falls` within (`-15.0 < e_falls < 15.0`) AND the floor state of the row is `ok` (2.6);
  - `within_breaks_floor`: `e_falls` within and the floor state is `break` or `unknown`.
- the hour is **within 15% against Little Falls** if `-15.0 < e_lf < 15.0` (`n_within_lf` hours); of these `n_within_turn_high` have `e_falls >= 15.0`.
- `n_bl_capped` = badly low hours (against Little Falls, for this number) whose hour is capped.
Columns: `source, period, group, number, clock, scenario, note_id, refuted_event, n, n_bl, n_bl_capped, n_stays_low, n_explained, n_within_breaks_floor, n_turns_high, n_within_lf, n_within_turn_high, n_within_breaks_floor_lf_below, share_stays_low, share_explained, share_within_breaks_floor, share_turns_high, share_within_turn_high`. `refuted_event` = the `refuted` of `A5_refuted.csv` with `view = main` and the same clock and scenario (0 or 1). `n_within_breaks_floor_lf_below` = hours of the row `within_breaks_floor` with `T_LF < m24` (a break of a falling river, not caused by `B`). `n` = hours of the row. `n_stays_low + n_explained + n_within_breaks_floor + n_turns_high = n_bl` (check B04). The four shares are `(100.0 * count) / n_bl` (blank if `n_bl = 0`); `share_within_turn_high = (100.0 * n_within_turn_high) / n_within_lf` (blank if `n_within_lf = 0`). `note_id` is `creek_by_construction` on every row of the group `creek_hours` (the report prints the line "the change on these hours is large by construction; it shows how much, not whether." with every table of that group), blank elsewhere. Order: source, period, group, number, clock, scenario. 3 x 2 x 3 x 2 x 3 x 3 = 324 rows.

### 7.6 B4: the long-run level (`B4_level.csv`)
The average amount by which Little Falls overstates the falls, over all hours (the group `all`): per source, period, clock, scenario: the hours of the B set of the case (4.2). Columns: `source, period, clock, scenario, n, mean_share, ratio_of_means`: `mean_share` = (sum over the hours of `(B / LFt) * 100.0` in file order) / `n`; `ratio_of_means = (100.0 * sum of B) / (sum of LFt)` (sums in file order). Empty set: `n 0`, blanks. Order: source, period, clock, scenario. 3 x 2 x 3 x 3 = 54 rows. (This lean is already carried by the app's learned corrections; the rows of sources `p1` and `p2` show how much of it is not creek water of the day.)

### 7.7 B5: how common an event like 26 and 27 November is (`B5_rises.csv`, `B5_summary.csv`)
The **rises** are the rows of `units` with `kind` equal to `event` or `small` (86 rows: 53 + 33), in file order; their windows are the windows `[a, b]` of `units` (hour keys, both ends included); the period of a rise is `design` if its `period` text is `pre2020` and `test` if `from2020`. For each rise and each of the nine cases (clock outer, scenario inner), source `real`, the volume check of 7.8 gives the row of `B5_rises.csv`. Columns: `unit_id, kind, period, clock, scenario, n_hours, status, v_lf, v_creeks, v_b, b_share, b_ge10, b_ge25, break, rhs_negative`. Rise order: file order of `units` (outer), then clock, then scenario. 86 x 9 = 774 rows. For a rise with `status` other than `ok` the columns from `v_lf` to `rhs_negative` are blank.
`B5_summary.csv`: per period (`design`, `test`), clock, scenario: `n_rises` = rises of the period (design 36, test 50), `n_usable` = rises with `status == ok`, `n_unusable` = the others, `n_b_ge10` = usable rises with `b_ge10 = 1`, `n_b_ge25` likewise, `n_break` = usable rises with `break = 1`, `n_rhs_negative` = usable rises with `rhs_negative = 1`. Columns: `period, clock, scenario, n_rises, n_usable, n_unusable, n_b_ge10, n_b_ge25, n_break, n_rhs_negative`. Order: period, clock, scenario. 2 x 9 = 18 rows. A rise on which `B` makes up at least 10% (25%) of the volume of the rise is a rise with `b_ge10` (`b_ge25`) equal to 1.

### 7.8 The volume check, per rise [plan 2]
Over a rise, the volume of `B` must not exceed the volume of the Little Falls rise minus the volume of the gauged creeks above the falls (Seneca, Broad Run). Each volume is the sum over the window of the amount above the value at the window's first hour, never below zero, with no time shift of the window. For a rise `[a, b]` (hour keys) and a case (clock `kappa`, scenario with `k`):
- For each hour key `h = a, ..., b`: `LFh = LFmap[h * 3600000.0]`, `SENh = SENmap[...]`, `BRh = BRmap[...]` (the hourly values themselves; absent if not in the map). The truth time of the hour is its placed time `tau_h = h * 3600000.0 + 1350000.0`. `B_h` is defined only if `LFh` is present: `Q = LFh`, `c` from 2.5 for the clock, `lagDR`, `lagN` from `c`, `xDR = tau_h - lagDR`, `xN = tau_h - lagN`, and `B_h` by 2.5 with `F = DR` (the clock is read at the flow of that hour, the arrival time of the window; open point 6).
- For a series `X` (LF, SEN, BR, B): `present` = hours of the window with a value; the series has **enough data** when `present >= 0.9 * n_hours` (`n_hours = b - a + 1`; the product first) [source: cb 3.2 creek share rule]; `h0` = the first hour of the window with a value; `S(X) = sum over h = a..b with a value of max(0.0, X_h - X_h0)` in hour order (cfs-hours; the sum includes `h0` itself, which adds 0).
- `status`: `short_data` if any of the four series has not enough data; else `no_rise_volume` if `S(LF) <= 0.0`; else `ok`.
- If `ok`: `v_lf = S(LF)`, `v_creeks = S(SEN) + S(BR)`, `v_b = S(B)`; `b_share = (100.0 * v_b) / v_lf`; `b_ge10 = 1` if `v_b >= 0.10 * v_lf` else 0; `b_ge25 = 1` if `v_b >= 0.25 * v_lf` else 0; the rise **breaks the check** (`break = 1`) if `v_b > v_lf - v_creeks` (strict), else 0; `rhs_negative = 1` if `v_lf - v_creeks < 0.0` else 0 (then even `v_b = 0` breaks; the rows are counted apart).

### 7.9 Counts of the checks, the list, the groups (`floor_check.csv`, `listing_rows.csv`, `groups.csv`)
**`floor_check.csv`.** Per period, group (seven), clock, scenario (the nine main cases), source `real`: the hours of the group that reach step 5 of 4.2 with `B` present and `LFt_ok` (the B set); `n_impossible` = those with `T_falls <= 0.0`; `n_set` = the others (the set); of the set: `n_floor_ok`, `n_floor_break`, `n_floor_unknown` (floor states of 2.6, `n_floor_ok + n_floor_break + n_floor_unknown = n_set`, check B06), and `n_break_lf_also_below` = hours with state `break` whose `T_LF < m24` (a break not caused by `B`). Columns: `period, group, clock, scenario, n_impossible, n_set, n_floor_ok, n_floor_break, n_floor_unknown, n_break_lf_also_below`. Order: period, group, clock, scenario. 2 x 7 x 3 x 3 = 126 rows.
**`listing_rows.csv`.** Source `real`, the nine main cases. Two kinds of rows. `impossible`: every hour of the base set (any group) that reaches step 6 of 4.2 and is dropped there (`T_falls <= 0.0`). `within_breaks_floor`: every hour of the group `lf_rising` (any period) that the transition table (7.5, number `shown`) puts in the row `within_breaks_floor`. Columns: `kind, clock, scenario, period, predTs, t_lf, b, t_falls, m24, shown, e_lf, e_falls, lf_also_below` (`m24` blank if missing; `e_falls` blank for the kind `impossible`; `e_lf` from `shown`; `lf_also_below` = 1 if `T_LF < m24` else 0, blank if `m24` is missing or for the kind `impossible`). Order: kind (`impossible`, `within_breaks_floor`), clock, scenario, period, then file order. The number of rows is whatever the rules give.
**`groups.csv`.** Per period and group (the seven groups of 3.2 and then `rl_large_shareunk`): `n_base` = hours of the group in the base set (the counts of 3.2.3 for the groups named there) and, for the nine main cases of the real source in the order of 2.5, `n_<clock>_<scenario>` = hours of the group in the set of the case. Columns: `period, group, n_base, n_central_floor, n_central_central, n_central_ceiling, n_long_floor, n_long_central, n_long_ceiling, n_short_floor, n_short_central, n_short_ceiling`. Order: period, group. 2 x 8 = 16 rows.

### 7.10 B6: the two placebos
Two placebos show how much of any share is not creek water of the day. They are the rows with source `p1` and `p2` of `B1_share.csv` (7.1), `B2_errors.csv` (7.2), `B3_transition.csv` (7.5) and `B4_level.csv` (7.6), computed with the same code as the real rows and the substitution of 4.4. They have no other file; the reading rule (8) uses their transition counts for the group `lf_rising`, period `test`, for both numbers.

## 8. The reading rule (`reading_rule.csv`), fixed before the numbers [plan 4]

On Little Falls rising hours of the test years, at each clock, take the hours that read badly low against Little Falls. The **explained share** is the part of them that comes within 15% of the flow at the falls and passes the floor. The **net share** is the explained share minus the larger of the two placebo shares.

### 8.1 What is computed
For a case (a main case or a fixed-lag case), each number (`shown`, then `precap`) and each source (`real`, `p1`, `p2`): the hours of the group `lf_rising`, period `test`, in the set of the case (5.1); `n_bl` = hours with `e_lf <= -15.0` for that number; `n_expl` = those that are `explained` (7.5) for that number. The transition counts of the main cases are the same as in `B3_transition.csv` (row group `lf_rising`, period `test`, the same number); the fixed-lag cases are computed here only. Each source uses its own `n_bl`. Shares (percent): `explained_share = (100.0 * n_expl) / n_bl` for `real`, `p1_share` and `p2_share` likewise for the sources `p1` and `p2` (blank if the `n_bl` of that source is 0). `net_share = explained_share - max(p1_share, p2_share)`; blank if any of the three is blank.

### 8.2 Rows
Column `number` (`shown`, `precap`) is added after `row_type`. `row_type = case_main`: 9 rows for `shown`, then 9 for `precap` (the main cases in order, clock outer, scenario inner). `row_type = case_lag`: 6 rows for `shown`, then 6 for `precap` (the fixed-lag cases in the order of 2.5; `clock` `central`; `scenario` is the case id `L1_k1`, ...; `lag_h` 1, 3 or 5; for the main rows `lag_h` is blank). `row_type = label`: five rows for `shown`, then the same five for `precap`, with the case ids `main`, `main_central`, `L1`, `L3`, `L5` in this order. Columns: `row_type, number, clock, scenario, lag_h, n_bl, n_expl, explained_share, n_bl_p1, n_expl_p1, p1_share, n_bl_p2, n_expl_p2, p2_share, net_share, refuted_event, label, label_differs, label_differs_number, label_differs_central`. `refuted_event` (on `case_main` rows only) is the `refuted` of `A5_refuted.csv` with `view = main` and the same clock and scenario; blank on the other rows. On `case_*` rows `label`, `label_differs`, `label_differs_number` and `label_differs_central` are blank; on `label` rows `clock` is blank, `scenario` holds the case id, and all columns from `lag_h` to `refuted_event` are blank. Order: `row_type` (`case_main`, `case_lag`, `label`), then `number`, then the cases. Total 2 x (9 + 6 + 5) = 40 rows.

### 8.3 The label
Computed on the WRITTEN six-decimal strings of `net_share` turned into `mic` (2.2): the thresholds are `25.000000` (`mic` 25000000) and `10.000000` (`mic` 10000000). `net(clock, scenario)` is that value (a blank is undefined).
- Main label (`label` row `main`): **large** if `net(c, floor)` is defined and `mic >= 25000000` for ALL THREE clocks `c`; else **small** if `net(c, central)` is defined and `mic < 10000000` for all three clocks; else **in between** if all six of these nets are defined; else **undefined**. ("Large" and "small" are tested in that order; if both hold the label is `large` and check B12 records it.) The label is written exactly `large`, `small`, `in between` or `undefined`.
- Fixed-lag label for a lag `L` (rows `L1`, `L3`, `L5`), at the central clock only, with the same thresholds: **large** if `net(case_lag L<L>_k1)` is defined and `mic >= 25000000`; else **small** if `net(case_lag L<L>_k2)` is defined and `mic < 10000000`; else **in between** if both are defined; else **undefined**.
- Label `main_central` (information): the main rule at the central clock only, with the same tests as the lag rows applied to `net(central_floor)` (large) and `net(central_central)` (small).
- Each label is computed separately for each number (`shown`, `precap`), from the rows of that number.
- On `label` rows: `label_differs` is 0 on `main`, blank on `main_central`, and on `L1`, `L3`, `L5` it is 1 if the label differs from the label of `main` of the same number, else 0. `label_differs_central` is blank on `main` and on `main_central`, and on `L1`, `L3`, `L5` it is 1 if the label differs from the label of `main_central` of the same number, else 0. `label_differs_number` is blank on every `shown` label row, and on every `precap` label row it is 1 if the label differs from the `shown` label of the same case id, else 0.
The label that the report states first is the `shown` label of `main`; the `precap` label of `main` is stated in the same sentence, and so is any fixed lag that gives another label than `main`. Hours that turn badly high are their own row (7.5) and never count as explained. The report gives the floor scenario first.

## 9. Output files, formats, order

### 9.1 Number format and file conventions [source: cb 13.1]
UTF-8 without BOM, `\n` line endings, a final newline, comma separated, no quotes, header first. Decimals `%.6f` (Python `"%.6f" % x`; R `sprintf("%.6f", x)`); if the result is `-0.000000` write `0.000000`. Never `NA`, `NaN`, `Inf`, exponent notation. Counts and flags: plain integers (R: `sprintf("%d", x)` for whole numbers; never `paste`, `as.character`, `format`, `write.csv`, `cat` of a number). Missing: the empty field. Text exactly as spelled here. Rows are written in the stated order (all orders are fixed lists), also when a set is empty (counts 0, other values blank). In each file below the column types are `T` text, `I` integer, `D` decimal (`%.6f`); a blank is allowed in any column that can be missing. Data rows are counted without the header.

### 9.2 The files (identical names in `py/` and `r/`; 20 files), in this output order
Each line: file, rows, then the columns with their types.

1. `A1_event_rows.csv` (232): `tick:T, clock:T, c_hours:D, tau:T, lf_q:D, lf_age_min:D, lf_at_t:D, lf_rising:I, dr_q:D, dr_age_min:D, dr_part:D, n_part:D, t_lf:D, m24:D, shown:D, precap:D, ceil_lim:D, capped:I, b_floor:D, share_floor:D, tf_floor:D, state_floor:T, b_central:D, share_central:D, tf_central:D, state_central:T, b_ceiling:D, share_ceiling:D, tf_ceiling:D, state_ceiling:T, e_shown_lf:D, e_precap_lf:D, e_shown_falls_floor:D, e_precap_falls_floor:D, e_shown_falls_central:D, e_precap_falls_central:D, e_shown_falls_ceiling:D, e_precap_falls_ceiling:D` (38 columns).
2. `A1_deadshape_rows.csv` (232): `tick:T, clock:T, c_hours:D, tau:T, t_lf:D, n_dead:D, b_central:D, share_central:D, tf_central:D, state_central:T, e_shown_falls_central:D, e_precap_falls_central:D, b_ceiling:D, share_ceiling:D, tf_ceiling:D, state_ceiling:T, e_shown_falls_ceiling:D, e_precap_falls_ceiling:D` (18 columns).
3. `A2_volume_share.csv` (18): `end:T, clock:T, scenario:T, n_grid:I, n_skipped:I, v_lf:D, v_b:D, share:D, refuted:I`.
4. `A3_per_sqmi.csv` (4): `series:T, site:T, area_sqmi:D, n_grid:I, n_skipped:I, v_cfs_hours:D, per_sqmi_cfs_hours:D`.
5. `A4_peaks.csv` (10): `site:T, parameter:T, n_readings:I, first_time:T, last_time:T, peak_value:D, peak_time:T, peak_is_last:I`.
6. `A5_refuted.csv` (15): `view:T, clock:T, scenario:T, n_outside:I, n_missing:I, n_eval:I, n_below:I, minutes_below:I, n_below_lf_alone:I, n_below_truthgrid:I, p0:D, min_tf:D, min_tau:T, refuted:I`.
7. `groups.csv` (16): `period:T, group:T, n_base:I, n_central_floor:I, n_central_central:I, n_central_ceiling:I, n_long_floor:I, n_long_central:I, n_long_ceiling:I, n_short_floor:I, n_short_central:I, n_short_ceiling:I`.
8. `floor_check.csv` (126): `period:T, group:T, clock:T, scenario:T, n_impossible:I, n_set:I, n_floor_ok:I, n_floor_break:I, n_floor_unknown:I, n_break_lf_also_below:I`.
9. `listing_rows.csv` (as many rows as the rules give): `kind:T, clock:T, scenario:T, period:T, predTs:T, t_lf:D, b:D, t_falls:D, m24:D, shown:D, e_lf:D, e_falls:D, lf_also_below:I`.
10. `B1_share.csv` (126): `source:T, period:T, group:T, scenario:T, note_id:T, n:I, median:D, mean:D, p90:D, p99:D, n_ge5:I, n_ge10:I, n_ge20:I, share_ge5:D, share_ge10:D, share_ge20:D`.
11. `B2_errors.csv` (756): `source:T, period:T, group:T, number:T, clock:T, scenario:T, note_id:T, refuted_event:I, n:I, n_capped:I, low_lf:D, high_lf:D, bias_lf:D, low_falls:D, high_falls:D, bias_falls:D, d_low:D, d_high:D, d_bias:D`.
12. `B2_envelope.csv` (252): `period:T, group:T, number:T, stat:T, n_cases:I, min_all:D, max_all:D, n_cases_unrefuted:I, min_unrefuted:D, max_unrefuted:D`.
13. `B2_intervals.csv` (168): `period:T, group:T, number:T, scenario:T, stat:T, n:I, point:D, lo:D, hi:D, n_valid:I, n_skipped:I`.
14. `B3_transition.csv` (324): `source:T, period:T, group:T, number:T, clock:T, scenario:T, note_id:T, refuted_event:I, n:I, n_bl:I, n_bl_capped:I, n_stays_low:I, n_explained:I, n_within_breaks_floor:I, n_turns_high:I, n_within_lf:I, n_within_turn_high:I, n_within_breaks_floor_lf_below:I, share_stays_low:D, share_explained:D, share_within_breaks_floor:D, share_turns_high:D, share_within_turn_high:D`.
15. `B4_level.csv` (54): `source:T, period:T, clock:T, scenario:T, n:I, mean_share:D, ratio_of_means:D`.
16. `B5_rises.csv` (774): `unit_id:T, kind:T, period:T, clock:T, scenario:T, n_hours:I, status:T, v_lf:D, v_creeks:D, v_b:D, b_share:D, b_ge10:I, b_ge25:I, break:I, rhs_negative:I`.
17. `B5_summary.csv` (18): `period:T, clock:T, scenario:T, n_rises:I, n_usable:I, n_unusable:I, n_b_ge10:I, n_b_ge25:I, n_break:I, n_rhs_negative:I`.
18. `reading_rule.csv` (40): `row_type:T, number:T, clock:T, scenario:T, lag_h:I, n_bl:I, n_expl:I, explained_share:D, n_bl_p1:I, n_expl_p1:I, p1_share:D, n_bl_p2:I, n_expl_p2:I, p2_share:D, net_share:D, refuted_event:I, label:T, label_differs:I, label_differs_number:I, label_differs_central:I`.
19. `checks.csv` (section 11; 100 rows after a complete run): `id:T, description:T, expected:T, got:T, result:T`.
20. `row_accounting.csv` (317): `scope:T, step:I, condition:T, rows_in:I, rows_dropped:I, rows_left:I`.

Text values are exactly those named: clocks `central, long, short, app`; scenarios `floor, central, ceiling` (and the case ids `L1_k1, L1_k2, L3_k1, L3_k2, L5_k1, L5_k2` in `reading_rule.csv`); numbers `shown, precap`; sources `real, p1, p2`; periods `design, test`; views `main, dead_shape`; floor states `ok, break, unknown, impossible, na`; kinds `impossible, within_breaks_floor`; statuses `ok, short_data, no_rise_volume`; groups as in 3.2; stats `low_lf, high_lf, bias_lf, low_falls, high_falls, bias_falls, d_low, d_high, d_bias`. In `B2_envelope.csv` the column `stat` takes the nine stat names in this order; in `B2_intervals.csv` it takes `d_low, d_high, d_bias`.

If a stopping check fails, only `checks.csv` is written (all rows computed so far, with result `F` on the failing rows; rows not reached are absent) and the run exits with a non-zero status.

## 10. `row_accounting.csv` (every row kept or dropped, with the reason)
Per scope the steps in order; each row meeting a condition is dropped, later conditions see only the rows left; `rows_in` of step `k` is `rows_left` of step `k-1`; step 0 has `rows_dropped = 0`, `rows_in = rows_left`. `condition` is the name below.
- Scopes `<source>_<case_id>` for every source (`real`, `p1`, `p2`; outer loop) and every record case (the nine main cases in the order of 2.5, then the six fixed-lag cases `L1_k1, ..., L5_k2`; inner loop): for example `real_central_floor`, `p1_L3_k2`. Seven steps each, the conditions of 4.2: 0 `read` (130,987), 1 `no_estimate`, 2 `burn_in`, 3 `lf_truth_missing`, 4 `lf_truth_out_of_range`, 5 `b_missing`, 6 `t_falls_not_positive`. 45 scopes x 7 = 315 rows. `rows_left` of step 5 is the size of the B set and of step 6 the size of the set (group `all`) of the case; the steps 0 to 2 are the same in every scope (check B05).
- Scope `event_a1` (the log): 0 `read` (64), 1 `before_first_run` (`tick < "2026-11-25T18:00:00.000Z"`). 2 rows.
- Order: the 45 record scopes (source outer, case inner), then `event_a1`. 317 rows.

## 11. Checks (`checks.csv`) and the order of work

Columns `id,description,expected,got,result`. `result` is one letter: `P` pass, `F` fail (stops the run), `I` information (never stops; its `expected` is blank). For a check that counts violations `expected` is `0` and `got` the count; for a check of a number `expected` and `got` are the two numbers (integers as integers; sha rows `<sha256>:<bytes>`; the MD5 row `<md5>:<bytes>`; a value of type `D` as `%.6f`). `description` is the id itself, character for character. No other text is written in this column. Order of work: unit tests (U), then the file checks S01 to S09 (a mismatch stops), then read the files, then S10 onward, the E, G and B checks in the order below, then the tables, then the checks that need tables (B04 to B12), then I and M rows. Any `F` stops (write `checks.csv` only). `checks.csv` holds its rows in the order of the table of this section (U01 to U24, S01 to S28, E01 to E09, G01 to G14, B01 to B12, I01 to I04, M01 to M09), whatever the order of work. Each row states the exact set of hours or rows it runs over.

| Id | Test (violations unless said) | Expected |
|---|---|---|
| U01_round | `floor(x + 0.5)`: `0.5 -> 1`, `2.4 -> 2`, `2.5 -> 3`, `-0.5 -> 0`, `-1.5 -> -1`, `8.49 -> 8`, `8.5 -> 9` | 0 |
| U02_key | the five `K` values of 2.1 | 0 |
| U03_time | epoch ms of `"2012-01-01 00:00"` is `1325376000000`; of `"1970-01-01 00:30"` is `1800000`; of `"2026-11-25T12:01:02.013Z"` is `1795608062013`; of `"2026-11-26 12:00"` is `1795694400000`; of `"2026-11-26 00:00"` is `1795651200000`; time to text of `1795694400000.0` is `2026-11-26T12:00:00.000Z`, of `1795608062013.4` is `2026-11-25T12:01:02.013Z`, of `0.0` is `1970-01-01T00:00:00.000Z`, of `1330473600000.0` is `2012-02-29T00:00:00.000Z`; the event form `"2015-06-20 12:00"` has key `398556` | 0 |
| U04_percentile | rule 2.2 on `x = 1, 2, ..., 2000`: `p = 0.025` gives `50.975`, `0.975` gives `1950.025` (1e-9); on `x = 1, ..., 11`: `p = 0.90` gives `10`, `0.99` gives `10.9` (1e-9), median `6`; median of `1, 2, 3, 4` is `2.5` | 0 |
| U05_mic | `mic("0.500000") = 500000`, `mic("-0.020000") = -20000`, `mic("10.000000") = 10000000`, `mic("-1.000000") = -1000000`; the written form of `-0.0000001` is `0.000000` with `mic = 0` | 0 |
| U06_hourly_read | map `{0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}`: `H(2250000) = 1250`; `H(1350000) = 1000`; `H(3150000) = 1500`; `H(1349999) = 1000`; `H(5400000) = 2000`; `H(8551000) = 4000`; `H(19350005)` missing; `H(2250000.5) = 1250.000138888889` (1e-9); range: 500.0 in, 499.9 out, 500000.0 in, 500000.1 out | 0 |
| U07_event_read | readings `(0, 100.0), (900000, 200.0), (1800000, 150.0), (6000000, 300.0), (9600000, 500.0)`: `E(450000) = 150`; `E(900000) = 200`; `E(1350000) = 175`; `E(0) = 100`; `E(-1)` missing; `E(3000000)` missing (a gap of 4,200,000 ms is not bridged); `E(1800000) = 150`; `E(6000000) = 300`; `E(7800000) = 400` (a gap of exactly 3,600,000 ms is bridged); `E(9600000) = 500`; `E(9600001)` missing | 0 |
| U08_clock | `clock(Q)` with `Qc = min(max(Q, 1400), 20000)`: `Q = 1000` and `1400` give `5.676885120152289`; `3000` gives `4.205951632159436`; `5000` gives `3.440066128281308`; `10000` gives `2.6188552085600927`; `20000` and `50000` give `1.9936833617872496` (each 1e-9); at `Q = 3000` the long end `1.23 * clock` is `5.173320507556106` and the short end `0.30 * clock` is `1.2617854896478307` (1e-9) | 0 |
| U09_tau_lags | `t = 1590987600000` (`2020-06-01T05:00:00.000Z`), `c = 4.2`: `tau = t + c * 3600000.0 = 1591002720000` (1e-3); `lagDR = 12129230.769230772`, `lagN = 3821538.4615384615` (1e-6 ms); `c = 4.0`: `lagDR = 11551648.351648353`, `lagN = 3639560.4395604394` (1e-6 ms) | 0 |
| U10_B | `DR` map `{k * 3600000.0 : 100.0 + 20.0 * k for k = 0, ..., 10}` (so `DR` is linear in time between placed times), `tau = 8 * 3600000.0 + 1350000.0 = 30150000.0`, `c = 4.0`: `F(xDR) = 195.82417582417582`, `F(xN) = 239.7802197802198` (1e-9); `B` floor `195.82417582417582`; `B` central `435.6043956043956`; `B` ceiling `495.54945054945057` (1e-9); the floor value does not read `F(xN)` (a map with the `xN` hours removed still gives the floor value) | 0 |
| U11_floor | `LFmap = {j * 3600000.0 : 1000.0 + 10.0 * j for j = 0, ..., 40 except j = 20}`: `m24(30 * 3600000.0 + 1350000.0) = 1070`; `m24(30 * 3600000.0 + 1350000.0 - 1.0) = 1060`; `m24(30 * 3600000.0 + 1350000.0 + 0.9 * 3600000.0) = 1070`; `m24` of an empty map is missing. States: `T_falls = 1070` with `m24 = 1070` is `ok`; `1069.999` is `break`; `m24` missing is `unknown`; `T_falls = 0.0` and `-5.0` are `impossible`; no `T_falls` is `na`; `T_LF = 1050` with `m24 = 1070` is LF-also-below, `T_LF = 1070` is not | 0 |
| U12_error | `((850 - 1000) / 1000) * 100.0` equals `-15` exactly (badly low); `((1150 - 1000) / 1000) * 100.0` equals `15` exactly (badly high); `((17 - 20) / 20) * 100.0` equals `-15` exactly; `((1149 - 1000) / 1000) * 100.0` is `14.9` within 1e-9 (within) | 0 |
| U13_cap | `L = 1500`, `rawUnc = 2600`, `corrUsed = 100` (`u = 2500`): `shown` of the cap rule `floor(min(u, 1.2 * L) + 0.5) = 1800`, `precap = 2500`, capped; `rawUnc = 1900`, `corrUsed = 100` (`u = 1800`, exactly `1.2 * L`): not capped; `rawUnc = 1901` (`u = 1801`): capped, `precap = 1801`; `L = 1500`, `rawUnc = 1700.5`, `corrUsed = 0`: `precap = 1701` | 0 |
| U14_classes | the rows of 7.5 for `(e_lf, e_falls, floor state)`: `(-20, -16, ok)` stays_low; `(-20, -15.0, ok)` stays_low; `(-20, -14.9, ok)` explained; `(-20, 0, ok)` explained; `(-20, 14.9, ok)` explained; `(-20, 14.9, break)` within_breaks_floor; `(-20, 0, unknown)` within_breaks_floor; `(-20, 15.0, ok)` turns_high; `(-20, 15.0, break)` turns_high; `(-15.0, -14.0, ok)` explained (it is badly low against Little Falls); `(-14.9, x, s)` is not badly low and is within against Little Falls; `(15.0, x, s)` is neither badly low nor within against Little Falls; of the within hours `(-10, 15.0)` turns high and `(-10, 14.9)` does not | 0 |
| U15_volume | window of 5 hours with values `100, 120, 110, 150, 90`: `S = 80`; values `-, 100, 130, -, 90` (a first hour missing): `h0` is hour 2, `S = 30`; enough data for `n_hours = 5`: 5 present yes, 4 present no (`4 >= 0.9 * 5` is false); `n_hours = 10`: 9 present yes, 8 no; `v_lf = 100`, `v_creeks = 40`: `v_b = 60` does not break, `v_b = 60.000001` breaks; `v_lf = 30`, `v_creeks = 40`: `rhs_negative = 1`; `b_ge10` for `v_b = 10`, `v_lf = 100` is 1, for `9.999` is 0; `b_ge25` for `25` is 1 | 0 |
| U16_placebo | `D = {j * 3600000.0 : float(j) for j = 0, ..., 799}`: `P1(799 * 3600000.0 + 1350000.0) = 439.5` (the median of the keys 80 to 799); `P1(799 * 3600000.0 + 1350000.0 + 1800000.0) = 439.5`; with the keys 80 to 439 removed (360 present) `P1 = 619.5`; with the keys 80 to 440 removed (359 present) `P1` is missing; `P2(500 * 3600000.0 + 1350000.0) = 164.0` (the value at `x - 336 * 3600000.0`) | 0 |
| U17_resample | `B = 3`, draw counts `c = (2, 1, 0)`, `S = (4, -2, 7)`, `N = (2, 1, 3)`: `num = 6`, `den = 5`, statistic of `d_bias` `1.2`, of `d_low` `120.0`; a draw with `c = (0, 0, 0)` has `den = 0` and is skipped; for `x_i` of `d_low`: a badly low hour against Little Falls that is within against the falls gives `-1`, the reverse gives `+1` | 0 |
| U18_boot_index | `(n * B) // 10^12`: `B = 85, n = 0 -> 0`; `B = 85, n = 999999999999 -> 84`; `B = 83, n = 0 -> 0`; `B = 83, n = 999999999999 -> 82`; `B = 7, n = 500000000000 -> 3`; the first cell of the first data row of `boot` is `343638232196`, index `29` for `B = 85` and `28` for `B = 83` | 0 |
| U19_periods | `2019-12-31T23:00:00.000Z` is design and `2020-01-01T00:00:00.000Z` is test; `2012-11-30T23:00:00.000Z` is burn-in and `2012-12-01T00:00:00.000Z` is design; design month index of `2012-12` is 0 and of `2019-12` is 84; test month index of `2020-01` is 0 and of `2026-11` is 82 | 0 |
| U20_dead | `DR0 = 20`, `Dead0 = 1`, `s = 10`: `Ndead` at `Dead = 3` is `40`; at `Dead = 0.5` is `20` (negative excess is clipped); the grid volume of values `[0, 6, 12, 6, 0]` above a start of 0 is `24 / 12.0 = 2.0`, of `[0, 3, 6, 3, 0]` it is `1.0`, so `s = V_DR / V_Dead = 0.5` for `V_DR = 1.0`, `V_Dead = 2.0` | 0 |
| U21_refute | `n_below = 12` gives `minutes_below = 60` and `refuted = 0`; `n_below = 13` gives `65` and `1`; `T_falls = P0` exactly is not below; the classification of 6.5 on five points with `x0 = 0`, end `= 100`: (Q missing, tau 50) missing; (tau -1, all present) outside; (T_LF missing, tau 150) missing (missing is tested first); (tau 101, all present) outside; (tau 50, all present, `T_falls = P0`) evaluated and not below; expected `n_outside 2, n_missing 2, n_eval 1, n_below 0` | 0 |
| U22_shares | `n_bl = 10`, `n_expl = 3`: `explained_share = 30.000000`; `p1_share = 20.000000`, `p2_share = 25.000000`: `net_share = 5.000000`; a blank `p2_share` makes `net_share` blank | 0 |
| U23_label | main label from the six nets (`floor` at the three clocks; `central` at the three clocks), on written strings: floor `30, 26, 25.000000`, central `20, 30, 40` gives `large`; floor `30, 26, 24.999999`, central `9.9, 9.0, -3` gives `small`; floor `30, 26, 24.999999`, central `9.9, 10.000000, 5` gives `in between`; floor `30, 26, blank`, central `5, 5, 5` gives `small`; floor `30, 26, blank`, central `5, 5, blank` gives `undefined`; floor `30, 30, 30`, central `5, 5, 5` gives `large` (and B12 would record both). Fixed lag: `k1` net `25.000000` gives `large`; `k1` `24.999999` with `k2` `9.999999` gives `small`; `k1` `24.999999` with `k2` `10.000000` gives `in between`; both blank gives `undefined`; `label_differs` is 1 when the labels differ and 0 when equal | 0 |
| U24_creek_group | the group rules of 3.2 on toy numbers: `DR(xDR) = 5.0`, `T_LF = 100.0`: creek hour (`5.0 >= 0.05 * 100.0`); `DR(xDR) = 4.999`: not; `Tc(i) = 110.0`, `Tc(Row(6)) = 100.0`: falls rising (`110.0 >= 1.10 * 100.0`); `Tc(i) = 109.9`: not; `Tc(Row(6))` undefined: not | 0 |
| S01_sha_hourly, S02_sha_drh, S03_sha_shadow, S04_sha_units, S05_sha_boot, S06_sha_event, S07_sha_ticks, S08_sha_events | one row per file of table 1.1 in table order: SHA-256 and bytes `<sha>:<bytes>` | table 1.1 |
| S09_sha_ticks_md5 | MD5 (hex, lower case) and byte length of `ticks`: `<md5>:<bytes>` | `46c312dc79d5f436d03cbe0561cb6df8:17320` |
| S10_shadow_rows | `shadow` data rows | 130987 |
| S11_shadow_fields | data rows of `shadow` whose number of fields is not 87; violations | 0 |
| S12_shadow_grid | in `shadow`: `predTs` of every row has the form `dddd-dd-ddTdd:00:00.000Z` (month 01-12, day 01-31, hour 00-23) and `K` is the previous row's plus 1, first row `367421`, last `498407`; violations | 0 |
| S13_shadow_header | each of the seven names of 1.2 for `shadow` occurs exactly once in the header; missing or repeated names; violations | 0 |
| S14_hourly_rows | `hourly` data rows | 130416 |
| S15_hourly_form | data lines of `hourly` that do not have exactly 12 fields, or whose timestamp is not of the form `dddd-dd-dd dd:00` or not strictly later than the previous line's, or with a non-blank `lf_discharge`, `broad_run` or `seneca` that is not a number above 0 (a number = a field matching `^-?[0-9]+(\.[0-9]+)?$`); violations | 0 |
| S16_drh_rows | `drh` data rows | 130987 |
| S17_drh_form | the header is `timestamp,dr_discharge`; data lines of `drh` that do not have exactly 2 fields, or whose timestamp is not the previous line's plus one hour (the first is `2011-12-01 05:00`, the last `2026-11-09 23:00`), or with a non-blank value that is not a number of 0.0 or more (a number = a field matching `^-?[0-9]+(\.[0-9]+)?$`); violations | 0 |
| S18_drh_blank | blank `dr_discharge` in `drh`, before `2020-01-01 00:00` and from it (`<before>:<from>`) | `1102:34` |
| S19_units_rows | `units` data rows | 225 |
| S20_units_kinds | `units` rows by `kind` in the order `event:small:bump:recession` | `53:33:86:53` |
| S21_units_periods | rises (`kind` `event` or `small`) by `period` text, `pre2020:from2020` | `36:50` |
| S22_boot | `boot` data rows and columns, `<rows>:<columns>` | `10000:100` |
| S23_events_rows | `events` data rows and fields per row (every row the same), `<rows>:<fields>` | `87:47` |
| S24_event_rows | `event` data rows | 8654 |
| S25_event_series | readings per series in the order of 1.2 (s1 to s10), joined by `:` | `1176:395:392:393:1185:1187:394:1182:1175:1175` |
| S26_event_form | data lines of `event` that do not have exactly 5 fields, or with `time_utc` not of the form `dddd-dd-dd dd:dd` or whose epoch ms is not a multiple of 300000, or with a blank or non-numeric `value`, or whose time is not strictly later than the previous reading of the same series, or that lie more than 3600000 ms after the previous reading of the same series; violations | 0 |
| S27_ticks_rows | `ticks` data rows | 64 |
| S28_ticks_form | data rows of `ticks` that do not have exactly 32 fields, or whose `tick` is not later than the previous row's, or with a blank `lf_q`, `lf_qT`, `dr_q`, `dr_t`, `corr_unc`, `ceil_lim`, `final_cfs` or `due`, or with `ceil_bound` not `true` or `false`; violations | 0 |
| E01_log_lf_value | rows of `ticks` whose `lf_qT` equals the epoch ms of a reading of the series s9 and whose `lf_q` differs from that reading's `value` (numbers); violations | 0 |
| E02_log_dr_value | rows of `ticks` whose `dr_t` is not the epoch ms of a reading of the series s7 or whose `dr_q` differs from that reading's `value`; violations | 0 |
| E03_log_lf_absent | information: rows of `ticks` whose `lf_qT` is not the time of any reading of s9 (the last run's reading lies after the end of the pull) | |
| E04_dead_scale | information: `s` of 6.2 (`%.6f`) | |
| E05_dead_grid | grid points of 6.2 (577) at which `DRev` or `DEADev` is missing; violations | 0 |
| E06_dead_volume | `V_Dead` of 6.2 is above 0.0 and `DR0`, `Dead0` are present; violations (0 or 1 or 2) | 0 |
| E07_a2_grid | grid points of A2 for the two window ends, `<e1>:<e2>` | `289:433` |
| E08_a1_rows | rows of `A1_event_rows.csv` and of `A1_deadshape_rows.csv`, `<n>:<n>` | `232:232` |
| E09_p0 | information: `P0 = LFev(x0)` of 6.5 (`%.6f`) | |
| G01_design_all, G02_test_all, G03_design_lf_rising, G04_test_lf_rising, G05_design_rl_large, G06_test_rl_large, G07_design_rl_large_creekfed, G08_test_rl_large_creekfed, G09_design_rl_large_notcreek, G10_test_rl_large_notcreek, G11_design_rl_large_shareunk, G12_test_rl_large_shareunk | the counts of `groups.csv` column `n_base` for the groups and periods named, against 3.2.3 (`got` the count, `expected` the table's) | 60663, 60120, 4428, 4514, 275, 452, 167, 159, 108, 293, 0, 0 |
| G13_rises | selected rises: design, test; creek-fed: design, test; not creek-fed: design, test; unknown: design, test (`got` is `8:13:5:5:3:8:0:0`) | `8:13:5:5:3:8:0:0` |
| G14_limb_overlap | estimate hours of the base set lying in the limbs of two selected rises | 0 |
| B01_lfcap_lfq | estimate hours (all periods) at which the text of `lfCap` differs from the text of `lfQ`; violations | 0 |
| B02_shown_recomputed | estimate hours (all periods): `floor(min(u, 1.2 * L) + 0.5)` differs from `predictedCFS` (number equality); violations | 0 |
| B03_est_counts | estimate hours in `shadow`, base set design, base set test, `<all>:<design>:<test>` | `129534:60663:60120` |
| B04_partition | rows of `B3_transition.csv` where `n_stays_low + n_explained + n_within_breaks_floor + n_turns_high` differs from `n_bl`, or `n_bl + n_within_lf > n`; violations | 0 |
| B05_accounting_steps | in `row_accounting.csv`, the scopes whose `rows_left` of step 2 differs from the `real_central_floor` value; plus, for the nine real main cases, the sum over both periods of `groups.csv` `n_<case>` of the group `all` differing from `rows_left` of step 6 of the scope `real_<case>`; violations | 0 |
| B06_floor_partition | rows of `floor_check.csv` where `n_floor_ok + n_floor_break + n_floor_unknown` differs from `n_set`; violations | 0 |
| B07_b_monotone | hours of the base set with `LFt` present, at each clock, for which `B` is present in all three scenarios of the real source and `B(floor) <= B(central) <= B(ceiling)` fails (the creek flow is never negative, B09); violations | 0 |
| B08_set_nesting | for the group `all` and each period and clock, in `groups.csv`: the size of the `floor` set is below the size of the `central` set, or the `central` below the `ceiling` (a larger `B` can only remove hours); violations over the 6 period-clock pairs | 0 |
| B09_creek_nonneg | values of `DRmap` and of the readings of s7 and s8 that are below 0.0; violations | 0 |
| B10_interval_order | rows of `B2_intervals.csv` with a non-blank `lo` above `hi`, or with `n_valid + n_skipped` not 2000; violations | 0 |
| B11_reading_counts | for the nine main cases and both numbers, the counts `n_bl` and `n_expl` of the rows `case_main` of `reading_rule.csv` against `B3_transition.csv` (source `real`, group `lf_rising`, period `test`, the same number: `n_bl`, `n_explained`); violations | 0 |
| B12_both_labels | information: 1 if both the "large" and the "small" condition of 8.3 hold for the main label, for the number `shown` and for the number `precap`, else 0; `<shown>:<precap>` | |
| I01_hard_flag_old | information: base-set hours with `truthDependentHard == "1"` in `shadow` (not dropped anywhere in this look), `<design>:<test>` | |
| I02_b_missing | information: hours dropped at step 5 (`b_missing`) of the scope `real_central_floor` and of `real_central_ceiling`, `<floor>:<ceiling>` | |
| I03_impossible | information: rows of kind `impossible` in `listing_rows.csv` | |
| I04_placebo_sets | information: hours of the set of `real_<case>` (group `lf_rising`, period `test`) that are not in the set of `p1_<case>` or of `p2_<case>`, summed over the nine main and six fixed-lag cases, `<p1>:<p2>` | |
| M01_err15_margin | information: the number of (case, hour, number, truth) quadruples, summed over the nine real main cases: for each case each hour of its set (group `all`) gives four values, `e_lf` and `e_falls` for `shown` and for `precap`; the quadruples with `0 < abs(abs(e) - 15.0) < 1e-9` | |
| M02_err15_exact | information: the same quadruples with `abs(e) == 15.0` exactly | |
| M03_cap_margin | information: base-set hours with `0 < abs(u - 1.2 * L) < 1e-9 * max(1.0, abs(u))` | |
| M04_floor_margin | information: hours of the sets of the nine real main cases (group `all`, summed over the cases) with `m24` present and `abs(T_falls - m24) < 1e-9` (0 included) | |
| M05_round_margin | information: base-set hours with `abs((u + 0.5) - floor((u + 0.5) + 0.5)) < 1e-9` (0 included) | |
| M06_tau_margin | information: rows of `A1_event_rows.csv` with a `tau` for which `abs((tau - floor(tau)) - 0.5) < 1e-6` | |
| M07_lfrise_margin | information: base-set hours with `Row(6)` having a non-blank `lfCap` and `0 < abs(L - 1.10 * L6) < 1e-9 * max(1.0, abs(L))` [source: cb C2] | |
| M08_creek_margin | information: base-set hours at the central clock with `T_LF` in range, `DR(xDR)` present and `abs(DR(xDR) - 0.05 * T_LF) < 1e-9 * max(1.0, abs(T_LF))` | |
| M09_fallsrise_margin | information: base-set hours with `Tc(i)` and `Tc(Row(6))` defined and `abs(Tc(i) - 1.10 * Tc(Row(6))) < 1e-9 * max(1.0, abs(Tc(i)))` | |

Stopping checks: every row with result `F`. Information rows (result `I`) never stop. The rows are counted by the number of distinct ids above (S01 to S08 and G01 to G12 each count as the individual ids they name); the total is 100 (U 24, S 28, E 9, G 14, B 12, I 4, M 9), stated in 9.2 item 19 and checked by the compare tool (12).

## 12. Compare tool (contract) [source: cb 15]
`compare_analysts.py` (standard library; written separately from this file by the orchestrator, placed in this folder). After both analysts finish, from this folder: `python3 -I compare_analysts.py py r`.
1. It looks at the 20 `.csv` files of 9.2 (other files are ignored; a `.csv` of another name on one side only, or a file missing, empty or with another header on one side, is a difference). Expected headers are those of 9.2 and the numbers of data rows are those of 9.2 (`listing_rows.csv` has no fixed count: the two sides must agree, and the compare tool takes the expected key values of `listing_rows.csv` from the two sides, which must agree).
2. Key columns, which must equal the expected values in the expected order on both sides: `A1_event_rows.csv` and `A1_deadshape_rows.csv` `tick,clock`; `A2_volume_share.csv` `end,clock,scenario`; `A3_per_sqmi.csv` `series`; `A4_peaks.csv` `site,parameter`; `A5_refuted.csv` `view,clock,scenario`; `groups.csv` `period,group`; `floor_check.csv` `period,group,clock,scenario`; `listing_rows.csv` `kind,clock,scenario,period,predTs`; `B1_share.csv` `source,period,group,scenario`; `B2_errors.csv` `source,period,group,number,clock,scenario`; `B2_envelope.csv` `period,group,number,stat`; `B2_intervals.csv` `period,group,number,scenario,stat`; `B3_transition.csv` `source,period,group,number,clock,scenario`; `B4_level.csv` `source,period,clock,scenario`; `B5_rises.csv` `unit_id,clock,scenario`; `B5_summary.csv` `period,clock,scenario`; `reading_rule.csv` `row_type,number,clock,scenario`; `checks.csv` `id`; `row_accounting.csv` `scope,step`. (`reading_rule.csv` rows of type `case_main` are unique by `number,clock,scenario`; `case_lag` and `label` by `number,scenario`.)
2a. Column types are those of 9.2 (`T`, `I`, `D`). Text and integer columns are compared as text; a `D` column within 0.01 (absolute) in step 2 and exactly in step 1. The format guard applies to integer and decimal columns.
3. Step 1, exact text: for each file whether the two are byte for byte equal. `checks.csv`, `row_accounting.csv`, `groups.csv`, `floor_check.csv`, `A5_refuted.csv`, `B5_summary.csv`, `reading_rule.csv` and `B3_transition.csv` must be equal as text (tolerance 0), or the result is `DIFFER`.
4. Step 2, numeric fall-back for the others: every integer and text column equal as text; every `D` column within 0.01 (absolute); a number written with a different number of decimals is a FORMAT difference; a blank against a number is a difference.
5. Format guards on both sides: no leading or trailing space, no quote, no CR, no BOM, a final newline; every numeric cell is empty or matches `^-?[0-9]+(\.[0-9]{6})?$`; the literal `-0.000000` is never present.
6. It prints one line per file, `BYTE-IDENTICAL: yes|no`, and as the last line `AGREE` only if every file passes steps 1 to 5, else `DIFFER`. If the run stopped after `checks.csv`, the other files are missing and the result is `DIFFER`. Exit status 0 only for AGREE. If the analysts differ, stop and find the cause; never average or pick one.

## 13. The order of the owner's report (written by the orchestrator, not by the analysts)

1. **The weak spot first.** There is no gauge at Great Falls. Only Difficult Run and Dead Run are measured below the falls; the rest is scaled by area. The three values of `k` are scenarios of AREA, never bounds on water. This look measures the water that joins below the falls; it does not measure the creek water that joins above the falls and passes the falls without the app seeing it (Sugarland Run, Muddy Branch, Watts Branch and others). What is left of the app's miss after the below-falls water is taken off is a residual: it contains that blindness, errors of every other kind, and the error in the below-falls water itself. It is not a bound on the blindness above the falls.
2. **The floor scenario first** (the measured creek alone, measured up to its timing), then the central and ceiling scenarios, plainly labelled as scenarios.
3. **The checks that can fail, before any result:** the cases refuted for the event (`A5_refuted.csv`), each named as refuted and part of no range of the event; the floor-state counts and the impossible rows (`floor_check.csv`, `listing_rows.csv`); the rises that break the volume check (`B5_summary.csv`); and the placebo rows (sources `p1` and `p2`) beside every share that is read as creek water. For each case the report gives `minutes_below` beside `5 * n_below_lf_alone`, and says "near the line" for any case whose `minutes_below` or `5 * n_below_truthgrid` lies between 45 and 75 minutes. The checks B04, B06, B07, B08 and B11 pass by construction in correct code; they are consistency checks and the report does not cite them as the checks that can fail.
4. **Part A, the event** (provisional readings; a USGS revision can move every number): A1 with the floor scenario first; the app's shown number and its number before the cap always side by side, with the hours where the cap holds marked (there the shown number is 120% of Little Falls and says nothing about the model); the measured clocks beside the app's own clock; A2 at both window ends; the Dead Run shape as the second view (the report states the scale `s` of check E04 and the largest `n_dead` of `A1_deadshape_rows.csv` beside the peak of Difficult Run in `A4_peaks.csv`, and says that a refutation of this view is a refutation of the shape, not further evidence against the main view; rows with state `impossible` are named as such); A3 as a footnote; A4; A5.
5. **Part B, the record:** B1 and B4 (the level), B2 with the creek effect as a paired difference at one clock and its intervals (floor and central scenarios, central clock), the column "creek and clock together" in its own place and labelled; B3 for Little Falls rising hours, falls rising hours and creek hours; B5; B6. The group `falls_rising` is picked on the falls truth itself (central scenario), so the errors against `T_falls` on it lean low by selection; the report says so beside every `falls_rising` table. When all unrefuted cases share one scenario, the `_unrefuted` range of `B2_envelope.csv` is a range over clocks only; the report then says so.
6. **On creek hours every table carries the line:** "the change on these hours is large by construction; it shows how much, not whether."
7. **The reading** of section 8 with its numbers: the label, the explained shares, both placebo shares, the net shares and the fixed-lag sensitivity; if any fixed lag gives another label it is said in the same sentence as the label. Hours that turn badly high are their own row. The sentence that states the label also says, for each of the two branches (`large`: floor scenario; `small`: central scenario), whether the scenario it rests on is refuted for the event at any clock, and the value of B12. It states the `shown` label of `main` first and the `precap` label of `main` in the same sentence.
8. **What the look cannot show:** the scaling by area cannot be tested here (one creek's rise stands for the others; runoff per square mile differs between neighbouring creeks); most of what the construction leaves out pushes one way, it makes the app look better on rising hours (a pure shift of a sharp creek pulse; land above the falls inside the 130 square miles; the Little Falls intake of the Washington Aqueduct, 0 to about 43 cfs, zero in autumn 2026); the cap; hourly medians flatten sharp creek peaks; the event readings are provisional; the app leans slightly high on average against the flow at the falls because its corrections were learned against Little Falls (B4, placebos); the replay is not the live app; the distance from the Difficult Run gauge to its mouth is ignored; the look says nothing about the app's blindness to ungauged creeks above the falls; it is not the A5 backtest, does not choose the lag of TODO row A5 and does not apply that row's gate; no `k`, lag or share is a proposal for a change; the standing decision against an inflow term holds.
9. The report quotes no number from the plan's section 6 (frozen expectations) as a result and no rough count of the plan audit.

## 14. Open points for the orchestrator

Every place where the plan allows more than one reading, with the choice made and the reason. Numbers in this list are counts of rows or files, never results.

1. **An eighth input file.** The large rises (group `rl_large`, the plan's "rising limbs of the large rises") need the rise list `rising_limb_events_python_v39.csv` (`event_class`, `kept`, `rl_start`, `rl_end`), which is not among the seven files named in the task. `units.csv` alone cannot give the 21 selected rises. Added as input `events` with the SHA-256 and size of the clock build's table; it is read only for that rule.
2. **`Q` of the clock on the record is `lfCap`** of the OLD row (the Little Falls flow the model holds). The clock build used `clockQ` of the NEW replay file, which is not an input here. The writer counted, over the 129,534 estimate hours of both files, that the text of `lfCap` equals the text of `lfQ` and that `clockQ` of the NEW file equals `lfCap` (0 differences beyond 1e-9). Check B01 keeps the first equality in force.
3. **Hard flags are not a rule here.** The clock build dropped hours with `truthDependentHard == "1"` in either run because they depend on each run's own truth hour. This look has one run and its own truths at other times, and the plan lists no such rule ("all hours with an estimate and both truths"). No hour is dropped for a hard flag; check I01 counts them for the record.
4. **The set of a case is one set for both truths.** Hours with `B` missing, with `T_LF` missing or out of range, or with `T_falls <= 0` are dropped from the case for BOTH the comparison against `T_LF` and against `T_falls`, so the creek effect is a paired difference on the same hours (plan 2). The comparison against `T_LF` therefore changes a little between scenarios (the sets shrink as `B` grows); `groups.csv` shows the sizes. B1 and B4 use the B set (T_falls not needed), because there `B` itself is judged.
5. **The event rule that refutes a scenario (6.5).** The plan says "between 26 November 12:00 and 28 November 00:00" and "for more than 60 minutes in total" without a grid or a clock flow. Choice: a 5-minute grid of ESTIMATE times (25 November 12:00 to 28 November 00:00, 721 points), the clock set by the Little Falls reading at the estimate time itself (A1 uses the reading the run held, about 11 minutes older), the window applied to the truth time, each evaluated point standing for 5 minutes, `T_falls < P0` strict. Reason: it is the A1 construction on a dense grid, with no new definition of the clock; the window is on the truth time because that is where `T_falls` lives. Cost: the time below the flow is measured in estimate time, which differs from truth time when the clock changes quickly.
6. **Clock flow on grids of arrival times (A2 and the volume check, 7.8).** On a grid of arrival times the estimate time that would set the clock is not known; the clock is read at the Little Falls flow at the arrival time itself (A2: `LFev(x_i)`; volume check: the hourly value at that hour). Reason: no circularity, no new data. Cost: on a steep rise the arrival-time flow is larger than the flow at the estimate time, so the clock is shorter and the creek pulse is read later in its hydrograph than in A1. The alternative (fixed point per grid point) was rejected as a new rule.
7. **Two different bases in A2 and in the volume check.** A2 follows the plan's words ("creek bases are their flows at 26 November 12:00 UTC"): each creek part is clipped at zero against its own base. The volume check follows the plan's words for it ("the amount above the value at the window's first hour"): `B` as a whole against its own first value. The two definitions differ slightly when the two parts rise at different times; both are as the plan states.
8. **The per-row floor, read literally, is also broken by a falling river.** On a falling river `T_LF` itself is below the lowest value of the previous 24 hours, so every such row breaks the floor with or without `B`. The rule is kept as written (a row that breaks it never counts as explained) and the count of breaks that `B` did not cause (`T_LF < m24`) is reported beside it (`n_break_lf_also_below`). The floor is informative on rising hours; on other groups its count is large by construction.
9. **`unknown` floor state** (no Little Falls value among the 24 keys): treated as not passing (cannot be explained), counted in its own column. Reason: a claim of "explained" needs the floor to be confirmed.
10. **The Dead Run shape (6.2).** `N` = Difficult Run's own starting flow plus Dead Run's excess over its start, scaled so that the excess volumes (26 November 00:00 to 28 November 00:00, 5-minute grid, above each flow at the start) are equal. Only the `central` and `ceiling` scenarios differ from the main view; the floor scenario has no `N` part. It is a view on the event only (A1 second file, A5).
11. **The reading rule judges both numbers (changed in 1.1, review F1).** The label for `shown` stays the plan's label (the plan's question is about what the app shows); the same rows and a label are computed for `precap` and stated in the same sentence, as for the fixed lags. `n_bl_capped` in B3 shows how many badly low hours are capped.
12. **Placebos (4.4, 7.10).** P1: the 720 keys ending at the last key whose placed time is at or before the look-up time (so the hour of the look-up itself is inside the window; a departure from the plan's "the 30 days before", of one value in 720), the median of the present values, missing when fewer than 360 (half) are present. P2: the value read 336 hours earlier. The plan says "with a rule for missing values" and names none; the half rule is the writer's. Group memberships stay those of the real data. The placebo tables are B1, B2, B3 and B4 (as rows with sources `p1`, `p2`; changed in 1.1, review F2); the envelope and the intervals use the real source only.
13. **The label (8.3).** The plan says "large if the net share is at least 25% in the floor scenario on all three clocks; small if below 10% in the central scenario on all three clocks". Choices: the net share is the explained share minus the larger placebo share, in percentage points; `large` is tested before `small`; undefined nets give `undefined`; the fixed-lag rows use the central clock only (one clock) and the same thresholds with `k = 1.0` (large) and `k = 2.0` (small); `label_differs` compares the lag label with the main label. The label is computed on the written six-decimal strings so that both languages agree.
14. **Ranges and refuted cases (7.3).** The plan says a refuted scenario "is not part of any range". The refutation is per (clock, scenario) from the main view of A5. `B2_envelope.csv` gives both ranges (all nine cases, and the cases that are not refuted), so that nothing is hidden and nothing refuted is read as a range. The event check does not test the record; the record's own checks (floor per row, volume per rise) do.
15. **Rises of B5.** "The clock study's list, windows as given there": the 86 units of kind `event` or `small` (the kinds that are rises; `bump` and `recession` are not), windows `[a, b]`, the nine cases.
16. **Intervals (7.4).** 2,000 resamples = data rows 1 to 2000 of `boot`; more than 100 skipped draws (5%) blanks the interval; the three paired differences are the intervals reported (low, high, bias). No label is written for an interval.
17. **A1 rows without a truth.** Rows whose truth time lies beyond the last Little Falls reading (28 November 01:50 UTC) are kept with blanks ("as far as the readings reach"), so the row count is fixed at 58 x 4 = 232.
18. **`lf_rising` on the event.** The log row 6 positions earlier, accepted when its tick is 6 hours before within 10 minutes; the plan's "the run 6 hours earlier". Uses the Little Falls reading the run held (`lf_q`), as the plan's "the Little Falls reading of the run".
19. **The app's own clock in A1** is a fourth clock row with `tau = due` exactly (not the staircase of the replay tool); Little Falls is read at `due` by linear interpolation. The plan asks for "the truth the app's own clock (`due`) would use".
20. **Event reads across gaps (2.4).** Linear between neighbours at most 60 minutes apart; a longer gap gives missing; no extrapolation; an exact reading time returns the reading. The plan says "linear interpolation between readings".
21. **Floor on the event (2.6)** uses the raw 5-minute readings of Little Falls in the 24 hours before the truth time (the hourly medians of the record are the record's equivalent).
22. **Group `creek_hours`** requires `T_LF` in range as well as `DR` present (the denominator must be a valid truth). Membership is decided at the central clock only.
23. **Contradictions or non-computable points found in the plan (none stops the work):** (a) the plan names no clock flow for the grids in the event floor rule and the volume windows (5, 6); (b) the plan's per-row floor is unsatisfiable on falling water (8); (c) the plan's input list omits the rise list (1); (d) "no value missing at the needed times in the test years" for Difficult Run holds only at the whole hours: 34 test-year hours are blank in the file, so a look-up near them uses the one-neighbour rule of 2.3 or is missing, and rows with a missing creek value are dropped and counted at step 5 (`b_missing`); (e) in the volume check an arithmetic right side can be negative (`rhs_negative`), which makes every such rise "break" the check; counted apart; (f) for creek-fed splitting the plan's "clock study's creek share" has three columns; the lower leg (`share_lower`) is used as in the clock build.
24. **Structural counts the writer made (data coverage only):** `shadow` 130,987 data rows, 129,534 with an estimate (60,663 design, 60,120 test); `lfCap` equals `lfQ` as text on all of them; group `lf_rising` 4,428 design and 4,514 test; `drh` 130,987 rows, 1,136 blank (1,102 before 2020, 34 from 2020); `event` 8,654 rows in ten series with the counts of check S25 and constant steps (5 or 15 minutes; one 30 minute gap, in the Edwards Ferry stage); `ticks` 64 rows from `2026-11-25T12:01:02.013Z` to `2026-11-28T03:01:01.661Z`, 58 of them from 18:00; the log's `lf_q` and `dr_q` equal the event readings at their reading times on all rows whose time is in the pull (E01, E02; one run's Little Falls reading time, 02:50 on 28 November, lies after the end of the pull); the last Little Falls reading of the pull is at `2026-11-28 01:50` and the last Difficult Run reading at `02:15`.

## 15. Not part of this specification
No analysis beyond those named in the plan. No change to the app. No use of the plan's section 6 (frozen expectations) or the audit's rough counts as expected values anywhere in the checks. No Dead Run record before the event.

## 16. Changes from 1.0 to 1.1 (from the independent review `SPEC_REVIEW.md`; all 21 findings accepted by the orchestrator)

| Finding | What changed | Section |
|---|---|---|
| F1 (major) | The reading rule judges both numbers: `number` column, `precap` rows and `precap` label (8.1, 8.2, 8.3); `reading_rule.csv` 40 rows; B11, B12 and the report sentence follow | 8.1, 8.2, 8.3, 9.2 (18), 11 (B11, B12), 12, 13 (7), 14 (11) |
| F2 (major) | Placebos also in B2: `source` column, 756 rows; envelope and intervals on the real source only | 7.2, 7.3, 7.10, 9.2 (11), 12, 14 (12) |
| F3 (major) | A5 gets `n_below_lf_alone` and `n_below_truthgrid` (information; `refuted` unchanged); "near the line" rule in the report | 6.5, 9.2 (6), 13 (3) |
| F4 (major) | `refuted_event` column in B2, B3 and `reading_rule.csv`; the label sentence says which branch rests on a refuted scenario | 7.2, 7.5, 8.2, 9.2, 13 (7) |
| F5 (major) | Report note on the Dead Run shape (no change to the computation) | 13 (4) |
| F6 (major) | Rows with `clock = app` carry no creek water or flow at the falls (A1 and the Dead Run file) | 6.1, 6.2 |
| F7 | `m24` of A1 blank beyond the last Little Falls reading or without `t_lf` | 6.1 |
| F8 | Row order of `checks.csv` stated | 11 |
| F9 | M01 and M02 count (case, hour, number, truth) quadruples | 11 |
| F10 | U21 gets a fixed input | 11 |
| F11 | "a number" defined in S15 and S17 | 11 |
| F12 | R `sum()` caveat restored | 2.2 |
| F13 | `dr_age_min` added to A1 (38 columns) | 6.1, 9.2 (1) |
| F14 | A5 clock wording corrected | 6.5 |
| F15 | `n_within_breaks_floor_lf_below` in B3; `lf_also_below` in the listing | 7.5, 7.9, 9.2 (9, 14) |
| F16 | Information check I04_placebo_sets; checks total 100 | 11, 9.2 (19) |
| F17 | P1's inclusion of the look-up hour noted as a departure | 14 (12) |
| F18 | Information label row `main_central` and `label_differs_central` | 8.2, 8.3 |
| F19 | `note_id` in B1 | 7.1, 9.2 (10) |
| F20 | Report notes (falls_rising selection, range over clocks only, consistency checks, wording of open point 14) | 13 (3, 5), 14 (14) |
| F21 | Restrictions stated: envelope covers the B2 statistics only; the floor listing covers `lf_rising` hours that would otherwise be explained | 7.3, 4.6 |

Totals in 1.1: 20 files; checks 100; rows: `A1_event_rows` 232, `A1_deadshape_rows` 232, `A2` 18, `A3` 4, `A4` 10, `A5` 15, `groups` 16, `floor_check` 126, `listing_rows` variable, `B1` 126, `B2_errors` 756, `B2_envelope` 252, `B2_intervals` 168, `B3` 324, `B4` 54, `B5_rises` 774, `B5_summary` 18, `reading_rule` 40, `row_accounting` 317.

### Changes from 1.1 to 1.2 (second pass of `SPEC_REVIEW.md`; accepted by the orchestrator)

| Finding | What changed | Section |
|---|---|---|
| R1 | The values of `label_differs`, `label_differs_central` and `label_differs_number` stated for every kind of label row | 8.3 |
| R2 | The report note on the Dead Run view and the note on the `_unrefuted` range carry no expectation about the outcome | 13 (4, 5) |
| R3 | Open point 5 agrees with 6.5 on the clock (the reading at the estimate time itself) | 14 (5) |
| R4 | `dr_age_min` is written on `app` rows (it describes the run, not creek water) | 6.1 |
