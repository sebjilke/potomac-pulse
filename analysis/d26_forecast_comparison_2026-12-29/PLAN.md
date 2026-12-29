# D26: forecasts compared on the same hours (plan, version 2, 2026-12-29)

Version 1 is kept as `PLAN_v1.md`; the audit is `PLAN_AUDIT.md` (GO WITH CHANGES, no blocker). Section 12 gives
the ruling on every finding. Owner, 2026-12-29: "ok. go ahead".

## 0. In one minute

The hourly job has archived the Weather Service river forecast since 2026-11-25 01:01 UTC (`nws_fc`). This plan
rebuilds today's 48 h forecast for every archived hour, scores it beside "Little Falls held", "estimate held" and
the measured-water forecast of Stage 1 on the same hours and the same truth, and settles or closes the items
parked under D26.

What it feeds, and nothing else:
1. Keep today's forecast at 6, 12, 24 h, or propose a change (owner's call, own release).
2. A3p (offset from the first future point): propose the browser-buildable fix, close, or leave parked.
3. Item 24 (forecast travel bypasses the shared helper): a consistency fix; the score only checks it does no
   harm.
4. A3r (48 h card partly a held value): measure the cost for the owner; no automatic recommendation.
5. Stage 2 (more upstream gauges): start or close, for Point of Rocks water at 6 to 12 h only.

A3o, item 26 and A3q are not measurements (section 10).

**Honest limit, up front.** One season, four rises inside the scored window, hours strongly dependent, and the
25 to 26 Dec flood dominates any rise subset. Most verdicts are expected to be UNCLEAR, and UNCLEAR means no
change.

## 1. Facts (re-checked by the plan audit on live data)

