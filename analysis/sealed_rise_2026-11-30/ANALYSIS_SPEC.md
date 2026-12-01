# Analysis specification: opening the sealed rise (version 1.1)

Audience: two analysts who never see each other. One writes Python 3 (standard library only), one writes base R. You see only this file and the two data files. Your output files must be identical byte for byte.

## 0. Conduct

1. Read only this file and the two input files (section 1). Read nothing else. Write only into your own folder: `py/` (Python) or `r/` (R) under `analysis/sealed_rise_2026-11-30/`. No network, no installs.
2. One program each: `py/run_all.py` (run as `python3 -I py/run_all.py`) and `r/run_all.R` (run as `Rscript --vanilla r/run_all.R`), both run from `analysis/sealed_rise_2026-11-30/`. It writes the nine files of section 8 into its own folder.
3. If a rule is ambiguous, silent, or a field is not as described, write the question and the reading you took into `README.md` in your folder (`py/README.md` or `r/README.md`). Never guess silently. If no reading is possible, stop, write no output files and say why in the README.
4. Interpret nothing. Compute mechanically and write files. The only words written are the labels of section 7.
5. Python: never `round()`, `sum()`, `statistics`. R: never `round()`, `format`, `paste` of a number, `write.csv`; first line `Sys.setlocale("LC_COLLATE", "C")`. Floats are never summed in this study; counts are integers.
6. R: read each CSV with `readLines`, drop a trailing `\r` if present, and split a line with `strsplit(paste0(line, "x"), ",", fixed = TRUE)` (the sentinel `x` keeps a trailing empty field; remove it from the last field). Python: read the file as text, split it with `text.split("\n")`, drop one final empty element, and split a line with `line.split(",")`. In both languages any other empty line is a stop. Files have no quotes and no field holds a comma. A field count different from the header's is a stop.
7. R: every time, key and millisecond is a double (never `as.integer`, never the suffix `L`). A look-up of a row or a reading that is outside its array returns "absent" through ONE function; never index with 0 or a negative number.
8. Both languages call the same C library for `exp`, `log` and powers. Python: `math.exp`, `math.log`, `**`. R: `exp`, `log`, `^`. Never `log1p`, `expm1`, `log10`, `x*x`, or a fraction as an exponent.
9. Every expression is evaluated in the order and with the parentheses written here. A product written "(a * b) * c" is formed as written. Literals such as `3600000.0` are doubles.

## 1. Inputs (relative to `analysis/sealed_rise_2026-11-30/`)

### 1.1 `data/tick_log_rise.csv`
One header line and 86 data lines, `\n` line ends, 34 columns, comma separated. Columns, in order:
`tick,lf_q,lf_qT,por_q,por_qT,ef_h,ef_hT,dr_q,dr_t,dr_why,sen_q,br_q,goose_q,mono_q,raw_cfs,corr_c,corr_unc,corr_bin,corr_st,ceil_lim,ceil_bound,final_cfs,trv_gf2lf,trv_stop,trv_t,due,slot,out,ver,adv_ef,adv_lfr,adv_lfe,in_tC,ef_type`.
Only these are used: `tick` (text such as `2026-11-28T23:01:01.043Z`), `lf_q` (Little Falls flow held by the run, cfs), `lf_qT` (its reading time, integer epoch milliseconds), `ef_h` (Edwards Ferry stage, ft), `ef_hT` (its time, ms), `corr_unc` (the model before the cap), `ceil_lim` (the cap), `ceil_bound` (text `true` or `false`), `final_cfs` (the shown value), `out` (text), `in_tC` (water temperature, deg C; empty = absent), `ef_type` (text; empty = absent). All numbers are plain decimals with at most 2 decimals; parse with `float` / `as.numeric`. An empty field is absent; never turn it into 0.
On a row with `out` equal to `predicted`, the fields `lf_q, lf_qT, corr_unc, ceil_lim, ceil_bound, final_cfs` must be non-empty and `ceil_bound` must be `true` or `false`; otherwise stop (rule 0.3).

