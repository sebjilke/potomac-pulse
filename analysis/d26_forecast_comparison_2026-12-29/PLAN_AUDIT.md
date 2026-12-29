# D26 plan audit (PLAN.md version 1), 2026-12-29

Auditor: independent Opus plan auditor. Read only: code at the paths cited, Supabase `potomac_observations`
(SELECT only), keyless USGS OGC API. No analysis code was written and no other file was changed.

## Facts re-checked (section 1)

Confirmed against the data:
- `nws_fc`: 830 rows, 2026-11-25T01:01 to 2026-12-29T14:01; 821 rows with a good BRKM2 forecast; units
  `kcfs` on every row; 12 points on every row; 54 distinct `iss`; last point 43.98 to 69.98 h after the tick;
  first point −22.0 to +3.98 h; 153 rows with every point in the future (mean lead of the first point 2.1 h,
  spread over all 35 days and 52 issues); no null, zero or negative flow; points always in time order.
- All 830 `nws_fc` rows join a `tick_log` row on `gauge_id`. `in.fin` = `final.cfs` on all 830; `in.lfq` =
  `in.lf.q` and `in.lfT` = `in.lf.qT` on all 830. No row has `out` other than `predicted`, an ice flag, or
  `trv.nohist = true`. `hist.ts`, `trv.gf2lf`, `in.por.qT`, `rise.rst` are present on all.
- LF at issue 1,450 to 68,100 cfs. One spot check: `tick_log` 2026-12-26T00:01 `in.lf.q` = 47,900 at
  23:50Z equals the live USGS value.
- App rule (`src/ui/great-falls-ui.js:350-560`): offset, interpolation, end hold, floor at 0, rounding, and
  `T_f = 6.5 × getFlowMultiplier(currentCFS).mult` (line 446) are as the plan says. The EF branch is dead
  (01644148 is not in `NWS_LIDS`, `src/model/constants.js:158`).

Not correct or incomplete: findings 1, 2, 6, 9 and 13 below.

## Findings

### 1. MAJOR: USGS Little Falls and Point of Rocks are 5-minute series, not 15-minute; the planned pull will be cut short
- Evidence: a pull of 01646500 for 2026-11-25 to 2026-12-29 returned 9,945 readings, 9,940 of them 5 min
  apart (288 a day). 01638500 has the same 5-minute spacing. The plan's window "plus 72 h" is about 38 days,
  or about 10,900 readings, more than `limit=10000`. The response had no `next` link at 9,945 readings, so a
  cut at 10,000 may be hard to see.
- Recommendation: page the pull (by time chunks of at most 30 days, or by following `next`). Assert there is
  no gap over 15 min that the per-day count does not explain. Fix the wording ("5-minute") in sections 3 and
  9. State the lookup rule for truth at a time that is not on the grid (linear between the 5-minute readings
  either side, or the reading at or just before it). The difference is small at 5 minutes, but both
  languages must use the same rule.

### 2. MAJOR: Truth does not exist yet for the last ~2.5 days of issues, including the fifth rise
- Evidence: the USGS series ends 2026-12-29T13:50Z and `nws_fc` ends at 14:01Z. A 48 h target issued after
  about 2026-12-27T12:00 needs Little Falls at `t + 48 + T_GL`, which is in the future. The "29 Dec" rise
  has no peak yet, so `data/events.csv` cannot be written by the plan's rule.
- Recommendation: fix the issue window and the pull date in the plan. Either (a) end issues at the pull
  time and pull truth no earlier than 48 h + the largest `T_GL` in the window (14.0 h) + 1 h after the last
  issue (about 2026-12-31T05:00Z for issues to 12-29T14:00Z, later if the window is extended), or (b) cut
  the issue window at `pull − 63 h` and drop rise 5. Choice (a) costs only waiting and keeps the fifth rise.
  Until then, the count of "not scored, truth not yet available" must be its own reason.

