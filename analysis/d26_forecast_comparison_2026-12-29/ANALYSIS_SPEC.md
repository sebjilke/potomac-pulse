# D26 analysis specification (frozen 2026-12-29; implements PLAN.md version 2)

Implement exactly this. Do not read `REPORT.md`, `results_*.csv` or the other language's folder. Where this spec
and PLAN.md differ, this spec wins; report any ambiguity you had to resolve in your `NOTES.md`.

## A. Inputs (all in `data/`, read-only)

- `nws_fc.jsonl`: one JSON object per line: `t` (row key, ISO), `iss` (issue ms), `why` (null when good),
  `http`, `u` (units, "kcfs"), `pts` (array of `[validTime ms, stage ft, flow kcfs]`), `lfq`, `lfT` (ms), `fin`,
  `porq`, `porT`, `out`.
- `nws_fc_times.jsonl`: `t`, `ft` (fetch time ms of the row), `genLF`, `sigLF`, `ms`.
- `tick_log.jsonl`: `t`, `gf2lf` (h), `trvt` (h), `nohist`, `histts` (ms), `porq`, `porqT` (ms), `lfq`,
  `lfqT` (ms), `rst` ("rising"/"steady"/"falling"), `fin`, `out`.
- `forecast_pending.jsonl`: `id`, `created_at`, `d` (row data: `horizon`, `createdAt`, `targetTime`,
  `predictedCFS`, `persistenceCFS`, `travelApplied`, `source`).
- `lf.json`, `por.json`: `rows` = `[time ISO, value string, qualifier, approval]`, 5-minute, sorted.
- `boot_idx_b3.csv`, `boot_idx_b5.csv`: `resample, slot, day`.
- Join `nws_fc`, `nws_fc_times`, `tick_log` on `t` (exact string).

## B. Helpers

- `reading(series, x)`: value of the last row with time ≤ `x`, if `x − time ≤ 30 min`; else missing.
- `mult(q) = 4139 × max(q, 1000)^(−0.5963) / 25.8`. `T_f = 6.5 × mult(fin)` hours.
- `interp(points, H)` over points `(ha, cfs)` sorted by `ha`: `before` = last point with `ha ≤ H`, `after` =
  first point with `ha ≥ H`. If both exist and are different points: linear. Else `after` if it exists, else
  `before`, else missing.
- Hours ahead of a point: `ha = (validTime − now) / 3,600,000`; `cfs = flow × 1000`.

## C. Issue rows

- Candidate rows: `t` from `2026-11-25T00:00:00Z` up to and including `2026-12-27T06:00:59Z` (string compare on
  `t` is fine). Issue time `now = ft`.
- Usable: `why` null, `pts` non-empty, `tick_log` row present, `lfq` and `fin` non-null and > 0. Count every
  drop by reason (`why_not_null`, `no_pts`, `no_tick`, `no_lfq_or_fin`). Also tabulate the values of `out`
  (not a filter). The Point of Rocks series is not
  exported; rows whose Point of Rocks request failed are not identifiable here, so this filter is all there is.
  Record that in NOTES.

## D. Arms, for each usable row and `h` in {6, 12, 24, 48}

- **F0:** `pts` → points; `off0 = interp(points, 0)`; if `off0` is missing or 0 use the first point's cfs;
  `offset = lfq − off0` if both non-zero, else 0. `raw = interp(points, h + T_f)`;
  `F0 = max(0, raw + offset)`. Keep unrounded.
- `allFuture` = the first point's `validTime > ft`.
- **F0-p0:** as F0 but `offset = 0` when `allFuture`.
- **F0-p:** when `allFuture`: take the previous usable row (by `t`) and its points rebuilt with `now = ft` of the
  current row; `offset = lfq − interp(prevPoints, 0)` if that is present and the previous row's first point is
  at or before `ft`, else 0. Otherwise as F0.
- **F0-t:** as F0 with the read-ahead `h + T_f` replaced by `h + gf2lf` of the same tick. Nothing else changes;
  truth Y2 keeps `T_f`.
