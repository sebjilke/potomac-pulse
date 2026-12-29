# f0_harness.mjs notes (code-identity gate, PLAN 9.1)

Run from repo root: `node analysis/d26_forecast_comparison_2026-12-29/js/f0_harness.mjs` (about 10 s, no network, nothing under src/ test/ netlify/ data/ touched).

## Result
- nws_fc rows 830; outside the window 57; in window 773; dropped: why_not_null 9, no_pts 0, no_tick 0, no_lfq_or_fin 0, no_times 0 (drops counted in that order, so a row with several reasons is counted once, under the first).
- Usable 764; processed 764; failed 0 (each row produced exactly one POST with all four horizons).

## Method
Real source, esbuild bundle (same as test/clean-screen-behaviour.test.mjs): `updateForecastPeriods` from src/ui/great-falls-ui.js plus the real store and `storeForecastPredictions`. Fake DOM, fake `fetch` capturing the POST body (`forecasts[].predictedCFS`), fake clock (global `Date` subclass; `new Date()` and `Date.now()` return the row's `ft`).
Per row: `data[LF] = {q: lfq, forecast.data = pts as {validTime ISO, primary: stage, secondary: kcfs}}`, `data[POR] = {q: porq, forecast.data = same points}`, no Edwards Ferry forecast, `gfEst = {cfs: fin, stage: 6.43, forecastCFS: fin, inputs: {travelPoRtoGF: 8}}`.
`edwardsFerryData.current` is set to a dummy reading only because `storeForecastPredictions` skips posting when `isCriticalGaugeIceAffected()` (it is true without an EF reading). It does not enter the forecast: no EF forecast means efEstimate stays null.

## Throttle
`storeForecastPredictions` skips when `Date.now() - lastForecastPredictionTime < 2 h` (store variable, in-memory). Handled in the harness by calling `store.setLastForecastPredictionTime(0)` before every row and using a fake clock near 1.8e12 ms, so the gap is always far over 2 h. Same module instance throughout; no src change.

## Rounding (important)
The real code posts `predictedCFS = Math.round(forecastCFS)` (an integer). The unrounded value never leaves the function.
- `f0_js.csv` (the deliverable, 6 decimals) comes from a second bundle in which an in-memory esbuild `onLoad` transform removes that single `Math.round` (needle `cfs: Math.round(forecastCFS),`, asserted unique). Files on disk are untouched.
- `f0_js_asposted.csv` (extra file) is the untouched bundle, integers as the app really posts them.
- Checked on all 764 rows x 4 horizons: `Math.round(unrounded) === as-posted` with 0 mismatches. So the only difference between the two bundles is that rounding.
- Consequence for the gate: the app's real stored value is integer-rounded, so the Python/R F0 (unrounded) can differ from the as-posted value by up to 0.5 cfs by rounding alone. Compare the re-implementations against `f0_js.csv` (unrounded) with the 0.5 tolerance, or against the as-posted file after rounding.

## Point of Rocks series: verified not to matter on the Little Falls path
Code read (great-falls-ui.js 350-470): `hasNWSForecast = hasPoRForecast`, so PoR only needs a non-empty series. `porPoints` and `currentPorCFS = porData?.q || currentCFS` are used only inside `getGFAtTime` after `rawForecastCFS === null`, i.e. when there is no LF series. With an LF series present the LF branch always returns (travelApplied true). Empirical check on all 764 rows: replacing the PoR series with a one-point decoy (validTime year 2001, 9999 kcfs) and porq with 123456 left all four predictedCFS identical (0 changes). Every posted forecast had source 'NWS' and travelApplied true (0 exceptions), so no row used the PoR fallback.
Caveat inherited from the spec: rows where the live Point of Rocks request failed cannot be identified from the export.

## Other notes
- Travel term in the code: `6.5 * getFlowMultiplier(gfEst.cfs).mult` (gfEst.cfs = fin), read from constants/shared-model, not re-derived here.
- Bias offset uses `lfData.q` (= lfq) and `interpolateForecast(lfPoints, 0) || lfPoints[0].cfs`; `if (forecastAtNow && observedLfCFS)` is truthiness, matching the spec's "missing or 0".