### 3. MAJOR: The primary truth is built from the same quantity as arm F0-t, so the item 24 test favours F0-t by construction
- Evidence: the truth clock is `s + trv.gf2lf(s)` (section 5). F0-t reads the series at `h + trv.gf2lf(t)`.
  `trv.gf2lf` is `getGFtoLFTravelTime(mult, porRiseRate)` (`netlify/functions/scheduled-update.js:972`),
  with `mult` from LF flow or the iterated historic PoR, and the cut on rising Point of Rocks. F0 uses
  `6.5 × mult(GF estimate)` with no rise cut. In steady flow `trv.gf2lf(t) ≈ trv.gf2lf(s)`, so F0-t is
  scored on its own clock and F0 is not. There is no Great Falls gauge, so no travel time is "true". Item 24
  is about whether one card uses two formulas. It is not a question of accuracy that this data can settle.
  Size: `6.5×mult(fin) − trv.gf2lf` has mean −0.41 h, mean absolute 0.60 h, more than 1 h on 170 of 830
  rows and more than 3 h on 27 (SQL on the joined rows). The effect on MAE will be small, and rule 3 can
  hardly reach −1.0 point.
- Recommendation: state in the plan that item 24 is decided on consistency grounds (one travel time per
  card) and that D26 reports only the size of the change. If a measured verdict is kept, require that it
  holds under three truths: the primary, the sensitivity truth (`s + T_f(t)`), and a neutral clock that
  neither arm uses (the live scorer's `6.5 × mult(LF observed at s)`, no rise cut). Do not use F0-t's
  result to choose the truth.

### 4. MAJOR: The fidelity gate checks only one region of the rule, is loose, counts rows rather than page loads, and does not use the field that pins the page's LF
- Evidence (live, 2026-12-29 ~14:30Z):
  - 154 pending rows (not 146: rows are added and deleted every hour) from 71 page loads (batches).
    Horizons: 6 h 10, 12 h 19, 24 h 54, 48 h 71. The short horizons have mostly been scored and deleted
    already.
  - Every row is `source = NWS`, `travelApplied = true`. `persistenceCFS` is 36,600 to 56,500, so
    `T_f ≈ 1.4–1.7 h`. A wrong travel term or multiplier would move the value by much less than 1%.
  - `targetTime − horizon` equals the page's `now` to within 1e-5 h. `persistenceCFS` is the page's own
    `lfData.q`, rounded (`great-falls-ui.js:526`, `gf-learning.js:194`).
  - For 9 of 69 loads, the `nws_fc` rows before and after `createdAt` carry a different `sig`. Two loads
    have no later row yet.
- Problems: (a) the travel term, low flow, the A3p path (every point in the future) and the held path are
  not really tested; (b) 1% is about 500 cfs at these flows, loose for an algebraic rebuild whose only
  unknowns are the page's own GF estimate (through `T_f`) and rounding; (c) the four horizons of one load
  share the offset and the issue, so they are not 4 independent checks; (d) the rule "drop if `createdAt` is
  after the next issue time" uses `iss`, which is not when the Weather Service made the issue available.
- Recommendation:
  1. Freeze the pending rows now, in the same pull as `nws_fc`.
  2. Rebuild each load with `now = targetTime − horizon` and observed LF = `persistenceCFS`, not a USGS
     lookup.
  3. Pick the issue by `sig`: keep a load only when the `nws_fc` rows before and after `createdAt` have the
     same `sig`, and drop and count the rest.
  4. Pass criterion, per load (all horizons of a load must pass): at least 20 loads, and at least 95% of
     loads within 0.25% (or ±1 cfs after rounding) at every horizon. Report the largest residual.
  5. Add a second, code-identity gate that covers the whole rule: run the real app logic (`getGFAtTime` and
     the offset from `src/ui/great-falls-ui.js`, under Node with the `data` store stubbed from each
     `nws_fc` row and `now = t`) on all 821 rows and 4 horizons. Python and R must match it to ±1 cfs.
     This is the only check that covers low flow, A3p rows and held rows. Without it, a spec error is
     copied into both blind implementations and nothing catches it.

### 5. MAJOR: A3p arm F0-p could not be built in the browser
- Evidence: the page fetches only the current NWS answer (`src/estimation/nws.js:15-41`). It never sees the
  previous issue, so "the previous row's series at `t`" needs a new data path (the server's `nws_fc`) before
  it could be shipped. The effect is small too: in A3p rows the offset is read at a point 2.1 h ahead on
  average.
- Recommendation: add the variant the browser could build, F0-p0 (offset 0 when every point is in the
  future), judged by the same rule. Alternatively, write down that F0-p implies a server change and that a
  "propose" verdict means "propose a server-fed offset". State that F0-p, if no previous row covers `t`,
  becomes F0-p0.

### 6. MINOR (factual): the fallbacks are gated on the Point of Rocks forecast, and the 9 "no LF forecast" rows are server timeouts
- Evidence: `hasNWSForecast = hasPoRForecast` (`great-falls-ui.js:363`). Without a PoR forecast the page uses
  linear extrapolation even when the LF forecast is present. In the archive all 21 failures are `timeout`
  on the server's 5 s call (9 LF, 18 PoR, 6 both; 12 rows have LF good and PoR bad). These are failures of
  the job's request, not missing Weather Service forecasts; a browser would very likely have had both. 13
  of the 21 fall on 25 to 26 Nov.
- Recommendation: correct the section 1 sentence. Keep the LF path for the 12 PoR-timeout rows (this
  reproduces what a page would have shown) and say so. For the 9 LF-timeout rows, either drop and count
  them as planned, or carry forward the neighbouring row's series when the rows before and after have the
  same `sig`. Fix the plan either way. Also fix `src/assets/tech-appendix.md:770` and the project CLAUDE.md
  "Forecast (48h)" paragraph: both say "linear extrapolation if no NWS data at all", which is wrong. The
  code falls to extrapolation whenever the PoR forecast is missing. This is a documentation correction to
  propose, not part of D26.

### 7. MAJOR: The A3r rule (held vs backed at 48 h) mixes up holding with issue age, and its trigger does not fit the fallback it would recommend
- Evidence: 185 of 821 rows are held at 48 h (last point < `t + 48 + T_f`; SQL with `T_f` from `lfq`).
  Holding happens because the issue is old, so held hours are also the stalest hours of each issue. A higher
  error on held hours could be staleness, which the fallback does not fix. The listed fallback (show the
  furthest backed hour with its true label) changes the label and the horizon. It does not make the 48 h
  number more accurate.
- Recommendation: report held against backed with issue age (hours since `iss`) beside it, and add one
  direct measure: on held rows, the error of the 48 h value against the error of the same row's value at
  its furthest backed horizon `hb`, each scored at its own target. Then reword rule 4. Because the fallback
  is a labelling choice, the measurement informs its urgency; it cannot "close" A3r on accuracy grounds
  alone. Leave the decision to the owner.

### 8. MAJOR: The closing rules for A3p and item 24 treat "no evidence" as "no effect", which makes them close almost by default
- Evidence: rules 2 and 3 close when "the upper bound is above 0 at every horizon", meaning F0-p or F0-t is
  not clearly better. With small effects (findings 3 and 5) and wide intervals from about 12 blocks, this is
  nearly certain before any data. Stage 1 used an equivalence rule for "adds nothing" (upper bound below 0.5
  point, `forecast_from_measured_water_2026-11-24/PLAN.md` section 8), matching the owner's
  "does not matter below 0.5 point".
- Recommendation: close only when the whole interval of `D` lies within ±0.5 point at every horizon. A
  propose verdict stays as written. Anything else is UNCLEAR and the item stays parked. If the owner wants
  them closed anyway on size, say that in section 10 as a judgement, not as a measured verdict.

### 9. MINOR: Live-scorer wording in section 1
- Evidence: `validateForecastPredictions` (`scheduled-update.js:2128-2240`) takes travel from LF flow at the
  scoring tick (`getFlowMultiplier(lf.q)`, server scalar, no rise cut). The truth is `lf.q` at that tick,
  a reading that can be up to about 2 h old (`in.lfT` age 11 to 131 min in `nws_fc`). Rows are scored at the
  first tick at least 15 min after `target + travel`. So the live truth lags the plan's truth by roughly
  0 to 1.25 h plus the reading age.
- Recommendation: write "LF at the scoring tick" and note the reading age. The plan's cleaner truth is the
  better choice. Say that D26 numbers are therefore not directly comparable with the stored totals, and
  that Stage 1's truth (`truthFlow` at the first whole hour after `t + travelGFtoLF(t)`, interpolated,
  `replay_lag_2026-11-17/ci_backtest_harness_lag.mjs:531, 600`) uses the travel of the issue row, not the
  target row.

### 10. MAJOR: Five rises over 35 days cannot support percentile intervals on their own; event dominance is not checked
- Evidence: 3-day moving blocks over 35 issue days give about 12 blocks per resample. The 25 to 26 Dec flood
  (to 68k) will weigh heavily on percent MAE in all arms. The plan's rising issues (`rise.rst = rising`,
  251 rows) come from a handful of episodes.