### 1.2 `data/readings_rise.csv`
Header `time_utc,t_ms,site,parameter,value,value_raw,qualifier,service`. Only `t_ms` (integer epoch ms), `site`, `parameter`, `value` are used. `value` is already empty wherever a reading counts as absent; do not test `qualifier` or `value_raw`. Three series, by (site, parameter):
- LF: `01646500`, `00060` (Little Falls flow, cfs, 5-minute steps)
- DR: `01646000`, `00060` (Difficult Run flow, cfs, 15-minute steps)
- EF: `01644148`, `00065` (Edwards Ferry stage, ft, 15-minute steps)

Build each series from the rows of its (site, parameter) with a non-empty `value` (rows with empty `value` are dropped first, before anything else), as a list of (r, v), `r = float(t_ms)`, `v = float(value)`, ascending in `r`. Two rows with one `r` in one series is a stop.

## 2. Time

- Time strings have fixed positions `YYYY-MM-DDTHH:MM:SS.mmmZ`: `Y = s[0:4], M = s[5:7], D = s[8:10], HH = s[11:13], MM = s[14:16], SS = s[17:19], mmm = s[20:23]`.
- `days_from_civil(Y, M, D)`, integers, floor division (Python `//`, R `%/%`): `y = Y - (1 if M <= 2 else 0); era = y // 400; yoe = y - era * 400; mm = M + 9 if M <= 2 else M - 3; doy = (153 * mm + 2) // 5 + D - 1; doe = yoe * 365 + yoe // 4 - yoe // 100 + doy; days = era * 146097 + doe - 719468`.
- Epoch ms of a time string: `((days * 86400 + HH * 3600 + MM * 60 + SS) * 1000) + mmm`, as a double. A time given without milliseconds (a literal in this file) has `mmm = 0`.
- `t` of a run = epoch ms of its `tick`. The **hour name** of a run = `tick[0:13]` (for example `2026-11-28T23`). The **hour key** = `days * 24 + HH` (integer).
- Constants (epoch ms of these literal times, formed with the function above): `SEEN_MS` = 2026-11-29T01:50:00.000Z; `FALL_START_MS` = 2026-11-28T12:00:00.000Z; `FALL_END_MS` = 2026-11-30T18:00:00.000Z; `FALL_CUT_MS` = 2026-11-30T00:00:00.000Z.
- **ISO of a millisecond value `x`** (display only): `m = floor(x)` (truncation, not `floor(x + 0.5)`); `ms = m mod 86400000`; `days = m div 86400000` (both floor); `HH = ms // 3600000; MM = (ms % 3600000) // 60000; SS = (ms % 60000) // 1000; mmm = ms % 1000`; `civil_from_days`: `z = days + 719468; era = z // 146097; doe = z - era * 146097; yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365; y = yoe + era * 400; doy = doe - (365 * yoe + yoe // 4 - yoe // 100); mp = (5 * doy + 2) // 153; d = doy - (153 * mp + 2) // 5 + 1; mo = mp + 3 if mp < 10 else mp - 9; y = y + 1 if mo <= 2`. Written `%04d-%02d-%02dT%02d:%02d:%02d.%03dZ`.
- Time arithmetic is in milliseconds, in this order (`c` = a clock in hours, a double):
  - `tq = t + (c * 3600000.0)` (yardstick time)
  - `xdr = tq - (((7.3 / 9.1) * c) * 3600000.0)` (Difficult Run time; `7.3 / 9.1` is one double quotient)
  - age `a = (t - lf_qT) / 3600000.0` hours
  - `tauS1 = t - ((0.64 * lag) * 3600000.0)`; `tauS2 = lf_qT - (lag * 3600000.0)` (section 4)

## 3. Reading a gauge value at an exact time