- **P:** `lfq`. **E:** `fin`.
- **R:** `hist = histts`, `por = porqT`, `TGL = gf2lf`, `lfSrc = lfqT`, all in ms/hours, `now = ft`.
  `uStar = min(hist + h·3.6e6, por)`; `uLF = hist − TGL·3.6e6 − (now − lfSrc)`.
  `R = lfq + Q(uStar) − Q(uLF)`, `Q = reading(por.json, ·)`. Missing if either Q is missing or `nohist` is
  true. `inside = (hist + h·3.6e6 ≤ por)`. Check: `reading(por.json, por)` against `porq`, difference in %, into
  `checks.csv` (the `hist.cfs` check of PLAN 4 is not possible: that field was not exported; a known limit).
- **Backed** (48 h only): last point's `validTime ≥ ft + (48 + T_f)·3.6e6`.
- **Issue age:** `(ft − iss)/3.6e6` hours; bands `[0,12) [12,24) [24,36) [36,48) [48,∞)`.

## E. Truth

- `s = ft + h·3.6e6`. Primary `Y1 = reading(lf, s + gf2lf·3.6e6)`. Second `Y2 = reading(lf, s + T_f·3.6e6)`.
  Third `Y3 = reading(lf, s)`.
- Not scored under a truth if missing or below 500. Count per truth and reason.
- `err = 100 × (forecast − Y)/Y`; `abs = |err|`.

## F. Pair sets

- For each `h` and truth: the main set = usable rows where F0, F0-p0, F0-p, F0-t, P, E and the truth all exist.
- R set: main set ∩ R present ∩ `inside`. Also R on main ∩ R present (all hours), reported only.

## G. Subsets (each a filter on the issue row)

- `all`; `trend_rising`, `trend_steady`, `trend_falling` (from `rst`); `flow_lt6k`, `flow_6to25k`,
  `flow_ge25k` (from `lfq`: `< 6000`, `6000 ≤ q < 25000`, `≥ 25000`); `a3p` (`allFuture`), `not_a3p`;
  `rise` (union of the rise windows), `rise_1` .. `rise_4`; at 48 h `backed`, `held`, and `held`/`backed` ×
  each age band; `no_rise_k` for k = 1..4 (all minus rise window k).
- **Rises:** hourly series `H(u) = reading(lf, u)` for every whole UTC hour `u` from 2026-11-21 to
  2026-12-29 13:00. Start `a` qualifies if `H(a)` is the minimum of `H` over `[a − 48 h, a]` and
  `max H over (a, a + 72 h] > 1.5 × H(a)`. Scan `a` in time order; after a start is taken, its peak `p` = the
  hour of the running maximum from `a` until the first hour where `H < 0.9 × running max`; the next start is
  searched only after `p`. Of several qualifying `a` before the first exceedance, take the earliest. Rise window
  = issue rows with `ft` in `[a − 24 h, p]`. Write `rises.csv` (k, a, H(a), p, H(p)). Expected roughly: 26 Nov
  to 29 Nov, 7 to 10 Dec, 14 to 18 Dec, 24 to 26 Dec. If you do not find exactly four rises starting inside the
  scored window, write what you found, stop before scoring and say so.

## H. Metrics, per (truth, h, subset, arm)

`n`, `mae` (mean abs), `medae`, `mse` (mean signed err), `p25` (share with abs > 25, in percent).

## I. Differences and intervals

For the pairs: (P,F0), (E,F0), (F0-p0,F0), (F0-p,F0), (F0-t,F0), and on the R set (R,F0). `D = mae(X) − mae(F0)`
on the same pairs and subset.
- Bootstrap with each index file: for resample `r`, the sample is the multiset of pairs whose issue day (UTC date
  of `ft`) is drawn, with multiplicity (a day drawn twice counts twice). `D_r` = difference of MAEs in that
  sample. Skip a resample where the subset is empty and count skips. Interval: 2.5% and 97.5% quantiles of the
  `D_r` (type 7, as R `quantile(type=7)` and numpy `percentile(method="linear")`).
- Compute for all truths, horizons, subsets, both index files. Also for every `no_rise_k` subset with b3.

## J. Verdicts (primary truth Y1, b3 unless stated)

Exactly as PLAN.md section 7. "Robustness holds" = the same verdict condition is met with b5 AND on each
`no_rise_k` with b3. Write `verdicts.csv`: rule, h, verdict (PROPOSE / KEEP / CLOSE / UNCLEAR / RECOMMEND /
REPORTED), and the numbers it rests on.
- Rule 1 for X in {P, E}, h in {6,12,24}: PROPOSE iff `hi(D(X,F0,h,all)) ≤ −1.0` and on `trend_rising`
  `mae(X) − mae(F0) ≤ 0.5` and `mse(X) ≥ mse(F0)` and robustness. Else KEEP.
