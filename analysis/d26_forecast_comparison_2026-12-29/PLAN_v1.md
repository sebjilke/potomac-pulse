# D26: forecasts compared on the same hours (plan, version 1, 2026-12-29)

Status: plan only. No analysis code until the plan audit is answered and the owner confirms.

## 0. In one minute

The hourly job has archived the Weather Service river forecast since 2026-11-25 01:01 UTC (`nws_fc`, 830 rows to
2026-12-29 14:01 UTC, 821 with a good Little Falls forecast). The window holds five rises (26 to 29 Nov to 32.8k,
8 Dec, 15 to 18 Dec to 20.7k, 25 to 26 Dec to 68.1k, 29 Dec) and long recessions, from 1,450 to 68,100 cfs at
Little Falls. This plan rebuilds today's 48 h forecast for every archived hour and scores it, the two "held"
forecasts and the measured-water forecast of Stage 1 against the same truth on the same hours. It also settles,
or closes, the five code questions parked under D26 (A3o, A3p, A3r, item 24, and Stage 2).

What it feeds, and nothing else:
1. Keep today's forecast as it is, or propose a change at a horizon (owner's call, own release).
2. A3p (bias offset from the first future point): fix or close.
3. Item 24 (forecast travel time bypasses the shared helper): fix or close.
4. A3r (48 h card partly a held value): measure the cost; recommend the fallback or close.
5. Stage 2 (gauges above Point of Rocks, a network as one candidate): start or close.

A3o (Edwards Ferry blend never runs), item 26 and A3q (two scorer write-path bugs) are not measurement
questions; section 10 gives the recommendation for each.

## 1. Facts this plan rests on (read live 2026-12-29, read-only SQL; to be re-checked by the auditor)

- `nws_fc` row: `gauge_id` = tick start ISO; `data.g.BRKM2` (Little Falls) and `data.g.PORM2` (Point of Rocks),
  each `pts` = `[validTime ms, stage ft, flow kcfs]`, 12 points 6 h apart, `iss` issue time, `why` null when
  good; `data.in` = `lfq` (Little Falls flow at the tick), `lfT`, `porq`, `porT`, `fin` (the model's final
  estimate at the tick), `out`.
- 54 distinct Little Falls issues in the window. Reach of the last point beyond the tick: 44.0 to 70.0 h.
- In 153 of 821 good rows the first point is later than the tick, so the app's bias offset comes from the first
  future point (A3p applies).
- `tick_log` (same `gauge_id`) carries `trv.gf2lf` (the estimate's own GF to LF travel time, iterated, with the
  rising-river reduction), `trv.t` (PoR to GF), `hist.ts` (the Point of Rocks hour the estimate used),
  `in.por.qT` (newest Point of Rocks reading), `in.lf.q`, `in.lf.qT`, `rise.rst` (state), `final.cfs`.