`R(series, x)` for a series (section 1.2, empties already dropped) and a time `x` in ms:
1. If `x` equals some `r_j` exactly: value `v_j`. This holds also at the edges and next to a gap.
2. Else if `x < r_first` or `x > r_last`: absent (no extrapolation).
3. Else with `r_j < x < r_(j+1)` the two neighbours: if `(r_(j+1) - r_j) > 3600000.0` (strict: a gap of exactly 60 minutes IS bridged): absent. Otherwise `v = v_j + ((v_(j+1) - v_j) * ((x - r_j) / (r_(j+1) - r_j)))`.

Ranges, applied to the value `R` returns (the interpolated value), ends included:
- Yardstick 1 (LF at `tq`) counts only when `500.0 <= v <= 500000.0`.
- An Edwards Ferry stage is **usable** only when `2.5 <= v <= 20.0`.
- Yardstick 2 counts only when it is `> 0.0` (strict).
- Difficult Run has no range; it is present or absent.

## 4. The runs

### 4.1 Which rows are which
Sort the 86 log rows by `tick` (text, ascending, byte order). Windows:
- **main**: hour name from `2026-11-28T12` to `2026-11-30T12`, both included (49 runs expected). Lead-in hours: `2026-11-28T09`, `T10`, `T11`.
- **creek**: hour name from `2026-11-26T12` to `2026-11-27T18` (31 runs expected). Lead-in hours: `2026-11-26T09`, `T10`, `T11`.

"From A to B" is the text comparison `A <= hour name <= B` (byte order). A row belongs to the window or lead-in whose hour range holds its hour name. A row whose hour name lies in no window and no lead-in is a stop (rule 0.3). Rows of lead-in hours are used only for `L3` and for the checks of section 8.9. If two rows share one hour name, the one with the earlier `tick` is the run of that hour; the other is not used (it appears in `left_out.csv`, `duplicate_hour`) but is still read by the checks of 8.9. "The run three hours earlier" of a run with hour key `h` is the run whose hour key is `h - 3` (any window, lead-in included); it is absent if there is none. The two windows are never pooled in any count.
Expected hours with no log row (window or lead-in) are listed in `left_out.csv`, `no_log_row`.

### 4.2 Per-run quantities
For a window run (not lead-in). If `out` is not `predicted` the run has no estimate: it is written with blanks as stated in 8.1, appears once in `left_out.csv` (`no_estimate`) and is in no count; nothing below is computed for it. Otherwise:

- `rnd(x) = floor(x + 0.5)`; the only rounding of a number, applied only where written.
- `L = float(lf_q)`; `u = float(corr_unc)` (never rounded when used inside a rule); `cap = float(ceil_lim)`.
- `capped` = 1 when `ceil_bound` is the text `true`, else 0 (the logged flag; never recompute it).
- `L3` = `lf_q` of the run three hours earlier if that run exists and its `lf_q` is non-empty; else absent. `rising` = 1 when `L3` is present and `L > L3`, else 0.
- **Clock.** `Qc = min(max(L, 1400.0), 20000.0)`; `c0 = 98.2 * (Qc ** -0.3935)` hours (R: `98.2 * Qc^-0.3935`). Central clock `c = c0`; long `c = 1.23 * c0`; short `c = 0.30 * c0`. The clamp is the whole of the rule above 20,000 cfs. Clock names: `central`, `long`, `short`, in this order.
- **Numbers** (whole numbers held as doubles):
  - `P = float(final_cfs)` (the card)
  - `N = rnd(u)` (the model before the cap)
  - `Y0 = rnd(L)`
  - `Y1`: if `L3` is absent, `Y1 = Y0`; else `Y1 = rnd(L + max(0.0, ((L - L3) / 3.0) * (c0 + a)))`. `c0` is the central clock of this run for all three clocks.
  - `C125 = rnd(min(u, 1.25 * L))`
  - `F0 = max(P, Y0)`
  - `YE = rnd(L * rho)` and `CEF = rnd(min(u, (1.2 * L) * max(1.0, rho)))` with `rho` below. (`C125` and `CEF` take the smaller value with the unrounded `u` and are rounded once at the end.)