- Rule 2 on subset `a3p`: PROPOSE iff (`hi ≤ −1.0` at 6 or 12) and `hi ≤ 0.5` at all four h and robustness; CLOSE
  iff `−0.5 ≤ lo` and `hi ≤ 0.5` at all four h; else UNCLEAR.
- Rule 3: RECOMMEND unless `hi(D(F0-t,F0,h,all)) > 0.5` at any h under Y2 or Y3; then NOT_RECOMMENDED.
- Rule 4: REPORTED (numbers only).
- Rule 5 on the R set, h in {6,12}: PROPOSE iff `hi ≤ −1.0` at 6 or 12 and robustness; CLOSE iff at both h
  (`−0.5 ≤ lo` and `hi ≤ 0.5`) or `lo > 0`; else UNCLEAR.
- Rule 6: for each verdict, recompute under Y2 and Y3 and flag `flips` = yes/no.

## K. Other outputs

- `checks.csv`: `in.lfq` vs `reading(lf, lfT)` per row (difference in %); rows over 2%.
- Fidelity gate (PLAN 9.2): for each pending row, `now = createdAt`; use the usable `nws_fc` row with the
  largest `ft ≤ createdAt` and `ft > createdAt − 70 min`; drop (count) if its `iss` is older than another row's
  `iss` with `ft ≤ createdAt` (cannot happen by construction; just verify); rebuild F0 at `h = horizon` with
  observed LF = `persistenceCFS`, estimate `fin` of that row. Report per row: predicted, rebuilt, % difference;
  page load = rows sharing `createdAt`. Gate: share of page loads where every horizon is within 0.2%.
- `f0_rows.csv`: one line per usable row: `t, ft, F0_6, F0_12, F0_24, F0_48` (unrounded, 6 decimals) for the
  code-identity gate.
- Results: `results_<lang>.csv` long format with columns
  `kind, truth, h, subset, arm, ref, block, n, value, lo, hi, skips` where kind ∈ {metric:mae, metric:medae,
  metric:mse, metric:p25, metric:n, diff}. Numbers to 6 decimals. Sort by all key columns.
- `counts.csv`: every drop and exclusion by reason.

## L. Language rules

Python: standard library only (numpy is not installed; do not install anything), run with `python3 -I`; type-7
quantile by hand: `h = (n−1)p`, `x[floor h] + (h − floor h)(x[floor h + 1] − x[floor h])` on sorted values. R: base R plus jsonlite if
installed (check; if not, write a tiny JSON Lines parser is NOT acceptable: stop and report). No network.

## Amendment A1 (2026-12-29, before any score was computed; replaces the "Rises" rule of section G)

Why: the rule of section G found 45 "rises" (every recession hour is a new 48 h minimum; the earliest-start
choice then ends at the start hour). The Python run stopped before scoring, as required. No metric, difference
or verdict had been computed by anyone when this amendment was written. The version before it is
`ANALYSIS_SPEC_v1.md`.

New rule: fixed search spans written from the daily Little Falls ranges of the plan (section 0), not from any
score. `H(u)` as before (hourly, reading rule). For each rise k: `a_k` = the hour of the minimum of `H` over the
start span (earliest hour on a tie); `p_k` = the hour of the maximum of `H` over `[a_k, peak span end]` (earliest
on a tie). Rise window = issue rows with `ft` in `[a_k − 24 h, p_k]`.

| k | start span (UTC) | peak span end (UTC) |
|---|---|---|
| 1 | 2026-11-25 00:00 to 2026-11-27 00:00 | 2026-12-01 00:00 |
| 2 | 2026-12-06 00:00 to 2026-12-08 12:00 | 2026-12-12 00:00 |
| 3 | 2026-12-13 00:00 to 2026-12-15 12:00 | 2026-12-19 12:00 |
| 4 | 2026-12-23 00:00 to 2026-12-25 06:00 | 2026-12-27 06:00 |

Spans are inclusive. Write `rises.csv` as before. No stop condition on the count (it is four by construction);
report `H(a_k)` and `H(p_k)`.