- App forecast (`src/ui/great-falls-ui.js`, `updateForecastPeriods`): Little Falls points read at hours ahead
  relative to page time; offset = observed LF minus the series interpolated at 0 h (if all points are future:
  the first point's value); GF travel `T_f = 6.5 × getFlowMultiplier(estimate).mult` (item 24); value at target
  hour `h` = series at `h + T_f` (linear between points, the end value held past the last point) + offset,
  floored at 0. The Edwards Ferry branch never runs (A3o). The Point of Rocks fallback runs only without a
  Little Falls forecast (9 rows here).
- The live scorer (`validateForecastPredictions`) scores against the Little Falls reading at the first tick at
  least 15 min after `target + getGFtoLFTravelTime(getFlowMultiplier(LF now))`.

## 2. Questions

- Q1. On the same hours, how does today's forecast score at 6, 12, 24 and 48 h against "Little Falls held",
  "estimate held" and the measured-water forecast?
- Q2. Does a fix of A3p change the score where it applies?
- Q3. Does a fix of item 24 change the score?
- Q4. At 48 h, how much worse are hours where the series had ended (held value) than hours it reached?
- Q5. Does the measured water add anything beyond today's forecast at 6 or 12 h (the Stage 2 gate)?

## 3. Data (frozen before analysis; each file has its generating script)

- `nws_fc` and the needed `tick_log` fields for 2026-11-25 00:00 to 2026-12-29 23:59 UTC, read once with the
  public read key through the REST API (rows are readable with it), saved as `data/nws_fc.json` and
  `data/tick_log.json`. No write. SHA-256 of each file in `data/MANIFEST.md`.
- Little Falls (01646500) and Point of Rocks (01638500) flow, 15-minute, from the keyless USGS OGC API, the same
  window plus 72 h, saved as `data/lf.json`, `data/por.json` with qualifiers. Provisional data: the pull time is
  recorded; a later revision is a known limit.
- Hourly series: the reading at or just before each whole hour (no averaging), so it matches what the app saw.

## 4. Arms (issue hour `t` = each good `nws_fc` row; horizons `h` in {6, 12, 24, 48})

- **F0, today's forecast (primary):** the app's rule of section 1, rebuilt from the `nws_fc` row at `t` with
  `now = t`, `observed LF = in.lfq`, estimate `= in.fin`. Rows without a Little Falls forecast are dropped and
  counted (the Point of Rocks fallback is not rebuilt).
- **P, Little Falls held:** `in.lfq`. The live scorer's baseline.
- **E, estimate held:** `in.fin`.
- **R, measured water:** Stage 1's R-LF rule (`analysis/forecast_from_measured_water_2026-11-24/PLAN.md`
  section 4) with `hist(t)` = `tick_log.hist.ts`, `por(t)` = `in.por.qT`, `T_GL` = `trv.gf2lf`,
  `lfSrcTs` = `in.lf.qT`, and `Q` from `data/por.json`. Inside the lead when `hist(t) + h ≤ por(t)`; otherwise
  flat after the last measured hour. At high water the lead is short (about 5 h at 59k cfs), so R is scored
  inside the lead and in all hours, and judged only inside.
- **F0-p (A3p variant, exploratory by design, judged by its own rule):** as F0, but when every point is in the
  future the offset is taken from the previous good row's series interpolated at `t` (the last issue that
  covered now). If no previous row covers `t`, offset 0. Identical to F0 on the other rows.
- **F0-t (item 24 variant):** as F0, but `T_f = trv.gf2lf` of the same tick (the shared helper's value, already
  shown on the card).
- No other arm. Nothing is tuned on the results.

No look-ahead: every input to a forecast issued at `t` comes from the row at `t`, the previous row (F0-p only),
or a Point of Rocks reading not later than `por(t)`. The scripts write the source time of every input and fail
if one is later than `t` (Point of Rocks: later than `por(t)`).

## 5. Truth and scoring

- Truth for target `s = t + h`: Little Falls flow at `s + T_GL(s)`, where `T_GL(s)` is `trv.gf2lf` of the tick
  nearest `s` (within 45 min; else not scored). This is the water passing Great Falls at `s`, by the model's own
  travel time, with no 15-minute wait or tick lag (the live scorer has both; noted, not copied).