- **rho.** `Qe = min(max(L, 1400.0), 12050.0)`; `lag = exp(5.268869 + ((-0.352907) * log(Qe)))` hours (log first, then the product, then the sum, then `exp`). `S1 = R(EF, tauS1)`; `S2 = R(EF, tauS2)`. `k = 2.36` when `in_tC` is non-empty and `float(in_tC) <= 10.0`, else `k = 2.46`. If `S1` and `S2` are both present and both usable: `rho = (S1 / S2) ** k` (one division, then the power); `rho_fallback = 0`. Otherwise `rho = 1.0` and `rho_fallback = 1`. There is no bound on `rho`.

### 4.3 Per run and clock (3 clocks)
With the clock's `c`: `tq`, `xdr` (section 2). `seen` = 1 when `tq <= SEEN_MS` (compare the double), else 0, for the main window; for the creek window `seen = 1` always.
- `y1 = R(LF, tq)` (present or absent); `Dv = R(DR, xdr)`; `y2 = y1 - Dv` when both are present, else absent.
- `in_set` = 1 when `y1` is present and in range and `y2` is present and `y2 > 0.0`. Otherwise 0 with the first reason that applies, in this order:
  1. `no_yardstick`: `tq > r_last` of the LF series
  2. `y1_missing`: `y1` absent for another reason (before the first reading, or a gap)
  3. `y1_out_of_range`
  4. `dr_missing`: `Dv` absent
  5. `y2_not_above_zero`
- `in_set` and `seen` belong to the run and the clock; yardsticks 1 and 2 share them.

## 5. Cells

A **cell** is a yardstick (1 or 2) and a clock. Cell ids, in this order: `y1_central`, `y1_long`, `y1_short`, `y2_central`, `y2_long`, `y2_short`. The cell's yardstick value `T` is `y1` (yardstick 1) or `y2` (yardstick 2) of the run at that clock, used unrounded, and only when `in_set = 1`.

A **set** of a cell (ids `all`, `seen`, `not_seen`, in this order): `all` = the runs of the window with `in_set = 1` at that clock; `seen` = those with `seen = 1`; `not_seen` = those with `seen = 0`. Ties and capped status play no part in set membership.

For a run in a cell's set:
- **Error** of a number `x` against `T`: `((x - T) / T) * 100.0`. Computed for the eight numbers, in this order: `P, N, Y0, Y1, YE, CEF, C125, F0`.
- **At line `q`** (a literal 10.0, 15.0 or 25.0): badly low = `e <= -q`; badly high = `e >= q`; within = neither. Badly off = low or high.
- **Excess over the cap**: the run is above the cap when `T > cap`; then `excess = ((T - cap) / cap) * 100.0`.
- For a run with `capped = 1`:
  - `dP = abs(P - T)`, `dN = abs(N - T)`; `nearer` = `P` if `dP < dN`, `N` if `dN < dP`, `tie` if equal (exact comparison).
  - `at_or_below_cap` = 1 when `T <= cap`, else 0.
  - **Class at 15.0** from the errors of `P` and `N`: `both_within` (neither badly off), `rescued` (N badly off, P not), `spoiled` (P badly off, N not), `both_off`. `side_P` and `side_N`: `low` or `high` when that number is badly off, else blank.

## 6. Counts

All counts are integers; "n" is the number of runs in the group.

### 6.1 (a) capped runs, main window only (`counts_a.csv`)
For each set and cell, over the runs with `in_set = 1` and `capped = 1`, six groups in this order: `all`, `below` (`at_or_below_cap = 1`), `above` (`at_or_below_cap = 0`), `rising` (those with `rising = 1`; it is the sum of the next two), `rising_below`, `rising_above`. Per group: `n`, `A` (`nearer = P`), `B` (`nearer = N`), `tie`.