- Recommendation: specify the bootstrap fully in `ANALYSIS_SPEC.md` (block start set, circular or not, how
  the last block is trimmed to 35 days, seed). Add two reported checks that also gate any "propose" verdict:
  the sign of `D` holds when any one rise is left out, and the verdict holds with 5-day blocks. With so few
  blocks, call the intervals approximate.

### 11. MINOR: `rise.rst` is Point of Rocks' 6 h trend, not the trend at Great Falls or Little Falls
- Evidence: `rise.rst` = `m.rst` = `getPoRRiseRateFromHistory(porHistory).flowState`
  (`shared/model.js:525-539`, `scheduled-update.js:2852`). Counts: rising 251, falling 429, steady 150.
- Recommendation: name it "PoR state at issue" in sections 6 and 7. It is a fair choice (it leads Great
  Falls), but the rising-water conditions of rule 1 depend on it.

### 12. MINOR: Arm R mapping is right in substance but not fully specified for minute-level times
- Evidence: the fields map correctly (`hist.ts` is the exact PoR reading time, rounded to the minute
  (`scheduled-update.js:983-986`); `in.por.qT`, `in.lf.qT` and `trv.gf2lf` are present on all rows).
  Inside-lead counts (`hist.ts + h ≤ in.por.qT`): 706 rows over 31 days at 6 h, 393 over 21 days at 12 h,
  61 over 3 days at 24 h. So the judged sets are not small. But Stage 1's `u_LF = hist − round(T_GL) −
  (t − lfSrcTs)` was on an hourly grid; here `t` is about :01:05 and `t − lfSrcTs` is 11 to 131 min.
- Recommendation: in the spec, fix whether `round()` is kept and whether `t` is the tick start or the whole
  hour, and use "the 5-minute reading at or just before" for `Q(u)`. Add a mapping check: `Q(hist.ts)` from
  `data/por.json` must equal `tick_log.hist.cfs` (it should, apart from provisional revisions). Report the
  mismatch rate, which doubles as the revision check for Point of Rocks.

### 13. MINOR: Section 4's look-ahead check will trip on the NWS row itself
- Evidence: the NWS answer is fetched at `ft`, up to about 25 s after the tick start `t` (`gauge_id`)
  (`scheduled-update.js:3229-3233`).
- Recommendation: define the issue instant as `ft` (or allow `t + 30 s`) for the NWS row in the check.

### 14. MINOR: Stage 2 gate scope
- Evidence: R uses only Point of Rocks water, judged at 6 and 12 h inside the lead. Stage 2's motivation
  (Stage 1 REPORT section 7, "a better 48 hour forecast") is reach beyond Point of Rocks, which R cannot
  test.
- Recommendation: word the "close" outcome as "close Stage 2 as proposed (PoR-only measured water at 6 to
  12 h) for this season", not as evidence that gauges further upstream add nothing at 24 to 48 h.

### 15. MINOR: Data quality notes to add to section 3
- All 9,945 LF readings are `Provisional` with no qualifier; the 60 to 68k flood values rest on an
  extended rating and may be revised. Add a check: `in.lfq` at `in.lfT` against `data/lf.json` on all 830
  rows, with the mismatch rate reported (one spot check matched).
- No ice in this window (no ice flags in `tick_log`, no `Ice` qualifier), but keep the rule.
- Below 6k cfs there are only 55 issue hours, nearly all 25 to 27 Nov. That subset is one episode at the
  low flows where Stage 1 could not confirm travel times. Label it so.
- Section 6 points to "the rule in Stage 1 section 1" for rise start and peak, but Stage 1 section 1 only
  cites an existing event list. Write the detection rule into the D26 spec.

## Verdict

**GO WITH CHANGES.** The data and the rebuilt rule are as described, and section 1's numbers are correct.
Before the spec is frozen, fix findings 1 to 5, 7, 8 and 10: paginated 5-minute pulls, a truth-complete issue
window, item 24 decided on consistency grounds (or under three truths), a sharper gate plus a code-identity
gate, a browser-buildable A3p variant, an A3r measure that fits the fallback, equivalence-based closing
rules, and robustness checks against one-rise dominance. The MINOR items are fixes to the plan's wording and
the spec. None is a blocker.