- `nws_fc`: 830 rows to 2026-12-29 14:01 UTC, 821 with a good Little Falls forecast (the 9 others and 12 Point
  of Rocks failures are the job's own request timeouts). Each Little Falls series: 12 points 6 h apart,
  `[validTime ms, stage ft, flow kcfs]`; 54 issues; reach beyond the tick 44.0 to 70.0 h; in 153 rows every
  point is after the tick (A3p). `data.ft` = fetch time of the row, `data.in`: `lfq`, `lfT`, `porq`, `porT`,
  `fin` (= `tick_log.final.cfs` on every row).
- `tick_log` joins on all 830: `trv.gf2lf`, `trv.t`, `hist.ts`, `hist.cfs`, `in.por.qT`, `in.lf.q`, `in.lf.qT`,
  `rise.rst`. `rise.rst` is the Point of Rocks 6 h trend (rising 251, falling 429, steady 150), called "PoR
  trend" below.
- App forecast (`updateForecastPeriods`, `src/ui/great-falls-ui.js`): the Little Falls path runs when a Point of
  Rocks forecast exists (`hasNWSForecast = hasPoRForecast`), and uses the Little Falls series when present.
  Offset = observed Little Falls minus the series at 0 h (all points future: the first point). Travel
  `T_f = 6.5 × getFlowMultiplier(estimate).mult`. Target `h`: series at `h + T_f`, linear, end value held, plus
  offset, floored at 0. The Edwards Ferry branch never runs (A3o).
- USGS Little Falls and Point of Rocks flow come every 5 minutes; all provisional; no ice or equipment
  qualifier in the window (pulled 2026-12-29, `data/lf.json`, `data/por.json`, paged).
- The live scorer uses the Little Falls reading at the scoring tick (up to about 2 h old) after
  `target + getGFtoLFTravelTime(getFlowMultiplier(LF now))`, with no rise reduction. D26 numbers are NOT
  comparable with the stored running totals and are not set beside them.

## 2. Questions

- Q1. Same hours: today's forecast against "Little Falls held", "estimate held", measured water, at 6, 12, 24,
  48 h.
- Q2. Does the browser-buildable A3p fix change the score where it applies?
- Q3. Does the item 24 change do harm?
- Q4. At 48 h, what does holding the end value cost?
- Q5. Does Point of Rocks water add anything beyond today's forecast at 6 or 12 h?

## 3. Data (frozen; each file has its script; SHA-256 in `data/MANIFEST.md`)

- `data/nws_fc.jsonl`, `data/nws_fc_times.jsonl`, `data/tick_log.jsonl`, `data/forecast_pending.jsonl`:
  read-only SQL export with database-side md5 per chunk and in total, matched locally
  (`data/EXPORT_MANIFEST.md`).
- `data/lf.json`, `data/por.json`: `tools/get_usgs.py`, 2026-11-21 to 2026-12-29 15:00 UTC.
- **Scored window (finding 2):** issue hours from 2026-11-25 01:01 to 2026-12-27 06:00 UTC, so every horizon has
  its truth in the frozen pull. The 29 Dec rise is outside. Fixed now; not moved after results.
- Reading at a time `x`: the last 5-minute reading at or before `x`, if it is at most 30 minutes old; else
  missing. No interpolation, no averaging.
- Check before scoring: `in.lfq` equals the USGS reading at `in.lfT` on every row (provisional revisions);
  differences are listed, and rows that differ by more than 2% are reported (not dropped).

## 4. Arms (issue hour `t` = the row's fetch time `data.ft`; horizons `h` in {6, 12, 24, 48})

- **F0, today's forecast (primary):** the app rule of section 1 with `now = ft`, observed LF = `in.lfq`,
  estimate = `in.fin`. Rows without a good Little Falls or Point of Rocks forecast are dropped and counted.
- **P, Little Falls held:** `in.lfq`.
- **E, estimate held:** `in.fin`.
- **R, measured water:** Stage 1's R-LF (`analysis/forecast_from_measured_water_2026-11-24/PLAN.md` section 4)
  with `hist(t)` = `hist.ts`, `por(t)` = `in.por.qT`, `T_GL` = `trv.gf2lf`, `lfSrcTs` = `in.lf.qT`, `Q` from
  `data/por.json` by the reading rule. `u_LF` = `hist(t) − T_GL − (t − lfSrcTs)` in exact time (no rounding),
  then the reading rule. Check: Point of Rocks at `hist.ts` equals `hist.cfs` (rows that fail are listed).
  Inside the lead when `hist(t) + h ≤ por(t)`. Audit counts: 706 rows at 6 h, 393 at 12 h, 61 at 24 h.
- **F0-p0 (A3p fix the browser can build):** as F0, but offset 0 when every point is in the future.
- **F0-p (descriptive only):** offset from the previous good row's series at `t`; the browser never has that
  series, so it is reported, not judged.
- **F0-t (item 24):** as F0 with `T_f = trv.gf2lf` of the same tick.

No look-ahead: every input has a source time not later than `ft` (Point of Rocks: not later than `por(t)`;
F0-p: the previous row). The scripts write the source times and fail on a breach.

## 5. Truth and scoring

- **Primary truth for target `s = t + h`:** Little Falls at `s + T_GL(t)`, with `T_GL(t)` = `trv.gf2lf` of the
  issue row (as in Stage 1: the model's own travel at issue). Known circularity: this is the travel F0-t uses,
  so item 24 is not judged on score gain (section 7, rule 3).
- **Second truth:** Little Falls at `s + T_f(t)` (the forecast's own travel). Third: Little Falls at `s`.
  Reported for every arm; used in rules 3 and 6.
- Not scored: truth missing, below 500 cfs. Counts per reason.
- Error `(forecast − truth) / truth` in percent. Primary: mean absolute error (MAE). Also median absolute error,
  mean signed error, share off by more than 25%.
- Pairing: all arms on the same `(t, h)` set; R inside-lead is its own set, with F0 on the same pairs.
- **Bootstrap (fully fixed):** issue days are calendar days UTC from 25 Nov to 27 Dec (33 days). Moving blocks
  of 3 consecutive days, circular, `ceil(33/3) = 11` blocks per resample, 10,000 resamples, seed 20261229,
  block starts drawn into one index file `data/boot_idx.csv` (written by the Python side first, read by R).
  Each resample takes all scored pairs of the drawn days. Arm differences are taken inside each resample. 95%
  percentile interval.
- **Robustness for any "propose" (finding 10):** the same verdict must hold (a) with 5-day blocks (seed
  20261230, second index file) and (b) leaving out each rise in turn (its issue hours, rise definition in
  section 6). If not, the verdict is UNCLEAR.

## 6. Subsets (fixed now)

- PoR trend at issue (rising, steady, falling). Flow at issue: below 6k (55 hours, nearly all 25 to 27 Nov: one
  episode, reported, never judged), 6k to 25k, 25k and up.
- **Rises:** from the hourly Little Falls series (reading at each whole hour). A rise starts at an hour `a` that
  is the minimum of the 48 h before it and from which Little Falls exceeds 1.5 × LF(a) within 72 h; its peak is
  the maximum between `a` and the first hour after it where LF falls 10% below the running maximum. The rise
  subset is issues from 24 h before `a` to the peak. Expected by eye: 26 Nov to 29 Nov, 7 to 10 Dec, 14 to 18
  Dec, 24 to 26 Dec. If the rule does not find these four (each within 12 h), stop and report; do not adjust.
- A3p rows (all points future) and the rest. At 48 h: backed (`last point ≥ ft + 48 + T_f`) and held.

## 7. Decision rules (fixed before any result)

`D(X, Y, h)` = MAE of X minus MAE of Y, primary truth, with its 95% interval. Equivalence margin 0.5 point.

1. **Keep or change today's forecast at `h` in {6, 12, 24}.** Propose arm X (P or E) at `h` only if the upper
   bound of `D(X, F0, h)` is at most −1.0 point, AND on rising PoR trend X is not worse than F0 by more than 0.5
   point, AND X's mean signed error there is not lower than F0's, AND the robustness checks hold. Otherwise
   keep F0. 48 h is reported, not judged.
2. **A3p (F0-p0, on the A3p rows).** Propose if the upper bound of `D(F0-p0, F0, h)` is at most −1.0 point at 6
   or 12 h, it is not worse by more than 0.5 point (upper bound) at any horizon, and robustness holds. Close as
   "no change" only if the whole interval lies within ±0.5 point at every horizon. Otherwise UNCLEAR: no
   change, stays parked.
3. **Item 24 (F0-t).** Decided on consistency (two GF to LF travel times on one card). The score only guards
   against harm: recommend the fix unless the upper bound of `D(F0-t, F0, h)` exceeds +0.5 point at any horizon
   under the second or third truth.
4. **A3r.** Reported to the owner, no trigger: MAE at 48 h for backed and held hours, the difference with its
   interval, the same split for issues of the same issue age (hours since `iss`, in 12 h bands), and a
   within-row measure: on held rows, the 48 h error against the error at the furthest backed 6 h step of the
   same row.
5. **Stage 2.** Inside the lead at 6 and 12 h: start a Stage 2 plan only if the upper bound of `D(R, F0, h)` is
   at most −1.0 point and robustness holds. Close if the whole interval lies within ±0.5 point or above 0.
   Otherwise UNCLEAR, left parked. This covers Point of Rocks water only; it says nothing about gauges further
   up or reach beyond the lead.
6. Every reported verdict is also shown under the second and third truth; a verdict that flips under them is
   flagged in the report (it does not change the verdict, except rule 3).

No retuning. Anything added after results is labelled exploratory and cannot change a verdict.

## 8. What I expect (written before any result; guesses)

- F0 beats P at 24 and 48 h in rises, roughly ties at 6 h; E close to F0 at 6 h. Rule 1: keep F0.
- A3p: small, UNCLEAR. Item 24: no harm, recommend. A3r: held worse, partly issue age. R: Stage 2 not started.

## 9. Verification (CLAUDE.md "Analysis Verification")

1. **Code-identity gate (finding 4), before scoring.** A Node harness bundles the real `updateForecastPeriods`
   (same method as `test/clean-screen-behaviour.test.mjs`: esbuild bundle, fake DOM, fake `fetch` that captures
   the POST body) and runs it on every good row: clock set to `ft`, `data` filled from the row (Little Falls and
   Point of Rocks series as the browser holds them, Little Falls `q` = `in.lfq`), estimate `in.fin`. Its
   `predictedCFS` at 6, 12, 24, 48 h must equal the Python and the R F0 within 0.5 cfs on every row. Any
   mismatch stops the run. This covers low flow, the A3p path and the held path. The harness is
   `tools/f0_harness.mjs` and its output `f0_js.csv`.
2. **Fidelity gate, visitor forecasts.** The 146 pending rows (71 page loads) are rebuilt with `now = createdAt`,
   observed LF = the row's `persistenceCFS` (the page's own reading), the `nws_fc` row of the same hour whose
   issue was current at `createdAt`, and the page's estimate unknown: the estimate enters only through `T_f`,
   so the gate takes `in.fin` and reports the travel term separately. Required: at least 90% of page loads
   within 0.2% at every horizon. Limit: all are high water (36.6k to 56.5k), so this gate checks the inputs, not
   the low-flow rule (gate 1 does that).
3. **Two blind implementations** (Python and R, Sonnet, separate, results-blind), from a frozen
   `ANALYSIS_SPEC.md`. Every reported number must agree within 0.01. If not, stop.
4. **Third auditor** (Opus, never one that ran the analysis): cross-language agreement, method, data integrity,
   at least 5 truth values against live USGS and 5 F0 rebuilds by hand from raw `nws_fc` rows.
5. Outputs: `results_python.csv`, `results_R.csv`, `f0_js.csv`, `REPORT.md`, `RESULTS_AUDIT.md`.

## 10. The parked items that are not measurements

- **A3o:** recommend removing the dead Edwards Ferry branch in a clean-up release; it never runs, so the numbers
  cannot move. Owner's call.
- **Item 26 and A3q:** scorer safety fixes; recommend one server release after this comparison under the
  code-change protocol. Owner's call. This analysis does not use the stored scores.
- **Doc error found by the audit (finding 6):** the project CLAUDE.md "Forecast (48h)" paragraph and Tech
  Appendix line 770 say the Point of Rocks fallback runs when the Little Falls forecast is missing; the code
  gates the whole path on the Point of Rocks forecast. To be proposed to the owner; not changed in this task.

## 11. Work and cost

Spec and data: orchestrator. Harness: one Sonnet agent. Analysis: one Python and one R agent (Sonnet). Results
audit: one Opus agent. No app or server change.

## 12. Rulings on the plan audit

| # | Finding | Ruling |
|---|---|---|
| 1 | 5-minute data, paging, reading rule | Accepted. Pull was paged (11,097 and 11,088 rows); reading rule in section 3. |
| 2 | Truth not yet available for late issues | Accepted: window cut at 27 Dec 06:00 UTC, 29 Dec rise out. Waiting to 31 Dec for one more rise rejected: one rise does not change the sample's character, and the delay feeds no decision. |
| 3 | Truth clock favours F0-t | Accepted: item 24 decided on consistency, harm guard under the other two truths. |
| 4 | Fidelity gate too thin | Accepted: code-identity gate on all rows, `persistenceCFS`, 0.2%, page loads counted. `sig` not needed: issue chosen by time. |
| 5 | F0-p not buildable | Accepted: F0-p0 judged, F0-p descriptive. |
| 6 | Fallback gating, doc error | Accepted; doc fix proposed separately (section 10). |
| 7 | A3r confounded with issue age | Accepted: no trigger; issue-age bands and a within-row measure. |
| 8 | Close rules pre-decided | Accepted: equivalence ±0.5. |
| 9 | Live scorer description | Accepted; no comparison with stored totals. |
| 10 | Sample cannot carry a verdict | Accepted: bootstrap fixed; leave-one-rise-out and 5-day blocks gate every "propose". |
| 11 | `rise.rst` is PoR trend | Accepted; relabelled. |
| 12 | R mapping details | Accepted; exact-time `u_LF`, `hist.cfs` check. |
| 13 | Look-ahead on the forecast row | Accepted: issue time = `ft`. |
| 14 | Stage 2 wording | Accepted (rule 5). |
| 15 | Data notes | Accepted: `in.lfq` check, below-6k reported only, rise rule written here. |