### 6.2 (a) classes, main window only (`counts_class.csv`)
For each set and cell and each line `q` in the order 15, 10, 25: over the capped runs of the set, `n`; the four classes counted at line `q` (class rule of section 5 with `q` in place of 15.0); and `p_low, p_high, n_low, n_high` = the number of those runs where `P` (or `N`) is badly low (or high) at line `q`.

### 6.3 (b) above the cap, both windows (`counts_b.csv`)
For each window, set and cell, over all runs of the set (capped or not): `n_set`; `n_above` (`T > cap`); `n_ge5`, `n_ge10`, `n_ge15` (runs above the cap with `excess >= 5.0`, `10.0`, `15.0`); `max_excess` (largest `excess` in the set) and `max_excess_tick` (the `tick` of that run; with exactly equal largest excesses, the earliest `tick`). Both blank when `n_above = 0`.

### 6.4 (c) errors, both windows (`counts_c.csv`)
For each window, set, cell, each of the eight numbers (order of section 5) and each line `q` in the order 15, 10, 25: over all runs of the set, `n`, `within`, `low`, `high` (`within + low + high = n`).

## 7. Labels (`labels.csv`), main window only

For each of the two sets `not_seen`, `all` (in this order) and each of the six cells: `n, A, B, tie` as in group `all` of 6.1 (`n` counts all capped runs of the set in the cell, ties included). Then, in this order:
1. `n < 5`: `too few runs to say`
2. else `3 * A >= 2 * n`: `the cap helped`
3. else `3 * B >= 2 * n`: `the cap hurt`
4. else `no clear difference`

(Integer comparisons. Do not compose any sentence.)

## 8. Output files

Written into `py/` or `r/`, these names, in this order. Format for all files:
- UTF-8, no BOM, `\n` line ends, a final newline, header line first, comma separated, no quotes. Build the whole text, then write it as bytes (Python: `open(path, "w", encoding="utf-8", newline="\n")`; R: `writeBin(charToRaw(text), path)`).
- Type `T` text as spelled; `I` whole number printed with no decimals (Python `"%d" % int(x)`, R `sprintf("%.0f", x)`); a value written as `I` must be whole (`x == floor(x)`), otherwise stop (rule 0.3), and `-0` is written `0`; `D` any other number with exactly six decimals (`"%.6f" % x`, `sprintf("%.6f", x)`), and `-0.000000` is written `0.000000`; `B` a flag, `1` or `0`, printed as `I`. Never `NA`, `nan`, `inf`, exponent notation, or a thousands separator.
- An absent or not-applicable value is the empty field. All rows are written in the stated order, also when counts are zero (then values blank only where stated).
- Times: a whole-millisecond time is `I` (`*_ms`); a computed time (`tq`, `xdr`) is `D`; ISO columns are `T` by the function of section 2.

### 8.1 `runs.csv` (one row per window run; the run table and the chart of the night)
Order: window `main` then `creek`, each by `tick` ascending (the kept run of each hour).
Columns: `window` T, `hour` T, `tick` T, `t_ms` I, `out` T, `known_app` B, `L` I, `age_h` D, `L3` I, `c0` D, `c_central` D, `c_long` D, `c_short` D, `P` I, `N` I, `cap` D, `capped` B, `rising` B, `Y0` I, `Y1` I, `lag` D, `S1` D, `S2` D, `k` D, `rho` D, `rho_fallback` B, `YE` I, `CEF` I, `C125` I, `F0` I, `lf1_central` D, `lf1_long` D, `lf1_short` D.
- `known_app` = 1 when the hour name is `2026-11-28T12`, `2026-11-28T13` or `2026-11-28T20`, else 0 (information only; it changes no count).
- `lf1_*` = `y1` of the run at that clock whenever present (also when out of range or not in the set), else blank. `S1`, `S2` are written when present (usable or not), else blank. `L3` blank when absent.
- A run without an estimate has only `window, hour, tick, t_ms, out, known_app` filled; all other columns blank.