- Sensitivity (reported, not judged): truth at `s + T_f(t)` (the forecast's own travel, as built).
- Not scored: truth reading missing, qualifier Ice or Eqp, or below 500 cfs. Counts per reason.
- Error: `(forecast − truth) / truth`, percent. Primary: mean absolute error (MAE), as the app's stored scores.
  Also: median absolute error, mean signed error, share off by more than 25%.
- Pairing: all arms on the same `(t, h)` set (the intersection; R inside-lead is its own smaller set).
- Uncertainty: moving-block bootstrap over issue days, blocks of 3 consecutive calendar days (rises span 2 to 4
  days), 10,000 resamples, one fixed index file used by both languages. Arm differences are taken inside each
  resample. 95% percentile intervals.
- Honest limit, stated up front: 35 days and five rises is one season's small sample. Hours are strongly
  dependent. Most comparisons are expected to come out UNCLEAR, and UNCLEAR means "no change".

## 6. Subsets (fixed now)

- State at issue (`rise.rst`: rising, steady, falling). Flow at issue: below 6k, 6k to 25k, 25k and up.
- Rises: issues from 24 h before the start of each of the five rises to its peak (start and peak taken from the
  hourly Little Falls series by the rule in Stage 1 section 1, written into `data/events.csv` before scoring).
- A3p rows (all points future) and the rest.
- At 48 h: backed (`last point ≥ t + 48 + T_f`) and held.

## 7. Decision rules (fixed before any result)

Let `D(X, Y, h)` = MAE of X minus MAE of Y, with its 95% interval.

1. **Keep or change today's forecast at `h` in {6, 12, 24}.** Propose a change to arm X (P or E) at `h` only if
   the upper bound of `D(X, F0, h)` is at most −1.0 point AND on rising issues X is not worse than F0 by more
   than 0.5 point AND X's mean signed error on rising issues is not lower than F0's. Otherwise keep F0. The 48 h
   horizon is reported, not judged (Q4 covers it).
2. **A3p.** On the A3p rows, propose F0-p if the upper bound of `D(F0-p, F0, h)` is at most −1.0 point at 6 or
   12 h and F0-p is not worse by more than 0.5 point at any horizon. If the upper bound is above 0 at every
   horizon, close A3p as "no change". Otherwise UNCLEAR: no change, the row stays parked.
3. **Item 24.** Same rule on all rows with F0-t. Note: F0-t also changes the travel used by the truth
   sensitivity, so it is judged on the primary truth only.
4. **A3r.** Report MAE at 48 h for backed and held hours with the interval of the difference. If held is worse
   by at least 5 points (lower bound), recommend the listed fallback (the last card shows the furthest backed
   hour with its true label) as the owner's call. Otherwise close the measurement part of A3r.
5. **Stage 2.** Inside the lead at 6 and 12 h: start a Stage 2 plan only if the upper bound of `D(R, F0, h)` is
   at most −1.0 point. Otherwise close Stage 2 for this season.

No retuning. Anything added after results is labelled exploratory and cannot change a verdict.

## 8. What I expect (written before any result; guesses)

- F0 beats P at 24 and 48 h in rises, roughly ties at 6 h. E is close to F0 at 6 h.
- A3p: small effect, sign unknown. Item 24: F0-t helps slightly on rises (shorter travel), likely UNCLEAR.
- A3r: held hours worse at 48 h, mostly on rises; size unknown.
- R: inside-lead set small at high water; Stage 2 not started.

## 9. Verification (CLAUDE.md "Analysis Verification")

- Fidelity gate, before scoring: the rebuilt F0 must equal the forecasts visitors actually posted. Read the
  `gf_forecast_pending` rows present at the pull (146 on 2026-12-29 14:20 UTC, created 27 to 29 Dec; scored
  forecasts are deleted and not logged, A3f part B is not built). Rebuild each with `now = createdAt`, using
  the `nws_fc` row of the tick just before it (same hour) and the LF reading the page would have had (the
  newest 15-minute reading at or before `createdAt` from `data/lf.json`) and the tick's `in.fin`. Required: at
  least 20 matched rows, at least 90% within 1%. Differences can come from a newer forecast issue between tick
  and page load (excluded when the page's issue is unknowable: a row whose `createdAt` is after the next issue
  time is dropped and counted) and from the page's own estimate differing from the tick's. Limit: all gate rows
  are from high water (36k to 68k); the low-flow path of the rule is not checked by the gate. If the gate
  fails, stop and report.
- Two blind, separate implementations (Python and R, Sonnet), from a frozen `ANALYSIS_SPEC.md`, results must
  agree within 0.01 on every reported number. If not, stop.
- Third auditor (Opus, never one that ran the analysis): cross-language agreement, method, data integrity,
  at least 5 truth values and 5 F0 rebuilds checked by hand against live USGS and the raw `nws_fc` rows.
- Outputs: `results_python.csv`, `results_R.csv`, `REPORT.md`, `RESULTS_AUDIT.md`.

## 10. The parked items that are not measurements

- **A3o (Edwards Ferry blend never runs):** recommend removing the dead branch in a clean-up release only if
  nothing else changes in the forecast; it never runs, so the numbers cannot move. Owner's call.
- **Item 26 (no claim before scoring) and A3q (double count when the delete fails):** scorer safety fixes, not
  forecast quality. Recommend doing them together as one server release after this comparison, under the
  code-change protocol. Owner's call. This analysis does not use the stored scores, so they do not bias it.

## 11. Work and cost

Data pull and spec: orchestrator. Plan audit: 1 Opus. Analysis: 1 Python + 1 R (Sonnet). Results audit:
1 Opus. Report: orchestrator. No app or server change in this task.