### 8.2 `cells.csv` (one row per window run and cell)
Order: window (`main`, `creek`), `tick` ascending, then cell ids in the order of section 5.
Columns: `window` T, `hour` T, `cell` T, `yardstick` I, `clock` T, `c_h` D, `tq_ms` D, `tq_iso` T, `seen` B, `dr_ms` D, `dr_iso` T, `D` D, `y1` D, `y2` D, `in_set` B, `reason` T, `T` D, `e_P` D, `e_N` D, `e_Y0` D, `e_Y1` D, `e_YE` D, `e_CEF` D, `e_C125` D, `e_F0` D, `capped` B, `rising` B, `excess_pct` D, `nearer` T, `at_or_below_cap` B, `class15` T, `side_P` T, `side_N` T.
- `c_h` = the clock `c`; `dr_ms` = `xdr`; `D` = `Dv`; `y1`, `y2` as in 4.3, written whenever present (also when the run is out of the set; `y2` may then be zero or negative); `reason` blank when `in_set = 1`.
- `c_h, tq_ms, tq_iso, seen, dr_ms, dr_iso` are written on every row of a run with an estimate.
- `T`, the eight errors, and `excess_pct` (only when `T > cap`) are written only when `in_set = 1`. `nearer`, `at_or_below_cap`, `class15`, `side_P`, `side_N` only when `in_set = 1` and `capped = 1`. `capped`, `rising` for every run with an estimate.
- A run without an estimate: its six rows have only `window, hour, cell, yardstick, clock`, `in_set` (0) and `reason` (`no_estimate`) filled.

### 8.3 `counts_a.csv`
Columns: `set` T, `cell` T, `group` T, `n` I, `A` I, `B` I, `tie` I. Order: set, cell, group. 108 rows.

### 8.4 `counts_class.csv`
Columns: `set` T, `cell` T, `line` I, `n` I, `both_within` I, `rescued` I, `spoiled` I, `both_off` I, `p_low` I, `p_high` I, `n_low` I, `n_high` I. Order: set, cell, line (15, 10, 25). 54 rows.

### 8.5 `counts_b.csv`
Columns: `window` T, `set` T, `cell` T, `n_set` I, `n_above` I, `n_ge5` I, `n_ge10` I, `n_ge15` I, `max_excess` D, `max_excess_tick` T. Order: window (`main`, `creek`), set, cell. 36 rows.

### 8.6 `counts_c.csv`
Columns: `window` T, `set` T, `cell` T, `number` T, `line` I, `n` I, `within` I, `low` I, `high` I. Order: window, set, cell, number (`P, N, Y0, Y1, YE, CEF, C125, F0`), line (15, 10, 25). 864 rows.

### 8.7 `labels.csv`
Columns: `set` T, `cell` T, `n` I, `A` I, `B` I, `tie` I, `label` T. Order: set (`not_seen`, `all`), cell. 12 rows.

### 8.8 `left_out.csv` (every run left out of a set, with the reason)
Columns: `window` T, `hour` T, `tick` T, `clock` T, `reason` T. Rows:
- `no_log_row`: an expected hour (window or lead-in; window column `main` or `creek`) with no log row; `tick`, `clock` blank.
- `duplicate_hour`: the unused later row of an hour; `window` is the window of that hour (for a lead-in hour the window it leads into, as for `no_log_row`); `tick` is its tick, `clock` blank.
- `no_estimate`: a window run with `out` not `predicted`; `clock` blank.
- the reasons of 4.3 (`no_yardstick`, `y1_missing`, `y1_out_of_range`, `dr_missing`, `y2_not_above_zero`): one row per window run and clock with `in_set = 0`.
Order: window (`main`, `creek`), `hour` ascending, `tick` ascending, `clock` (blank first, then `central`, `long`, `short`). Header only if no row.

### 8.9 `checks.csv`
Reported checks; none stops the run. Columns: `check` T, `item` T, `a`, `b`, `diff`, `result` T. The types of `a`, `b` and `diff` for each check are in the table at the end of this section. Any cell not listed there, or stated blank below, is blank. Order: the checks below in this order; items in the order stated. "Every log row" below = all 86 data rows (lead-in rows and unused duplicate rows included) in `tick` order.

Exact look-up `X(series, x)`: the value `v_j` of the entry with `r_j == x` (exact comparison of doubles); absent if there is none. No interpolation.

1. `log_rows`, item `all`: `a` = number of data rows, `b` = 86; `result` = `equal` if `a == b`, else `different`. Then `run_count`, items `main`, `main_lead_in`, `creek`, `creek_lead_in` in this order: `a` = number of runs (after the duplicate rule) in that part, `b` = 49, 3, 31, 3; `result` in the same way.
2. `cap_bound` (every log row with `out` = `predicted`; item = `tick`): `a` = 1 if `ceil_bound` is `true` else 0; `b` = 1 if `float(corr_unc) > float(ceil_lim)` else 0; `diff` = `abs(float(corr_unc) - float(ceil_lim))`; `result` = `ok` if `a == b`; else `tie_reported` if `abs(rnd(10.0 * float(corr_unc)) - rnd(10.0 * float(ceil_lim))) <= 1.0` (the two values compared in whole tenths); else `disagree`.
3. `cap_vs_lf` (same rows): `a` = `float(ceil_lim)`; `b` = `1.2 * float(lf_q)`; `diff` = `abs(a - b)`; `result` = `ok` if `diff <= 0.05` else `off`.
4. `cap_final` (same rows): if `ceil_bound` is `true`: `a` = `float(final_cfs)`, `b` = `rnd(float(ceil_lim))`, `diff` = `abs(a - b)`, `result` = `ok` if `diff <= 1.0` else `off`; if `false`: `a`, `b`, `diff` blank, `result` = `not_capped`.
5. `lf_at_qT` (every log row; item = `tick`): if `lf_q` or `lf_qT` is empty: `result` = `no_log_value`; `a`, `b`, `diff` blank. Otherwise `a` = `float(lf_q)`; `b` = `X(LF, float(lf_qT))`. If `b` is absent: `result` = `no_reading`; `b`, `diff` blank (`a` is written). Otherwise `diff` = `b - a`; `result` = `equal` if `b == a`, else `different`.
6. `ef_at_hT` (every log row): the same with `ef_h`, `ef_hT` and the EF series.
7. `ef_type` (every log row; item = `tick`): checked only when `ef_h` is non-empty and `2.5 <= float(ef_h) <= 20.0`; otherwise `result` = `not_checked`; `a`, `b` blank. Expected type: `cold` if `in_tC` is non-empty and `float(in_tC) <= 10.0`; `default` if `in_tC` is non-empty and above 10.0; `default-no-temp` if `in_tC` is empty. `a` = the logged `ef_type` (may be empty), `b` = the expected type; `result` = `equal` if the two texts are the same, else `different`.
8. `written_28nov` (items in this order): `2026-11-28T23:10` 13400, `2026-11-28T23:15` 13500, `2026-11-28T23:50` 13900, `2026-11-29T00:45` 14900, `2026-11-29T01:50` 16500. Item = the time as written here. `a` = the number; the time is that minute, seconds and milliseconds zero, UTC; `b` = `X(LF, time)`. If `b` is absent: `result` = `no_reading`; `b`, `diff` blank. Otherwise `diff` = `b - a`; `result` = `equal` if `b == a`, else `different`.
9. `falling_side`, over the LF entries with `FALL_START_MS <= r <= FALL_END_MS`, no range test. Items in this order: `max_value` (`a` = the largest `v`); `max_count` (`a` = how many of these entries have exactly that `v`); `max_first_ms` (`a` = the smallest such `r`; `b` = its ISO); `max_last_ms` (`a` = the largest such `r`; `b` = its ISO); `not_covered` (`a` = 1 if `max_last_ms >= FALL_CUT_MS`, else 0). `diff` and `result` are blank on all five. If there is no entry in the range: `max_count` has `a` = 0 and the other four items have `a` and `b` blank.

| check (item) | `a` | `b` | `diff` | `result` |
|---|---|---|---|---|
| `log_rows`, `run_count` | I | I | blank | as stated |
| `cap_bound` | B | B | D | as stated |
| `cap_vs_lf` | D | D | D | as stated |
| `cap_final` | D | D | D | as stated |
| `lf_at_qT`, `ef_at_hT` | D | D | D | as stated |
| `ef_type` | T | T | blank | as stated |
| `written_28nov` | I | D | D | as stated |
| `falling_side` (`max_value`) | D | blank | blank | blank |
| `falling_side` (`max_count`) | I | blank | blank | blank |
| `falling_side` (`max_first_ms`, `max_last_ms`) | I | T | blank | blank |
| `falling_side` (`not_covered`) | B | blank | blank | blank |

## 9. Not in this specification
No sentence, ranking, average, interpretation or comparison with any expectation is written. The stopping checks (file hash, the run of 20:00 UTC, equality with the creek look, byte equality of the two analysts) are done by the orchestrator, not by you. The stopping check on the cap fields is also the orchestrator's, read from `checks.csv`: any `cap_bound` = `disagree`, `cap_vs_lf` = `off` or `cap_final` = `off` stops the work (`tie_reported` does not).

## 10. Readings fixed (for information; all are settled, none is open)

1. Only eight numbers (`P, N, Y0, Y1, YE, CEF, C125, F0`). Above 20,000 cfs the clock is the clamp of `Qc` (about 2.0 hours).
2. The Difficult Run time is `tq - (((7.3 / 9.1) * c) * 3600000.0)`.
3. `S2` is read at `lf_qT - (lag * 3600000.0)`.
4. Range ends are included (Little Falls 500 to 500,000; Edwards Ferry stage 2.5 to 20.0), tested on the value read; yardstick 2 must be strictly above zero.
5. The gap rule is strict: a gap of exactly 60 minutes is bridged.
6. `known_app` marks the hours `2026-11-28T12`, `2026-11-28T13` and `2026-11-28T20`. It is information only and changes no count; the seen mark follows `t + c` alone.
7. The 10% and 25% lines apply to the (c) counts and the class counts only, not to A and B, the split, or (b).
8. The creek window gets (b), (c) and the table rows only; all its runs have `seen = 1`. `counts_a`, `counts_class` and `labels` are main only.
9. Seen and the one set are per clock, shared by yardsticks 1 and 2.
10. Nearer ties: exact equality of `abs(P - T)` and `abs(N - T)`; counted in `tie` and in the label's `n`, in neither A nor B.
11. Largest excess with equal values: the earliest tick. Falling side: `not_covered` uses the last time of the highest reading; the first time is given as well.
12. Check tolerances: 0.05 and 1.0 are plain `<=` on the double difference; the 0.1 of check 2 is compared in whole tenths.
13. The `ef_type` values are `cold`, `default` and `default-no-temp`. "Stage in range" is the logged `ef_h`. The log keeps the temperature to one decimal, so a difference can come from that.
14. Lead-in runs are in no table; they feed `L3` and the checks. A missing run three hours earlier gives `Y1 = Y0`, `rising = 0`, and a `no_log_row` line.
15. Runs without an estimate are blank in the tables.
16. `cap` is written as D (the logged limit, not rounded); `P` is whole as logged.
17. The ISO of a fractional millisecond (`tq`, `xdr`) is truncated, not rounded (display only); the millisecond values are printed with six decimals.
18. The expected counts 86, 49, 3, 31, 3 of check 1 describe coverage; a different count is reported, not stopped.
19. `C125` and `CEF` take the smaller value with the unrounded `u` and are rounded once; because `floor(x + 0.5)` never reverses an order, this is the same whole number as the smaller of `N` and the rounded limit.
