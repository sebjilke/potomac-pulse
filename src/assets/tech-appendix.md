# Potomac Pulse — Technical Appendix

**Version:** 37.16 | **Date:** August 2026 | **Full changelog:** [CHANGELOG.md](CHANGELOG.md)

This document provides full methodological transparency for the Potomac Pulse prediction system. It is intended for scientists, hydrologists, and technically curious users who want to understand exactly how the model works.

---

## Executive Summary

Potomac Pulse estimates real-time water conditions at Great Falls on the Potomac River, where no USGS gauge exists. The system uses two complementary methods:

**Nowcast (current conditions):** The primary predictor is Point of Rocks (USGS 01638500), ~34 river miles upstream, which captures 83.5% of the Little Falls drainage area. Its reading from roughly 5 to 50 hours ago — flow-dependent: about 19h at median flow, as little as ~5h in high water and up to ~50h near the 1,000-cfs low-water floor, per Searcy 1961 with an empirical 0.80 correction factor — represents the water currently at Great Falls. Four gauged tributaries (Monocacy, Goose Creek, Broad Run, Seneca Creek) add inflows between the two points. The result is blended with an independent stage-discharge estimate from Edwards Ferry, ~16 river miles above the falls, using a flow-dependent logistic weight (0% at low flows, up to 40% at high flows). A PoR-delta correction adjusts for rising or falling conditions. The estimate is capped at 120% of observed Little Falls discharge. Every hour, the server validates the prediction against actual Little Falls data and updates learned correction factors across 18 bins (6 flow levels by 3 flow states) using exponential moving averages.

**Forecast (48 hours ahead):** Uses NWS predictions for Little Falls (downstream), shifted earlier in time by the Great Falls to Little Falls travel time (~1.6h in a flood, ~6.5h at median flow, up to ~17h at the 1,000-cfs discharge floor; since v39.26 the travel time the card shows, shorter on a rising river), with additive bias correction anchored to the current gauge-vs-forecast discrepancy. It is important to be clear about what this is: the forecast is the NWS Little Falls prediction re-expressed for Great Falls, not an independent forecast — its only content beyond NWS is the bias-correction term (the forecast does not use Edwards Ferry, section 8.5). It is therefore scored against **persistence** (Little Falls holds its observed flow), the only external reference available; the former "vs NWS" comparison was retired in v37.16 because on the forecast's own validation clock it reduces to the forecast compared against itself. See §8.6.

**Calibration basis:** 117,704 hourly observations (2011 to 2026), cross-validated with leave-one-year-out folds, cross-language verified (Python and R). Typical nowcast error is approximately 6%, varying by flow regime.

---

## 1. Introduction

Potomac Pulse is a real-time web application that estimates water conditions at Great Falls on the Potomac River, where no USGS gauge exists. It combines data from multiple upstream gauges using an ensemble model, validates predictions against a downstream gauge, and learns correction factors over time.

**Core approach:**
1. Look up what Point of Rocks was reading when today's Great Falls water passed through (~5-50 hours ago, flow-dependent)
2. Add tributary contributions (Monocacy, Goose Creek, Broad Run, Seneca Creek) at their confluence points
3. Blend with a nearby stage-only gauge (Edwards Ferry) using flow-dependent weights
4. Validate every prediction ~6 hours later when water reaches Little Falls
5. Learn correction factors by flow regime and flow state

---

## 2. Study Area & Gauge Network

### 2.1 Basin Overview

The Potomac River at Little Falls (USGS 01646500) drains 11,560 mi². Point of Rocks, 41 river miles upstream, captures 83.5% of this drainage. The remaining 16.5% enters between Point of Rocks and Little Falls via tributaries and ungauged streams.

### 2.2 Gauge Inventory

| Gauge | USGS ID | Parameters | Drainage (mi²) | % of LF Basin | Travel to LF | Role |
|-------|---------|------------|----------------|---------------|--------------|------|
| Little Falls | 01646500 | Q, H | 11,560 | 100% | — | Validation target |
| Point of Rocks | 01638500 | Q, H, T | 9,651 | 83.5% | ~26 hrs | Primary predictor |
| Edwards Ferry | 01644148 | H only | 11,130 | 96.3% | ~7 hrs | Ensemble blend |
| Monocacy River | 01643000 | Q, H | 817 | 7.1% | ~14 hrs | Tributary addition |
| Goose Creek | 01644000 | Q, H | 332 | 3.0% | ~10 hrs | Tributary addition |
| Broad Run | 01644280 | Q, H | 76 | 0.66% | ~8 hrs | Tributary addition |
| Seneca Creek | 01645000 | Q, H | 101 | 0.87% | ~5 hrs | Tributary addition (enters above GF, below EF) |
| Hancock | 01613000 | Q, H | 4,073 | 35.2% | ~120 hrs | Upstream early warning |
| Cumberland | 01603000 | Q, H | 877 | 7.6% | ~180 hrs | Upstream early warning |

*Q = discharge (param 00060), H = gage height (param 00065), T = water temperature (param 00010). Travel times at median flow (~5,000 cfs) with ×0.80 empirical correction.*

### 2.3 Data Availability & Missing Data Handling

When a gauge returns invalid data (USGS sentinel value -999999), discharge is estimated using drainage area ratio:

```
Estimated_CFS = LF_CFS × (gauge_drainage_area / 11,560)
```

Estimated values are displayed in italics with a yellow asterisk. Common causes: ice at measurement site, gauge malfunction, communication outage.

### 2.4 Below Point of Rocks

16.5% of Little Falls' drainage enters below Point of Rocks:
- Monocacy: 7.1% (gauged)
- Goose Creek: 3.0% (gauged)
- Broad Run: 0.66% (gauged)
- Seneca Creek: 0.87% (gauged, enters below EF but above GF — included in estimate, absorbed by LF validation)
- Ungauged streams: ~4.9% (~570 mi²)

Local storms in ungauged areas can raise Little Falls independently of Point of Rocks.

---

## 3. Travel Time Model

### 3.1 Theoretical Basis

The travel time model derives from USGS Circular 438 (Searcy & Davis, 1961), which measured mean water velocity vs. discharge at Point of Rocks and Little Falls using dye-tracer studies:

```
V_avg = 0.0116 × Q^0.5963   (R² = 0.99)
```

Converting velocity to travel time over the 41-mile PoR→LF reach:

```
T_original = 5174 × Q^(-0.5963)
```

### 3.2 Empirical Correction (×0.80)

Cross-correlation analysis of modern USGS instantaneous data (6 months of 15-minute readings plus 2 years of daily data, January 2026) showed observed travel times are approximately 20% faster than Searcy's 1961 measurements. We apply a conservative 0.80 multiplier:

```
T = 4139 × Q^(-0.5963)
```

Where T = travel time in hours, Q = Little Falls discharge in cfs.

**Correction evidence:**
- Rising limb analysis: peak PoR→LF correlation at 24 hours (r = 0.958)
- Empirical power-law fit: T = 2438 × Q^(-0.5491), R² = 0.908
- Conservative approach: preserve Searcy's physically-derived exponent (-0.5963), adjust coefficient only
- Likely cause: changed channel conditions (sediment, vegetation, cross-section geometry) over 60+ years

**What the time-shift represents:** the quantity we need is the *hydrograph* (flow-signal) propagation lag, which travels faster than the bulk water itself — so this is a wave-celerity time, not literal dye-tracer water-particle travel. The modern cross-correlation above (24h rising-limb peak) measures exactly that propagation lag, and the ×0.80 factor brings Searcy's water-velocity relation into line with it. The lag is well-constrained at higher flows (the PoR↔Little Falls signal correlation is strong there) but poorly identified at low flow, where tributary inflow and slow recession dominate; the low-flow times above should be read as order-of-magnitude.

### 3.3 Travel Time by Flow Regime

| LF Flow (cfs) | Searcy (1961) | Corrected (×0.80) | PoR → GF (75%) | GF → LF (25%) |
|---------------|---------------|-------------------|----------------|----------------|
| 1,000 (floor) | 84 hrs | 67 hrs | ~50 hrs | ~17 hrs |
| 2,000 | 56 hrs | 45 hrs | ~33 hrs | ~11 hrs |
| 5,000 | 32 hrs | 26 hrs | ~19 hrs | ~6.5 hrs |
| 15,000 | 17 hrs | 13 hrs | ~10 hrs | ~3.3 hrs |
| 50,000 | 8 hrs | 6.5 hrs | ~5 hrs | ~1.6 hrs |

*Values computed from the deployed relation `T = 4139·Q^−0.5963` (the Corrected column), not Searcy's raw table — they diverge below ~5,000 cfs.*

The PoR→GF segment accounts for 75% of total travel time (slower pooled sections above the falls), while GF→LF accounts for 25% (faster flow through the gorge). Discharge is floored at 1,000 cfs, so the PoR→GF time-shift spans **~5h (high water) to ~50h (the low-water floor), ~19h at median flow** — not the "19–33h" stated in earlier versions, which understated the low-flow end.

### 3.4 Upstream Gauge Extensions

For gauges upstream of Point of Rocks, baseline travel times are from Searcy Table 2, adjusted with the same 0.80 multiplier and scaled by the same flow-dependent function.

| Gauge | Baseline (median flow) | Uncertainty |
|-------|------------------------|-------------|
| Point of Rocks | 26 hrs | ±10% |
| Shepherdstown | 50 hrs | ±15% |
| Hancock | 120 hrs (~5 days) | ±15-20% |
| Cumberland | 181 hrs (~7.5 days) | ±15-20% |

**Limitation:** The Searcy power law was calibrated specifically for the PoR→LF reach. Upstream reaches have different channel characteristics. Upstream travel times are best used for "pulse is coming" awareness rather than precise arrival timing.

### 3.5 Iterative Convergence Algorithm

Travel time depends on flow, but we look up *historical* flow — creating a circular dependency.

**Problem:** Current flow = 1,200 cfs → travel time ~45h → look up PoR from 45h ago → find 1,900 cfs → but 1,900 cfs corresponds to ~34h, so that water already passed.

**Solution:** Iterate until convergence (within 1 hour):
1. Start with current flow → calculate travel time
2. Look up historical PoR from that many hours ago
3. Recalculate travel time based on that historical flow
4. Repeat until stable

Typically converges in 2-3 iterations. As of v36.4 this iteration runs on **both** the client and the
server (the server previously did a single pass), so the displayed and validated estimates compute the
time-shift by the same method.

### 3.6 Wave Celerity Adjustment

During rising flood events, the wave front travels faster than bulk water velocity (Fread, 1973). The pressure signal propagates faster than the water itself.

**Implementation:**
- Compute rate of rise from PoR history (% change per hour)
- Reduce travel time: 2% reduction per 1%/hr rise rate
- Maximum reduction: 30% (physics limit)
- Applied only during confirmed "rising" conditions

| Rise Rate | Travel Time Reduction | 19h Baseline → |
|-----------|----------------------|----------------|
| +2.5%/hr | 5% | 18.1h |
| +5%/hr | 10% | 17.1h |
| +10%/hr | 20% | 15.2h |
| +15%/hr+ | 30% (max) | 13.3h |

---

## 4. Edwards Ferry Stage-Discharge Model

### 4.1 Gauge Description

Edwards Ferry (USGS 01644148) is a stage-only gauge located ~16 river miles upstream of Great Falls (13.6 miles in a straight line by the USGS site coordinates; through v39.19 this sentence said "~2-3 miles", which was wrong), draining 96.3% of the Little Falls basin (11,130 mi²). It provides gage height but no discharge. As the nearest gauge above Great Falls it is valuable for estimation, but the lack of discharge data requires a stage-discharge model.

### 4.2 Power-Law Calibration

We analyzed **5,220 deduplicated daily observations** from 2011-2026 using USGS daily value data:

1. Paired EF daily mean gage height with LF daily mean discharge
2. Excluded ice-flagged periods (USGS qualifier "e" or "Ice")
3. Excluded EF stage < 2.0 ft (below reliable measurement range)
4. Deduplicated by date (USGS returns two time series for this gauge; averaged)
5. Fit power-law: `LF_cfs = a × EF_stage^b` (physically appropriate for open-channel hydraulics)

**Important distinction: gauge accuracy vs. predictive accuracy.** All EF stage readings have been verified against the USGS API (7/7 spot-checks exact match). The gauge is accurate. However, a single stage reading at one location is a limited *predictor* of discharge at a downstream point — especially at low flows, where local channel geometry, vegetation, and dam operations dominate the stage-discharge relationship. This is why the ensemble weight is flow-dependent (§5.4).

### 4.3 Default Model

```
LF_cfs = 126 × EF_stage^2.46
```

| Metric | Value |
|--------|-------|
| R² | 0.91 |
| Median error | 11.7% (hourly) / 6.3% (daily) |
| RMSE | 3,391 cfs |
| Exponent | 2.46 |
| Observations | 5,220 (2011-2026, deduplicated) |

The exponent (2.46) is consistent with typical channel geometry power-law exponents (2.0-3.0) for natural rivers.

**Hourly validation:** Both models were re-estimated on 117,704 hourly observations (2011-2026). Coefficients changed less than 5% and exponents less than 0.05, confirming the daily-calibrated parameters are not materially biased. Autocorrelation inflates precision but does not bias OLS estimates, confirmed by Newey-West HAC standard errors and subsampling at 24h and 168h intervals. See `analysis/refit_powerlaw_hourly.py/.R`, audit: `analysis/powerlaw_refit_audit.md`.

### 4.4 Cold-Water Model

Analysis of 3,354 daily observations (1,680 unique dates; 12,959 hourly), 2021-2026, with concurrent water temperature data revealed temperature-dependent coefficients. Cold water has higher density and viscosity, altering the stage-discharge relationship.

| Condition | Formula | When Applied |
|-----------|---------|--------------|
| **Cold** | `LF_cfs = 160 × EF_stage^2.36` | Water temp ≤ 10°C (50°F) |
| **Default** | `LF_cfs = 126 × EF_stage^2.46` | Water temp > 10°C or unavailable |

The cold-water model improves winter RMSE by **10.9%**. A full three-regime model (cold/moderate/warm) was tested but degraded warm-season accuracy by 18.1%. The cold-only approach captures the largest improvement without negative side effects.

### 4.5 Temperature Data Source

Water temperature is fetched from Point of Rocks (USGS 01638500, parameter 00010). When temperature data is unavailable, the system falls back to the default model.

---

## 5. Great Falls Estimation

### 5.1 Problem Statement

No USGS gauge exists at Great Falls. The estimation combines upstream gauge readings with the Edwards Ferry stage-discharge model.

### 5.2 Estimation Formula

```
GF_estimated = PoR(t - T_converged) + Monocacy + Goose Creek + Broad Run + Seneca Creek - Correction
```

Where:
- PoR(t - T_converged) = Point of Rocks reading from T hours ago (T = converged travel time, §3.5)
- Monocacy = current Monocacy discharge (joins 6 mi below PoR)
- Goose Creek = current Goose Creek discharge (joins 12 mi below PoR)
- Broad Run = current Broad Run discharge (0.66% of LF, joins between Goose Creek and EF)
- Seneca Creek = current Seneca Creek discharge (0.87% of LF, joins below EF, above GF)
- Correction = learned correction factor for current flow bin and flow state (§6)

### 5.3 Ensemble Blending

The final estimate blends two independent models:

```
GF_final = (1 - w) × GF_PoR_model + w × GF_EF_model
```

Where w = EF weight (flow-dependent, see §5.4), GF_PoR_model = time-shifted PoR + tributaries, GF_EF_model = Edwards Ferry power-law estimate.

This ensemble reduces variance by combining a spatially distant but data-rich gauge (PoR, ~34 mi) with a nearby but data-limited gauge (EF, ~16 mi).

### 5.4 Flow-Dependent Weighting (Logistic Ramp)

A **7-approach model comparison** on 117,704 hourly observations (2011-2026) with Leave-One-Year-Out cross-validation (14 folds) identified a smooth logistic ramp as optimal. The EF gauge is accurate (USGS-verified), but its **predictive value** depends on flow regime — the logistic function captures this relationship continuously:

```
ef_weight = W_MAX / (1 + exp(-K × (ln(flow) - ln(MIDPOINT))))
         = 0.40  / (1 + exp(-5.0 × (ln(flow) - ln(10000))))
```

| Flow Level | EF Weight | PoR Weight |
|------------|:---------:|:----------:|
| 1,000 cfs | ~0.0% | ~100% |
| 3,000 cfs | 0.1% | 99.9% |
| 5,000 cfs | 1.2% | 98.8% |
| 10,000 cfs | 20.0% | 80.0% |
| 20,000 cfs | 38.8% | 61.2% |
| 50,000 cfs | 40.0% | 60.0% |

At low flows, EF weight is near zero (avoiding the negative-skill regime where local channel effects dominate). At high flows, it asymptotes at 40%. The logistic ramp achieved an out-of-sample RMSE of 1,907 cfs, a 4.6% improvement over the best alternative (flat 35% step function). Cross-language verified: blind Python and R subagents agree on the winner (RMSE within 7 cfs). See `analysis/horserace_v2_python.py`, `analysis/horserace_v2_R.R`, audit: `analysis/horserace_v2_audit.md`.

### 5.5 PoR-Delta Staleness Correction

When the river is rising or falling, the time-shifted PoR reading (~19h old at median flow, up to ~50h in low water) comes from a different flow regime and systematically misestimates current GF conditions. The PoR-delta correction scales the time-shifted estimate by the proportion of change observed at Point of Rocks since that reading:

```
IF |PoR_change%| > 5%:
    ratio = PoR_now / PoR_then
    decay = min(0.50, sqrt(staleness / travel_time))
    corrected = estimate × (1 + (ratio - 1) × decay)
```

The **decay factor** accounts for wave travel: if the time-shifted reading is 16h old and PoR→GF travel is 19h, the change at PoR has only partially reached GF. The sqrt ramp gives ~50% correction at 25% elapsed. The 0.50 cap prevents overcorrection on rises — cross-verified on 42,837 hourly pairs.

**Backtest results** (5,220 days, 2011-2026): PoR-delta correction reduced Rising RMSE by 17.8% (6,117→5,027 cfs) and Overall RMSE by 25.6% (3,981→2,963 cfs) with near-zero rising bias (+87 cfs vs baseline -2,286 cfs). See `analysis/backtest_approaches.py`.

### 5.6 Soft LF Ceiling

The GF estimate is capped at **120% of the latest Little Falls reading** (typically 10 to 70 min old). On rising rivers, GF legitimately exceeds LF (the flood wave arrives at Great Falls before Little Falls), but the PoR-delta correction combined with EF blending can overshoot by 200% or more. The 120% ceiling limits extreme overshoots while preserving the legitimate rising signal. A 110% ceiling was tested but created a -509 cfs systematic under-prediction bias during rising events; 120% achieves near-zero rising bias (-61 cfs). A tool used to assess rising river conditions must not systematically under-predict. Cross-verified on 42,837 hourly pairs in Python and R. See `analysis/backtest_comprehensive.py`.

**Indicator (v39.3).** The cap limits the displayed number, not the river. The real flow can be above the capped number, especially on a rising river, where Little Falls responds later. When the cap binds, the one notice box under the confidence line (v39.8; before that a separate note) starts with "Capped:", gives the model's own value (after the learned correction, before the cap) and the value held, and says the real flow may be above the number shown. Both the cfs and the ft are held. The inputs panel has a "Display cap (120% of Little Falls)" row (called "120% ceiling" through v39.7). The cap line alone never carries the "believe the river" sentence. Where the cap moves the number by under 1 cfs after rounding, only the inputs row says so. With Little Falls missing the browser shows no estimate at all. When Little Falls or Point of Rocks is ice-affected the browser shows the EF-only estimate, which has no cap, so no note appears. The note describes the number on this screen. The server's logged value can differ (flag `ceilBound` in `validation_log`). Wording and tests: `analysis/cap-indicator-plan-2026-11-10.md`.

### 5.7 EF Discrepancy Check

When EF estimate differs from PoR estimate by more than 50%, the system skips ensemble blending and uses PoR-only. This guards against ice-affected EF readings, backwater conditions, or gauge malfunctions that would corrupt the ensemble.

### 5.8 Hysteresis Correction

At the same stage, a rising river carries more flow than a falling river (Fread 1973, Henderson 1966). The system applies fixed, literature-informed multipliers to the **client-side** Edwards Ferry estimate:

- Rising ×1.08 (+8%), falling ×0.92 (−8%), steady ×1.00 — **fixed priors, not learned** (they do not adapt to validation errors)
- Applied client-side only, to the EF component of the local ensemble and the shadow-model comparison; the server-written (validated, displayed) GF estimate applies no hysteresis multiplier

*(An adaptive-EMA update path (α = 0.2, clamped to ±20%) exists in the code but is not wired into the validation pipeline, so the multipliers stay frozen at the values above.)*

### 5.9 Confidence Indicator

Reflects **data quality**, not prediction accuracy:

| Level | Conditions |
|-------|------------|
| HIGH | Tributary data available AND time-shifted PoR history AND EF trend agrees |
| MEDIUM | Missing time-shifted data OR EF trend disagrees |
| LOW | Missing tributary data OR no PoR trend data |

Downgrades: EF trend conflict, insufficient history for time-shifting, tributary gauges offline.

The shown label also drops one notch for each active display advisory (Edwards Ferry divergence; the Little Falls residual advisory, which is driven by a recent validated check at least 15% below Little Falls). So it mostly reflects how complete the inputs are, and it also drops one step after a check against Little Falls found the estimate at least 15% too low, until a later check finds it less than 7.5% too low (an estimate that is too high also counts); it stops when there has been no check for 12 hours. It is not a measured error rate.

**EF divergence advisory (v37.13).** A further display-only downgrade: the hourly cron computes
D = bare-EF-power-law ÷ PoR-side estimate each cycle and keeps a trailing 5h median (fail-closed —
≥3 valid samples, EF reading ≤2h old and in rating/sanity range, cold water ≤10 °C ineligible with
1 °C re-eligibility hysteresis, Nov–Mar proxy when temp is unknown). When D̄ ≥ 1.20 sustains
(deactivates below 1.15), the GF card drops its displayed confidence one further notch (stacking
with the trend downgrade above) and shows a "Cross-check gauge disagrees" line in the amber notice box (v39.8; before that its own advisory box)
explaining why: across a 15-year replay, divergence-active hours were ~2.4× less accurate with ~3×
the >25%-miss rate, mostly under-reads. Server-authoritative (`ef_divergence/state` row shipped in
the learning payload; the client hides state older than 2h). Each completed firing is logged as an
append-only `ef_divergence_episode` row (v37.14): start/end, cycles, peak and mean D̄, LF range,
lfAtPeak, and a per-cycle {t, D̄, LF} trail (capped at 336 entries) — so how often and in which flow
regimes the advisory fires is durably documented. The displayed copy states the disagreement and the
caution; the accuracy statistics behind it live here and in the advisory plan, not on the card
(user-directed copy trim, v37.14). **Display-only by mandate:** the
corresponding v38.0 *estimator* change (shifting weight to EF during divergence) failed its
pre-registered backtest gate — in most historical below-PoR events EF did not read high at all, and
false activations were confirmed harmful — so nothing here touches the estimate, weights, or
learning (see `analysis/v38_gate_verdict_2026-07-20.md`).

**LF-residual advisory (v37.15).** A sibling display-only signal for the events the EF cross-check
is structurally blind to: water entering *below* Edwards Ferry (a 2026-07-22 storm produced a −21%
hard-flagged under-read while D̄ never crossed 1.15). The trigger is the model's **own validated
scorecard** — whenever the single pending prediction matures, its corrected error against observed LF is
fed to a latch: a pair ≤ −15% latches ON, > −7.5% clears, in between holds; the advisory shows only
while the newest pair is ≤ 12h old (fail-closed on signal gaps; the latch itself survives, so a
mid-deadband pair after a gap resumes the advisory). Rule and thresholds were chosen by a
decision-gated backtest over the frozen 15-year v38 dataset (blind Python/R dual-verified):
predictions made while this banner was up scored a median |error| of 10.6% vs 1.8% baseline, with
~21× the ≤−25% under-read rate — mostly genuine alarms, at ~4.9% duty. The signal is inherently
*reactive*: it cannot fire before the first bad validation arrives, so the first miss of every
episode goes unflagged. When active and fresh (≤2h client guard), a "Recent estimates ran low" line is added to the same notice box (v39.8; before that a second advisory box)
and displayed confidence drops one further notch (stacking with the divergence advisory above is
intended — different observables). Server-authoritative (`lf_residual/state` row; completed firings
logged as append-only `lf_residual_episode` rows with per-pair error/LF trails; validation entries
stamped `lfResidualActive`/`lfResidualLastErrPct`). Evidence and decision record:
`analysis/lf-residual-advisory-plan-2026-07-23.md`. **Display-only by mandate** — nothing here
touches the estimate, weights, or learning.

### 5.10 Uncertainty band (empirical 90% CI, v36.1; not shown on the page since v39.18)

Through v39.17 the inputs panel showed this band as a "90% CI" row, marked "(around the capped value)" while the cap held the number down (v39.3). From v39.18 the page no longer shows it (owner's decision, TODO A8; a rebuild from live data is parked to spring 2027). The browser code still computes the band (table EMPIRICAL_CI_90, centred on the displayed value, which may be the capped value, section 5.6) and the server still logs it in tick_log.ci (section 6.10.1); test/confidence-parity.test.mjs keeps the two copies equal.

The band is a calibrated, **asymmetric** 90% interval based on empirical quantiles of the *corrected* residual. Through v39.17 it was shown like this:

```
90% CI: 2,900 – 3,500 cfs
```

**Methodology (v36.1, C2):** The interval is calibrated on the **corrected residual** `r = (displayed estimate − actual LF)`, the residual the user actually sees — not the bare ensemble error. Quantiles were derived by replaying the **real production model** over 126,916 hourly observations (2011-2026, including the four tributaries and LF stage) in a prequential EMA backtest (`analysis/ci_backtest_harness.mjs`), logging `r` per validated prediction, and binning by the model's own `(flowBin, flowState)` output — the exact key the display looks up. Residuals are non-normal and, after the bias correction, genuinely two-sided and often asymmetric (e.g. `50000+/falling` is q05 = −4,099, q95 = +6,429).

**CI formula (sign-aware):** `[estimate − q95(bin), estimate − q05(bin)]`, where q05/q95 are the 5th/95th percentiles of `r` for the flow bin × flow state. This follows from `actual = estimate − r`: a 90% interval for `r` maps to `[estimate − q95, estimate − q05]` for the true flow. (Through v36.0 the band was the symmetric `estimate ± (q95−q05)/2`, which discarded the sign and could not represent an asymmetric or same-signed interval — fixed in v36.1.)

**High flow:** the 25000-50000 and 50000+ bins use the wider of the multi-/single-pending backtest tails, so the band does not under-cover the laggier correction the deployed cron actually serves.

**Semantics:** because the model is validated against Little Falls discharge, the band is an *LF-equivalent-flow* interval at the GF location — it bundles GF model error plus GF→LF routing / ungauged-flux variability, not pure GF model uncertainty.

**Verification:** blind Python + R derivation (agree < 1e-9) + independent auditor + 6/6 live-USGS provenance spot-checks; out-of-sample coverage 88.4%, deployed-proxy (single-pending) coverage 89.1%. See `analysis/ci_v36.1_backtest_plan.md` and `analysis/ci_v361_derivation_spec.md`.

---

## 6. Learning & Validation System

### 6.1 Prediction-Validation Cycle

Each Great Falls estimate is validated ~6-7 hours later when water reaches Little Falls:

1. Store prediction with timestamp, flow bin, and flow state
2. When the water arrives, read the **observed Little Falls discharge** (`lf.q`)
3. Compute error: (predicted − actual) / actual, where *actual* is that raw LF reading
4. Update correction factor using EMA (§6.4)

**What "actual" means here — read this before interpreting any accuracy figure.** Step 2 previously
read "calculate what GF actually was." That was false, and the distinction matters. **No Great Falls
ground truth exists** — there is no USGS gauge, NPS station or adjusted-flow series at the falls — so
nothing in this system ever observes GF discharge. The validation target is the raw Little Falls
reading, and the model is scored on how well it predicts *that*.

The consequence is an **estimand mismatch**: every calibrated component points at Little Falls, not
Great Falls. The EMA correction learns on (prediction − LF); the Edwards Ferry power law was fit to
LF discharge; the §5.7 confidence band is quantiles of (prediction − LF); and the displayed estimate
is capped at 120% of LF. The number the app calls "Great Falls flow" is therefore structurally
**"Little Falls discharge, one GF→LF travel time ahead."** For a paddler that is a defensible and
arguably preferable target — Great Falls conditions are in practice read off the Little Falls gauge —
but it is not, in principle, the same quantity as discharge at the falls.

**How large is the difference? Small, and smallest exactly when you might fear it is largest.** Only
withdrawals *between* Great Falls and the Little Falls gauge separate the two, and there is just one:
the Washington Aqueduct's Little Falls intake, which draws from the Little Falls Dam gage pool
(~28 MGD ≈ 43 cfs on a typical shoulder-season day). The other diversions are **above** the falls —
Washington Aqueduct's Great Falls intake, WSSC at Swains Lock, Fairfax Water at Seneca (see §9's
water-withdrawal row) — so they lower Great Falls and Little Falls alike and are not part of this
difference at all. Against that, in-reach tributaries add flow back: Difficult Run (01646000) and
Cabin John Creek (01645704) together contribute roughly 7–11 cfs.

Net, the Great Falls → Little Falls wedge is on the order of **−10 to +70 cfs**. And during drought —
when the fraction would matter most — operator records show the Washington Aqueduct shifting its
entire load to the *above-falls* Great Falls intake, with the Little Falls intake reported at
**0 MGD** through the September 2025 low-flow period. At those flows the wedge is approximately zero
or slightly negative (Little Falls running marginally *higher* than Great Falls).

So the estimand mismatch is real but is a **matter of precision in description, not of accuracy**:
it does not put a meaningful systematic error into the displayed number, and it is in any case
absorbed by the learned correction. A 2026-02 three-agent investigation reached the same conclusion
independently (v31.2): systematic errors are 2–7× larger than total withdrawals and are driven by
ungauged drainage area, not by diversions.

What genuinely *is* unidentifiable from the error signal is Great Falls discharge itself: no term in
the residual observes it, so no amount of learning can recover it. USGS does publish an adjusted
companion series — **01646502, "Potomac River, adjusted, near Wash, DC"** — which adds diversions
back above the Little Falls gauge, but it is daily-mean only and is a basin total rather than a
decomposition by intake.

This is a documented limitation, not a defect being hidden — see TODO "Reassess LF ground-truth bias"
and `analysis/lf-ground-truth-bias-scoping-2026-08-28.md`.

### 6.2 Correction Bins

Corrections are learned separately for 18 bins (6 flow levels × 3 flow states):
- **Flow bins:** <3k, 3-6k, 6-12k, 12-25k, 25-50k, >50k cfs
- **Flow states:** rising, falling, steady

### 6.3 Hierarchical Fallback

When a specific bin × state combination has fewer than 5 observations, the system falls back through three tiers:

1. **Tier 1 — Same bin, pooled states:** Observation-weighted average of all flow states within the same flow bin that have ≥5 observations. This preserves flow-regime specificity while relaxing the state requirement.
2. **Tier 2 — Adjacent bin, same state:** Uses the correction from the nearest neighboring flow bin (lower neighbor preferred) with the same flow state. Falls back to `steady` if the requested state is unavailable.
3. **Tier 3 — Cold start:** Returns 0 (no correction applied).

**Linear blending** eliminates the discontinuity at the 5-observation threshold:

```
weight = min(1, count / 5)
correction = weight × bin_correction + (1 - weight) × fallback_correction
```

At n=0, correction is 100% fallback. At n=5, correction is 100% bin-specific. The transition is smooth and monotonic.

This is a **read-side only** change — no modification to how the server validates predictions or updates correction bins. The fallback applies identically on both client and server via shared helper functions (`getBinCorrection`, `getFallbackCorrection`).

**Flow-edge smoothing (v37.0, C45):** the *applied* correction (`getGFCorrectionInterpolated`) is continuous in flow across the **low/mid** bin boundaries (3,000 / 6,000 / 12,000 cfs). Within ±12% flow of each, it ramps linearly in log-flow between the two adjacent bins' corrections; away from a boundary it returns the bin's exact correction (so mid-bin output is unchanged). The **25,000 and 50,000 boundaries are intentionally left as hard steps** — at high flow the correction reflects genuine flow-regime structure, and a prequential 14-yr backtest (blind Python+R, independent auditor) showed that smoothing those boundaries *degraded* accuracy (the 25,000–50,000 bin worsened), whereas the shipped low/mid-only design is accuracy-neutral-to-better (pooled MAE −1.1%, RMSE −0.6%; high-flow bins exactly unchanged). This is **application-only**: the 18-bin EMA still learns on the discrete `getFlowBin(rawFinalUnclipped)`, so there is no learn↔apply feedback. Identical on client and server (`getGFCorrectionInterpolated` in `shared-model.js` ↔ `shared/model.js`, parity-tested). Trend-state-axis smoothing (Phase 2) was deferred.

### 6.4 EMA Smoothing

Correction factors update via exponential moving average:
```
new_correction = α × latest_error + (1 - α) × old_correction
```
With α = 0.3, weighting recent observations more heavily while maintaining stability.

### 6.5 Outlier Filtering

Through v37.x, errors >3 standard deviations from the bin mean were discarded (hard flag). Since **v39.0 they are learned, not discarded**: a z > 3 observation is a *soft* flag (§7.2). z is computed against the bin's EMA (`emaMeanError ?? meanError`) using the lifetime σ, needs at least 10 prior observations and a positive finite σ, and must exceed 3 strictly. The observation is learned through a clamp: the EMA step uses the error clipped to EMA ± 2σ_pre, where σ_pre is the bin's σ **before** the observation enters the sums (the pre-v39.0 clamp used the post-update σ, so an extreme error widened its own clamp). A clamped observation therefore moves the EMA by at most α·2·σ_pre = 0.6·σ_pre. Lifetime sums (count, sumError, sumErrorSq) still take the raw value, so the bin's lifetime σ still jumps when a raw extreme enters; stage bins follow the same rule. Physical data corruption (gauge malfunction, ice) is screened by the hard checks (stage-discharge, low flow + high stage), not by this filter.

### 6.6 Flow State Classification

The threshold scales with flow magnitude:
```
threshold = max(100 cfs, 0.02 × current_flow)
```

| Flow Level | Threshold | Effective % |
|------------|-----------|-------------|
| 2,000 cfs | 100 cfs | 5.0% |
| 5,000 cfs | 100 cfs | 2.0% |
| 10,000 cfs | 200 cfs | 2.0% |
| 50,000 cfs | 1,000 cfs | 2.0% |

Flow state is determined from the observed PoR rate (**6-hour lookback** on stored PoR history). Cold-start behavior differs by runtime: the **client** falls back to NWS forecast trend direction when its PoR history is too sparse to classify a trend (rise-rate gate: fewer than 4 readings, or no ~6h-spaced baseline); the **server** (cron — the sole learner/validator) returns `steady` when its PoR history has fewer than 8 entries or lacks a reading ≥6h old, and never consults NWS for flow state. The 6-hour window matches the median PoR→GF travel time and is wide enough to capture the Potomac's slow recession dynamics (median |Δcfs|/2h is only ~1% at baseflow; over 6 hours the same recession registers above the 2% threshold).

Separate corrections per flow state account for momentum effects (rising water moves faster) and hysteresis (falling water drains slower).

### 6.7 Background Scheduler

A serverless function executes every hour:
1. Fetch USGS data for all gauges
2. Store PoR history to cloud database (72-hour window)
3. Validate pending predictions against actual LF readings
4. Update correction bins with new error data
5. Clean up stale predictions (>48 hours → deleted)
6. Make a new prediction; store it only if no earlier prediction is still waiting to be checked

The model learns from most checks, even when no browsers are open, but it can lag a fast-changing river.

### 6.8 Health Monitoring

- **Consecutive runs:** Streak of on-time hourly executions
- **Missed runs:** Count of skipped hourly cycles
- **Stale cleanup:** Predictions >48 hours deleted, not validated
- **Admin reset:** Clears flow-bin corrections while preserving health statistics

### 6.9 Historical Accuracy Tracking *(retired v33.2)*

An earlier build displayed a `100% − MAE%` "Historical Accuracy" badge. It was removed in v33.2 as structurally misleading (it scored the uncorrected model and conflated bias with noise); the display element remains hidden. Current accuracy reporting lives in the forecast-validation metrics (§8.6) and the learning panel.

### 6.10 Audit logging (v39.2)

Purpose: the next event can be audited from stored rows alone. Everything here is observation only. It reads values the estimate and the learning already computed, runs after the writes it describes, and never feeds the estimate, the bins or the correction. `makeGFPrediction` gets an optional write-only `trace` argument; its return value is identical with and without it.

**Log types** (all in `potomac_observations`, no migration, insert only):

| observation_type | gauge_id | Rows | Size (stored) | Retention |
|---|---|---|---|---|
| `tick_log` | tick start as ISO with milliseconds, e.g. `2026-11-10T14:00:03.412Z` | 1 per run, 24 a day | about 1.7 KB (average stored size over the month to 2026-12-10) | 180 days |
| `validation_log` | `<valAt ISO>_<pending row id>` | 1 per logged fate, about 3 a day (98 in the 30 days to 2026-12-10) | about 1.6 KB for claimed fates (all 98 rows so far were claimed; no other fate has happened, so the 0.4 KB for other fates is still an estimate) | 730 days |
| `bin_snapshot` | `<YYYY-MM-DD>T03:00:00.000Z` | 1 a day | about 1.7 KB | 730 days |
| `log_health` | `system` | 1 row, upserted only when a log write fails | under 1 KB | never pruned |

Sizes are the average stored size of a row over the month to 2026-12-10 (TODO A3b); `log_health` is not measured. At these sizes the steady state is about 12 MB (4,320 run rows at 1.7 KB, about 2,400 validation rows at 1.6 KB, 730 snapshots at 1.7 KB), not counting the `nws_fc` rows (section 6.10.2). Re-measure when a row gains fields.

**`tick_log` fields** (`v` = schema, 1 through v39.5, 2 for v39.6 to v39.10 and 3 from v39.11 (adds `src` = `new` | `new_429` | `old` | `old_nokey`, the source of the main USGS request; `att` = attempts; `pub` = per gauge `{lm, t}`, the publish time and reading time of the newest reading, null on the old service; and unknown USGS qualifier codes in `aux.unkQ`), `ver` server version (it identifies the server code), `commit` (null on all 745 run rows checked on 2026-12-10; the other log rows take it from the same source; the platform variable `COMMIT_REF` is not available to the scheduled function, TODO A3j), `at`, `out` = `predicted` | `no_prediction` | `error`, `why`, `err`, `ms`). `why` is `ice_skip`, `null_lf_or_por`, `usgs_fetch_failed`, or on other errors the stage the run died in (`fetch`, `store_history`, `validate`, `predict`, `store`, `housekeeping`). Inputs `in`: `lf`, `por` as `{q, qT, h, hT}` (value and reading time, discharge and stage); `mono`, `goose`, `br`, `sen` as `{q, qT, eff, fb}` (reading, reading time, flow actually used, true when the drainage-area fallback replaced a missing reading); `ef` `{h, hT}`; `tC`, `tT` water temperature and its reading time; `ice`; `porHist` `{n, firstT, lastT}`. Model fields (null when no prediction): `rise` `{r, rst}` PoR rise rate and its flow state; `trv` `{t0, t, it, stop, mult, nohist, gf2lf}` first and final PoR to GF travel time, passes, exit, multiplier; `hist` `{cfs, ago, ts}` the time-shifted PoR reading, its age and its time; `pre` `{cfs, shifted}` estimate before the PoR-delta; `delta` `{pct, decay, ratio, on}`; `por.est`; `ef` `{est, type, w, used, disc, skip}`; `raw` `{cfs, stage}` unclipped raw final; `corr` `{bin, st, c, unc}` correction in force and the corrected value before the ceiling; `ceil` `{lim, bound}`; `final` `{cfs, stage, ts}` where `ts` is the join key to `validation_log.predTs`; `due`; `adv` `{dbar, ef, lfr, lfe}` banner state (also on no-prediction ticks); `slot` = `stored` | `skipped_in_window` | `replaced` | `insert_failed` | `none`; `val` `{n, cleaned}`; `aux` `{snapshot, prune, logFail}` where `logFail` lists the log writes that failed or timed out this tick, cut at 10 entries; `logFailTotal` is the full count, but it caps at 50 because the budget keeps at most 50 failure entries.

`trv.stop` values: `converged`, `max_iter` (pass cap reached), `no_hist` (no PoR reading near the first lookup time), `hist_lost` (a later pass moved the lookup to a time with no reading; the earlier reading is kept). `hist_lost` was not in the plan; the loop has that exit, and calling it `converged` or `no_hist` would be false.

**`validation_log` outcomes** (one row per logged fate of a pending row; `claim_failed` leaves the row in place, so it is not terminal and the row can be logged again on a later tick; written after the success ping; queued rows can be lost, see the end of this section):

| outcome | meaning |
|---|---|
| `validated` | claimed; clean or soft-flagged; learning ran |
| `hard_flagged` | claimed; hard flags; learning skipped |
| `bin_read_failed` | claimed; the correction-bin read failed; learning and accuracy skipped (not an early exit in the code; the iteration runs to its end) |
| `stale_deleted` | removed by the 48 h sweep (`ageH`, `delFailed`) |
| `bad_due_deleted` | removed because `validationDue` could not be parsed |
| `replaced_missed_window` | `storePrediction` replaced a row whose validation window had passed |
| `claim_failed` | the claim delete returned an error; the row was not scored |
| `claim_lost` | the claim delete matched no row (another run won): the double-claim audit row |
| `claimed_then_threw` | the claim delete succeeded and a later step in the same validation threw; written by the handler catch (`claimErr` holds the error text) |

Rows for claimed fates carry values, truth timing (`actualT`, `actualStageT`), stages, flags, the learning gates (`learned`, `binReadFailed`, `binWriteFailed`, `stageBinWriteFailedKey`, `accuracyCounted`), `binBefore` `{n, ema, sd}` copied before the in-place update, `binAfter` the full bin as stored (null when the write failed), `stage` `{key, before, after}` for the paired stage bin, `pairStored` (`written`, `deduped`, `error`), and `lb`, the post-update shadow leaderboard, when it was written. A row not yet due, or later than the 2.5 h window, is not a terminal fate and leaves no row; it ends later as `replaced_missed_window` (the next predicted tick replaces it) or `stale_deleted` (48 h sweep). Pending rows removed outside the cron, by the sync-learning replace and by the admin reset, write no `validation_log` row. Validation rows are built when the fate happens but written after the success ping. A queued row is lost if the function dies before housekeeping or the 3 s general pool is spent; the loss is then listed in `tick_log.aux.logFail` (cut at 10 entries, with the count in `aux.logFailTotal`, which caps at 50) and counted in `log_health`. Error text stored in these fields has URLs replaced by `<url>`.

**`validation_log` value fields (v39.18 definitions).**
- `errStage`: the stage error in feet: the raw final stage (the predicted stage on old rows) minus the Little Falls stage at validation, rounded to 0.01 ft; positive means the model's stage was too high; null when either stage is missing.
- `z`: the outlier score of the raw error in cfs: `|error minus the bin's centre| / the bin's spread`. The centre is the bin's EMA mean error (the lifetime mean when there is none). The spread is the lifetime standard deviation `sqrt(sumErrorSq/count - meanError^2)` of the bin as it was before this check. Logged to two decimals only when it is above the outlier threshold, 3; otherwise null. It is also null when the bin has fewer than 10 checks or no spread. A logged `z` also appears in `flags` as `OUTLIER:z=...`.
- `tC`: water temperature in degrees Celsius at Point of Rocks (USGS parameter 00010), taken by the same run that validated the row, that is at validation time, not at prediction time; one decimal; null when unknown.
- `gateVersion`: the version of the anomaly gate rules that scored the row. It is the fixed string `'v39.0'` (the learn-outliers-softly rule) and does not follow `ver`. It is on every validation row, including the non-claimed fates.
- `efDiv`: the Edwards Ferry divergence value D-bar that was in force when the prediction was made (the median over the last 5 hours of the ratio Edwards Ferry-only estimate / Point of Rocks estimate; 4 decimals); the advisory switches on at 1.20 and off below 1.15. Null when there was none. `divActive` next to it is whether the advisory was on.
- `lfResErr`: the corrected error in percent (one decimal, negative means the estimate was too low) of the last validated check before the prediction was made, as held in the Little Falls residual advisory (`lastErrPct`). It is NOT this row's own error (that is `errPctCorr`). `lfResActive` next to it is whether that advisory was on.

**Recovery rule (state of a bin at time T).** Take the NEWER of (a) the last `bin_snapshot` with key at or before T and (b) the `binAfter` of the last `validation_log` row for that bin with `valAt` at or before T and outcome `validated` or `hard_flagged`. Then check continuity along the validation rows after the snapshot: each row's `binBefore.n` must equal the previous row's `binAfter.n` (the snapshot's `n` for the first). A break means an admin reset (see `audit_log`) or a lost log row; state is then known only from the next snapshot, and the auditor must say so. Do not prefer (b) blindly: after an admin reset an old `binAfter` is wrong. The leaderboard at time T is the `lb` of the last `validation_log` row at or before T that carries one, or the last snapshot, whichever is newer.

**Snapshots.** The tick at 03 UTC attempts the day's snapshot. Ticks at 04 and 05 UTC write it only if the day's row is missing. A duplicate key counts as success.

**Write safety.** `writeLogRow` never throws. Each call is raced against a timer of min(2 s, pool left); the elapsed time is charged to a pool. Pools: `general` 3 s (validation rows, snapshot, prune, `log_health`) and `tick` 3 s (reserved for the tick row). A hung validation write can use up `general` but cannot stop the tick row. A unique violation (23505) is `dup`, not a failure. Timeouts are counted apart from errors in `log_health` (`errors`, `timeouts`, `skipped`, `byType`, `lastError`, `lastAt`), because a timed-out insert may still land. Order inside a run: everything that existed before, the summary, the success ping, queued `validation_log` rows, snapshot (hours 3 to 5), prune (hour 3), the `log_health` flush when a log write failed, then the `tick_log` row. On error: the `/fail` ping, queued validation rows, then the error row. If the function time limit is hit after the ping, the tick row is lost and the gap in `tick_log.at` is the record. The pre-try `Supabase not configured` return cannot be logged (no client).

**Pruning.** Hour 3 UTC only, after the snapshot. For each of `tick_log` (180 days), `validation_log` (730), `bin_snapshot` (730): refuse unknown types before any query; refuse a cutoff younger than 30 days; select at most 100 ids older than the cutoff (`order by gauge_id`); never call delete with an empty list; delete with `observation_type = <type>` AND `id in (...ids)`, and read back the deleted ids: `tick_log.aux.prune.<type>.deleted` is the count the server returned, `cand` the count requested. Nothing else is ever deleted. `gauge_id` is fixed-width ISO text, so text order equals time order.

**Reading the logs (SQL only; no endpoint).**

```sql
-- ticks in a window
select gauge_id, data from potomac_observations
where observation_type = 'tick_log' and gauge_id >= '2026-10-10' and gauge_id < '2026-10-20' order by gauge_id;
-- validations in a window
select gauge_id, data from potomac_observations
where observation_type = 'validation_log' and gauge_id >= '2026-10-10' and gauge_id < '2026-10-20' order by gauge_id;
-- the snapshot for a date
select data from potomac_observations
where observation_type = 'bin_snapshot' and gauge_id = '2026-10-12T03:00:00.000Z';
```

**Tamper caveat.** Until 2026-11-13 the table's row-level-security policy "Allow public access" (ALL, role public, true) let anyone holding the anon key read, delete or forge rows, including these logs. That policy was removed on 2026-11-13: writing and deleting now need the service key. Rows, including these logs, can still be read with the anon key (policy "Allow public reads"). The logs remain operational evidence, not a signed or tamper-evident record: rows written before that date could have been altered, and a holder of the service key can alter any row.

**Not logged:** scored 48 h forecast rows (the forecasts visitors posted, with their later errors; TODO A3f), shadow-model per-tick outputs, client-side telemetry. The Weather Service forecast itself is archived from v39.15 (section 6.10.2). Difficult Run, the fresh-load label and the band are logged from v39.6 (section 6.10.1).

### 6.10.1 Difficult Run, confidence label and band (v39.6)

Logging only. Nothing here feeds the estimate, the bins, the learning or the truth (which stays Little Falls alone). Plan, audit (15 findings, all accepted): `analysis/truth-and-confidence-logging-plan-2026-11-10.md`. `LOG_SCHEMA` is 3 from v39.11 (2 for v39.6 to v39.10); a schema 1 row is a pre-v39.6 row and has none of these fields.

**Difficult Run (A5).** After the success ping, in its own try/catch, the cron makes one separate request (`sites=01646000&parameterCd=00060&period=PT6H`), bounded by one 2 s timer over the request and the body read, and skipped (`late_skip`) when the tick has already run 20 s. Worst case added after the ping is about 7 s (v39.15, changed in v39.16: with the archive on, the Weather Service wait of up to 5 s and up to about 4 s of writes (about 6 s at 03 UTC, when the `nws_fc` prune runs) can follow after the tick row, never past 25 s from the tick's start; measured 9 s after the tick row when the archive writes hang (11 s at 03 UTC); section 6.10.2) (2 s for this request plus the two 3 s log pools, measured 7.0 s with every request and log write hanging; the plan bound is 8.5 s). Result object: `q` (cfs of the last reading, or null), `t` (reading time, epoch ms), `at` (fetch start), `ms` (duration), `qual` (qualifier codes as read; the logger interprets one code only, `Ice`, see below), `ageMin`, `why` (null when clean; otherwise `http_error`, `parse_error`, `no_series`, `sentinel`, `ice`, `invalid`, `future`, `old`, `timeout`, `fetch_error`, `late_skip`, `internal_error`; `old` and `future` keep `q` and `t`), and on the tick row `tail` (the 6 hour series: `{t0, step: 15, v: [...]}` when regular, else `{ts, v}`; invalid values are null). Stored in `tick_log.in.dr` (with tail; null when no request was attempted, as on the error path) and, without the tail, in `validation_log.dr` for claimed fates that carry `actualCFS`, with `tickAt` as the join key to the tick row. Raw values only: the lag from the creek mouth to Little Falls is unknown, so no subtraction is stored. Real-time values are provisional and USGS later revises them, so these logged values are the only copy of what the cron saw. An Ice-qualified Difficult Run value is not stored as a flow. When the newest reading carries the Ice qualifier, `q` is null and `why` is `ice` (or `sentinel` when the value is also the -999999 sentinel, which is checked first). In the `tail`, every point that carries Ice, every sentinel and every negative value is null. `Ice` is the only qualifier code the logger interprets, and only for this purpose.

**Fresh-load label (A8).** `tick_log.conf` is the label **a fresh page load would show for the cron's readings**: the browser's rule applied with the Edwards Ferry trend equal to null. It is NOT what every visitor saw. A visitor with a long-open tab (the browser trend needs about four distinct hourly arrivals, so roughly three hours open) can see a label one notch different. Other gaps: the visitor's fetch moment, the client's flow-state method, the visitor's porHistory and the client's Edwards Ferry hysteresis multiplier. Fields: `freshLoad` ('high', 'medium' or 'low'), `freshLoadShown` (after one notch per active advisory; null when an advisory state is unknown), `tribs`, `shift`, `ef`, `st` (the ingredients), `advEf`, `advLfr`. Null on ticks without a prediction. `tick_log.in.efx` holds the raw Edwards Ferry stage tail (`tail`, last 16 readings in feet) and `tr1h` (the 1 hour trend the browser rule gives on that series), so the long-open-tab label can be rebuilt offline.

**Band (A8).** `tick_log.ci` = `{lo, hi, q05, q95, bin, st}`: the 90 percent band exactly as the page code computes it (since v39.18 the page no longer shows it), centred on the capped, rounded displayed value and using the table row of the bin of the raw unclipped final (`corr.bin`). Null where the page code gives no band. Derivable from `final.cfs`, `corr.bin`, `corr.st` and the band table of the code version named in `ver` (`commit` is null), so it is a convenience column.

**Binding to the browser.** The server holds copies of browser logic (label, advisory notch, band table and formula). `test/confidence-parity.test.mjs` executes the browser's own source text (the label block in `src/estimation/great-falls.js`, the `shownConfidence` lines in `src/ui/great-falls-ui.js`) over all 96 label inputs, compares `downgradeLabel` with the browser's `downgradeConfidence`, and compares `ci-table.js` with `EMPIRICAL_CI_90`. Change the browser lines and the test fails until the server copy is updated.


**Reading notes and open items (v39.6 amendments).**
- On ice ticks `conf` is null, while the page shows "LOW (Edwards Ferry only)". The label logged here exists only for ticks with a prediction.
- `freshLoadShown` uses the advisory state the cron computed in that run (`tick_log.adv`). If the write of the advisory state row failed, the stored state can differ from it.
- Tick `ms` now includes the Difficult Run wait, so the run time without it is `ms` minus `in.dr.ms`.
- Difficult Run qualifiers: the real USGS feed gives them as plain strings (`["P"]`); the parser also accepts the object form. The same mistake in the existing `fetchUSGSData` is deliberately NOT fixed (it would change the estimate path); see TODO A12.
- Unverified until production: the first real Difficult Run parse and fetch time; the Difficult Run outage rate (counts of `why` over weeks); the 30 s function limit; how often the fresh-load label differs from a long-open-tab label; that the estimate is unchanged over the next days (row sizes are measured, section 6.10).

### 6.10.2 Weather Service forecast archive (v39.15, limit changed in v39.16)

Logging only. Nothing here feeds the estimate, the bins, the learning or the scoring. Plan: `analysis/forecast-archive-plan-2026-11-24.md` (version 2). Audit and second pass: `analysis/forecast-archive-plan-2026-11-24.PLAN_AUDIT.md`.

**What it is.** One row per tick, `observation_type = 'nws_fc'`, `gauge_id` = the tick start ISO with milliseconds (equal to the `tick_log` key of the same run, so the two join on `gauge_id`). Kept 730 days (`LOG_RETENTION_DAYS.nws_fc`), pruned at hour 3 UTC. Row schema `v` 1 (`FC_LOG_SCHEMA`); `tick_log` stays schema 3.

**Request.** After the success ping, two plain GETs started together: `https://api.water.noaa.gov/nwps/v1/gauges/BRKM2/stageflow/forecast` and the same for `PORM2`. No custom header, no key, no contact detail, no fallback to the long `/stageflow` form. One abort controller and one real timer over both requests and both body reads, at most 5 s and never past the deadline (v39.16; 2 s in v39.15). The rule: 5 s when a full log write still fits after it before the 25 s deadline; with less time, the longest wait that still leaves room for a full log write, but never less than before (2 s, or the time left below 2 s). With `left` = tick start + 25 s - now, `cap = min(NWS_CALL_CAP_MS, max(left - NWS_WRITE_RESERVE_MS, min(NWS_CALL_CAP_LATE_MS, left)))`, where `NWS_CALL_CAP_MS` is 5000, `NWS_WRITE_RESERVE_MS` equals `LOG_WRITE_CAP_MS` (2000) and `NWS_CALL_CAP_LATE_MS` is 2000. So the limit is 5 s with 7 s or more left; the time left minus 2 s with between 4 and 7 s left; 2 s with between 2 and 4 s left; the time left below 2 s; no request (`late_skip`) with none left. In a late run with between 4 and 7 s left, an `nws_fc` write that hangs is no longer counted in `log_health`, because no time is left for the extra health flush. The row is lost in both versions and shows as a missing key. It is never shorter than the 2 s limit of v39.15. A gauge that timed out stores the limit that applied as its `ms`, so count timeouts by `why`. Server only, logging only; the estimate is unchanged. The body is read with a stream reader and a byte counter; a body beyond about 256 KB (`NWS_BODY_MAX`) is abandoned (the read is cancelled, nothing is parsed) and that gauge is recorded with `why: shape`. `content-length` is only a hint.

**Fields.** `v`, `ver`, `at`; `ft` (fetch start, epoch ms), `ms` (fetch duration); `in`: `lfq`, `lfT` (Little Falls flow and reading time), `porq`, `porT` (Point of Rocks), `fin` (the model's estimate of the tick, rounded to 0 decimals as `tick_log.final.cfs`), `out` (`predicted` or `no_prediction`); `g.BRKM2` and `g.PORM2`: `site` (USGS id the page files the series under), `http`, `why`, `ms`, `iss` (the forecast's own `issuedTime`), `gen` (largest `generatedTime`), `u`, `pu`, `pedts` (secondary units, primary units, `pedts` as received), `n` (points stored, at most 200; `nAll` appears only when the answer was longer), `sig` (first 8 hex of a SHA-1 over the points), `pts` (every point in order as `[validTime epoch ms or null, primary, secondary]`), and `rawHead` (first 1000 characters, URLs replaced) only for `shape` and `parse_error`. `why` is null on a clean call, else `timeout`, `fetch_error`, `http_error`, `parse_error`, `shape`, `late_skip` or `internal_error`. The scalars in `in` are primitive copies read after the tick, so a row older than 180 days (when its `tick_log` row is gone) can still be replayed.

**Order and time.** The request starts right after the ping and runs while the Difficult Run request and the existing log writes run. After the tick row the job awaits it, builds the row, writes it on its own pool `arch` (4 s), and at hour 3 UTC prunes `nws_fc`. If the write or the prune failed, one more `log_health` flush runs on the same pool. Every one of these calls ends by tick start plus 25 s or is not made. A skipped write is NOT counted in `log_health` (the flush obeys the same deadline); it shows only as a missing `gauge_id`. The worst case end of the run is the larger of today's worst case and 25 s. The 30 s platform limit is from memory and unverified (TODO A3h).

**Failure containment.** The whole block after the tick row has its own try/catch. `fetchNwsArchive` is `async`; its call site reads the switch and the clock inside a try and attaches a catch, so a synchronous throw, a rejection or a clock error gives a row with both gauges `internal_error`. If the row builder throws, no row is written and the failure is counted as `nws_fc` in `log_health`. None of this can reach the handler's catch, send a `/fail` ping or change the status or body.

**Kill switch.** `NWS_ARCHIVE=off` (the exact lower-case value `off`; anything else, such as `OFF` or `false`, leaves the archive on) turns off the request, the write, the extra health flush and the `nws_fc` prune. The job then behaves as v39.14 (the version string aside).

**What a replay must do itself.** The archive stores raw points, not the page's decisions. A replay must (1) apply the page's acceptance gate (a 24 h or 48 h value above zero, `parseNWSForecast` in `src/estimation/nws.js`); (2) read the flow as `(secondary || 0) * 1000`, the page's coercion, ignoring `u`; (3) keep points with a null time, as the page does; (4) take `now` from the tick time `at`, not a browser clock; (5) accept that the page empties its data on each refresh, so a replay gives the forecast once the series has arrived; (6) keep one known oddity, not fix it: the bias offset uses the first future point when all points are in the future. (Through v39.22 there was a second one, an Edwards Ferry branch that never ran because `01644148` is not in `NWS_LIDS`; it was removed in v39.23 and changed no value.) `in.fin` is the server's estimate, not the visitor's; on a no-prediction tick it is null and `in.lfq` stands in for it. The archive is the Weather Service's state at the tick, not what a visitor's service worker cache showed (up to 6 h old).

**Example query.**

```sql
select gauge_id, data->>'ver' as ver, data->'g'->'BRKM2'->>'why' as lf_why, data->'g'->'BRKM2'->>'n' as lf_n,
       data->'g'->'BRKM2'->>'iss' as lf_issued, data->'in'->>'fin' as fin
from potomac_observations
where observation_type = 'nws_fc' and gauge_id >= '2026-11-25' order by gauge_id;
```

**Open.** First prune: November 2028 (until then only mocks). Row size is an estimate (about 1.5 to 2 KB); measure with `pg_column_size`. Real behaviour of the Weather Service from Netlify is not verified.

---

## 7. Ice & Anomaly Detection

### 7.1 ADVM Physics

USGS Little Falls uses an Acoustic Doppler Velocity Meter (ADVM). Frazil ice — small crystals suspended in supercooled water — scatters and absorbs the acoustic signal, causing artificially low velocity readings even when stage (pressure transducer) remains accurate. This produces CFS readings far below actual discharge.

### 7.2 Two-Tier Scoring System

The system uses sensor fusion with two flag tiers. USGS ice flags are a separate upstream system — anomaly detection only runs when USGS says data is clean.

**Hard Flags** — physical data corruption → skip learning AND accuracy:

| Check | Signal | Threshold | Hard Score |
|-------|--------|-----------|------------|
| Stage-Discharge | LF stage vs ADVM velocity contradict | >35% discrepancy | +2 |
| Low Flow Sanity | Low CFS with elevated stage (classic ice); fires only when ice is plausible: water temp ≤ 5 °C, or Nov–Mar UTC when temp is unknown (v37.21) | <1,500 cfs @ >2.45 ft | +2 |

(Through v37.x a third hard check, *Statistical Outlier* — error beyond 3σ from the bin's lifetime mean, +2 — also sat here. v39.0 moved it to the soft table; `STATISTICAL_OUTLIER` flag strings occur only in rows written before v39.0.)

**Soft Flags** — model disagreement → INCLUDE in learning (EMA clamped) AND accuracy:

| Check | Signal | Threshold | Soft Score |
|-------|--------|-----------|------------|
| EF Cross-Check | EF predicts higher flow than LF reports | >25% discrepancy | +2 |
| Large Error | Prediction error exceeds reasonable bounds | >50% error | +1 |
| Statistical Outlier (v39.0) | Raw error more than 3σ from the bin's EMA (σ = lifetime σ; bin has ≥10 obs, σ > 0) | z-score > 3 (strict) | +2 |

**Flag determination:** `isHardFlagged = hardScore ≥ 2`, `isSoftFlagged = !isHardFlagged && softScore ≥ 2`.

### 7.3 Learning Protection

**Hard flag (score ≥ 2):**
- Excluded from both learning and accuracy; logged with an anomaly tag for analysis — the LF reading itself is corrupted (v39.0: only the stage-discharge and low-flow/high-stage checks can hard-flag; an observation that is also a statistical outlier keeps its `OUTLIER:z=…` tag in the logged flags but writes no soft counters)
- The pending row is deleted on validation like any other prediction (no per-record `hard_flagged` tier is stored)
- Displayed (v37.12): the Prediction Accuracy (7d) chart renders hard-flagged validations from the
  `validation_failure` log as hollow markers — outside the line paths and the y-axis domain (the flagged
  actual is by definition a suspect reading; out-of-range markers clamp to the plot edge, and only when
  zero clean validations exist in the window do flagged markers alone define the axis), windowed to
  7 days client-side, and never entering the headline average, which remains computed over clean
  validations exactly as before

**Soft flag (score ≥ 2, no hard flag):**
- INCLUDED in learning and accuracy — the model is probably wrong, not the data
- EMA contribution clamped at ±2σ_pre around the bin's EMA once the bin already held ≥10 observations (v39.0: σ and centre are the PRE-observation values, so a single observation moves the EMA by at most 0.6·σ_pre; through v37.x the clamp used post-update σ and was not bounded). No clamp when σ_pre is zero or non-finite
- Running sums (count, sumError, sumErrorSq) use raw values; only EMA uses clamped value
- Logged with a soft-flag tag (no per-record `soft_flagged` tier is stored; the pending row is deleted on validation). v39.0: a learned statistical outlier additionally writes an append-only `soft_outlier_event` row (z, centre, σ_pre, learned value, EMA before/after), increments `softOutlierValidations`, and stamps `outlierZ` on its validation-history entry
- Soft-flagged observations are drawn as solid points on the Prediction Accuracy (7d) chart and enter its y-domain; only hard flags appear as hollow markers and in the Last Flag panel

**Scientific basis:**
- Stage (pressure transducer): unaffected by ice crystals
- ADVM (velocity): biased low by ice scattering
- Edwards Ferry (stage-only): provides independent check unaffected by ADVM interference
- Check 1 (EF discrepancy) alone is equally consistent with model error as with ice — hence soft flag

### 7.4 Trend Validation

If Edwards Ferry trend (rising/falling) disagrees with PoR trend, confidence is reduced. This detects local conditions differing from upstream.

### 7.5 Example Detection

```
Example 1 — HARD flag (ice):
LF reports:  1,120 cfs @ 2.83 ft stage, water temp 1.0 °C (Point of Rocks)
Expected:    ~2,000 cfs (from stage rating curve)
→ hardScore: 2 (stage-discharge 79%) + 2 (low flow @ high stage; ice plausible, 1.0 °C ≤ 5 °C) = 4
→ HARD FLAGGED: Skip learning + accuracy

Example 2 — SOFT flag (model error):
LF reports:  8,500 cfs @ 3.10 ft stage
EF estimate: 11,200 cfs (from 6.20 ft stage)
→ softScore: 2 (EF 32% discrepancy)
→ SOFT FLAGGED: Included in learning (EMA clamped) + accuracy

Example 3 — SOFT flag (statistical outlier, v39.0; 2026-10-12 miss):
Bin 0-3000 / rising: n = 22, σ_pre = 435.56 cfs, EMA = −226.28 cfs (replayed against the bin as snapshotted 2026-11-10)
Raw error:   −4,275 cfs → z = 9.3 (> 3) → softScore +2
→ SOFT FLAGGED: learned as −226.28 − 2×435.56 ≈ −1,097.4 cfs; EMA moves to ≈ −487.6 (a step of ≈ −261.3 = 0.6·σ_pre)
   (had it been admitted through the pre-v39.0 post-stat clamp it would have moved the EMA by about 603 cfs; in fact it was hard-flagged and never learned); lifetime σ then jumps to ≈ 1,004 cfs
```

---

## 8. 48-Hour Forecast

### 8.1 Why a Different Method is Needed

The nowcast estimate looks backward: "What PoR reading from ~5-50 hours ago has arrived at GF now?" For forecasting, at low flow (~1,000 cfs, PoR→GF lag ~50h):
- +6h forecast needs PoR from ~44 hours *ago* (historical, not forecast)
- +48h forecast needs PoR from ~2 hours *ago* (still historical)

The forecast would show flat conditions even when a rise is imminent.

### 8.2 LF-Constrained Approach

Great Falls is between Point of Rocks and Little Falls. If NWS predicts LF will rise, GF must rise first. We exploit this constraint:

1. Get NWS Little Falls forecast (BRKM2)
2. Shift backward by GF→LF travel time (~1.6h at 50,000 cfs, ~6.5h at median flow, up to ~17h at the 1,000-cfs discharge floor). Since v39.26 this is the travel time the card and header show (the estimate's own, with the shorter travel on a rising river, §3.6); through v39.25 the forecast computed its own from the estimate without that reduction. The validation clock (§8.6) still uses the server's travel time from the Little Falls flow, without the reduction, so on a rise the time read and the time scored can differ by up to 30%.

```
GF_forecast(t) ≈ LF_forecast(t + T_GF_LF)
```

### 8.3 Additive Bias Correction

NWS forecasts exhibit systematic bias. We apply an additive correction:

```
offset = observed_LF_now - forecast_LF_at_now
corrected_forecast = raw_forecast + offset
```

**Why additive, not multiplicative:** Preserves the forecast's predicted *change* in flow (physics of the rise). Percentage-based correction would over-correct at high flows and under-correct at low flows because river hydraulics are non-linear.

**Example:**
- Observed LF: 1,020 cfs | Forecast at now: 1,300 cfs → offset: -280 cfs
- NWS predicts 3,400 cfs at +6h → corrected: 3,120 cfs

The offset recalculates every 15 minutes and automatically shrinks as NWS updates their model runs.

### 8.4 Calculation & Display Intervals

- **Calculation:** 6, 12, 18, 24, 30, 36, 42, 48 hours (8 points for smooth interpolation)
- **Display:** 6, 12, 24, 48 hours (shown as forecast cards)

### 8.5 Edwards Ferry and the Forecast

The forecast does not use Edwards Ferry. The forecast values are the Little Falls based forecast alone, shifted by the travel time and corrected by the bias offset (sections 8.2 and 8.3). Through v39.22 the code held a branch that would have blended an Edwards Ferry forecast into the forecast values, with the same flow-dependent weight as the current estimate (§5.4). That branch never ran: Edwards Ferry (01644148) is not in NWS_LIDS, so no Edwards Ferry forecast is ever requested. It was removed in v39.23, after the forecast comparison (TODO D26); no forecast value changed. The current estimate still uses Edwards Ferry (§5.3 and §5.4). (When the Little Falls forecast is missing, the forecast falls back to the Point of Rocks forecast, or to linear extrapolation when neither forecast was received, section 8.7. Through v39.21 the code also used linear extrapolation when only the Point of Rocks forecast was missing, although the Little Falls forecast had arrived; since v39.22 the Little Falls forecast is used whenever it arrives.)

### 8.6 Forecast Validation

Forecast predictions are stored as pending and validated when water arrives at Little Falls — that is, at `targetTime + T_GF_LF`, not at `targetTime`. A forecast for wall-clock *t* predicts flow at **Great Falls** at *t*, and that water reaches the Little Falls gauge only one GF→LF travel time later. **Through v37.15 the validator omitted that term** and scored every forecast against Little Falls at *t*, an error of 1.65 h at 50,000 cfs, ~9 h at 2,800 cfs and up to 16.95 h at the 1,000-cfs discharge floor — at typical summer flows, larger than the +6 h horizon itself. The error vanished under steady flow and concentrated on rising and falling limbs, so the published accuracy looked plausible while being systematically wrong exactly during the events a forecast exists for. Fixed in v37.16. The rare PoR-fallback path (used when the NWS Little Falls series is unavailable) reads PoR at the target hour with no travel offset, so it is already Great-Falls-referenced and is validated at *t*; rows carry a `travelApplied` flag recording which clock they belong on. Since v39.25 the scorer claims each ripe row first (it deletes the row and scores it only if that delete removed it), so a failed delete or two overlapping runs can no longer count one forecast twice; a failed read of a horizon's running totals no longer resets them. Remaining gap: two overlapping runs scoring different rows of one horizon can still lose one count between them (never a double count), and an admin reset of the forecast accuracy racing a run can do the same.

The surviving skill baseline is **persistence** (Little Falls holds its observed flow). The two NWS baselines (raw and bias-corrected) were retired in v37.16: once the model is scored on the Great Falls clock, a same-clock NWS baseline is the model by construction — the bias-corrected baseline is the identical value, and the raw baseline is the model minus the batch-constant bias offset — so the "vs NWS" comparison could not be made informative by any choice of validation time. Their historical counters remain in the metadata rows as an audit trail but no longer accrue. This is worth stating plainly: **the 48-hour forecast has no independent content beyond a time-shift of the bias-corrected NWS Little Falls forecast.** (The forecast does not use Edwards Ferry, section 8.5.) Persistence is therefore the only honest measure of whether it adds value.

### 8.7 Fallback Behavior

The forecast uses the Little Falls forecast whenever it arrives (sections 8.2 and 8.3). When only the Point of Rocks forecast was received, it reads the Point of Rocks forecast at the target hour (section 8.6). When neither was received, the system uses linear extrapolation from recent trends. Through v39.21 the code chose the path by the Point of Rocks forecast alone, so a Little Falls forecast that arrived without a Point of Rocks forecast was not used (fixed in v39.22).

---

## 9. Limitations & Uncertainties

### 9.1 Model Limitations

| Factor | Impact | Notes |
|--------|--------|-------|
| Steady-state assumption | High during floods | Rapid flood waves travel faster than predicted (mitigated by wave celerity adjustment, §3.6) |
| Single flow multiplier | ±10-20% for upstream | Same scaling applied to all reaches, though channel characteristics vary |
| Ungauged tributaries | ~4.9% unmonitored | Local storms in ungauged areas can cause unexpected rises |
| 0.80 travel time correction | Needs validation | Empirical correction based on limited modern data |
| Provisional USGS data | Small, transient | Both the Point of Rocks input and the raw Little Falls validation target come from the USGS instantaneous-values (IV) feed, which is real-time and provisional. Values are frozen at fetch time and never re-read, so a later USGS revision is not reflected; the effect on the learned correction is noise, not systematic bias. |

### 9.2 Great Falls Estimation Uncertainties

| Factor | Impact |
|--------|--------|
| Tributary timing | Monocacy/Goose/Broad Run/Seneca readings are current, not time-shifted to confluence arrival |
| Water withdrawals | Washington Aqueduct (at GF), WSSC (Swain's Lock), and Fairfax Water (Seneca) divert ~400-700 cfs above the falls. Already absorbed by LF-calibrated model; no correction needed. |
| EF dam influence | At <3,000 cfs, dam operations cause ±33% EF bias (mitigated by flow-dependent weighting) |
| Temperature data gaps | When PoR temp unavailable, cold-water model cannot activate |

The learning system corrects for systematic errors over time.

---

## 10. Data Sources & Acknowledgments

This application relies entirely on public data from U.S. government agencies.

### 10.1 Real-Time Streamflow Data
- **Source:** U.S. Geological Survey (USGS) National Water Information System (NWIS)
- **API:** USGS's new continuous-data service (https://api.waterdata.usgs.gov). Since v39.13 the app reads it through our own function `/api/usgs` first (the key stays on the server) and directly without a key second; the hourly job reads it with a key (v39.11). The old service (the Water Services host) is no longer used by the app and is switched off on 2027-02-22
- **Parameters:** Discharge (00060), Gage height (00065), Water temperature (00010)
- **Update frequency:** 15-minute intervals
- **Data status:** Provisional (real-time IV feed). Values are unverified and subject to USGS revision; Potomac Pulse uses the value available at fetch time and does not back-fill later revisions.

### 10.2 River Forecasts
- **Source:** National Weather Service (NWS) / NOAA
- **Service:** National Water Prediction Service (NWPS)
- **API:** https://api.water.noaa.gov/nwps/v1/
- **Forecast point:** BRKM2 (Little Falls / Brookmont)

### 10.3 Historical & Reference Data
- Travel time model: USGS Circular 438 (Searcy & Davis, 1961)
- Validation data: USGS Water-Supply Paper 2257 (Taylor et al., 1985)
- Drainage areas: USGS StreamStats and gauge metadata

### 10.4 Disclaimer
This application is not affiliated with, endorsed by, or connected to the USGS, NWS, NOAA, or any government agency. Data is provided "as-is" from public APIs. For official river information and flood warnings, consult https://water.weather.gov.

---

## 11. References

1. Searcy, J.K. and Davis, L.C., Jr. (1961). "Time of Travel of Water in the Potomac River, Cumberland to Washington." *USGS Circular 438.* U.S. Geological Survey.

2. Taylor, K.R., James, R.W., and Helinsky, B.M. (1985). "Traveltime and Dispersion in the Potomac River, Cumberland, Maryland, to Washington, D.C." *USGS Water-Supply Paper 2257.*

3. Fread, D.L. (1973). "Technique for Implicit Dynamic Routing in Rivers with Tributaries." *Water Resources Research,* 9(4), 918-926.

4. Henderson, F.M. (1966). *Open Channel Flow.* Macmillan.

5. MWCOG (1984). "Potomac River Hydraulic Survey." Metropolitan Washington Council of Governments.

6. ICPRB (2002). "Source Water Assessment for the Potomac River, Chapter 3: Hydrology." Interstate Commission on the Potomac River Basin.

7. USGS (ongoing). National Water Information System: Web Interface. https://waterdata.usgs.gov/nwis

8. NWS (ongoing). National Water Prediction Service. https://water.weather.gov

---

## 12. License & Copyright

© 2026 Gordon Shumway. All rights reserved.

Licensed under **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)**.

You may share and adapt this material for non-commercial purposes with attribution. Full license: https://creativecommons.org/licenses/by-nc/4.0/

---

## 13. Versioning Scheme

Starting with v25.0, Potomac Pulse uses **MAJOR.MINOR** versioning:

- **MAJOR** (v25 → v26): Changes to the core GF estimation logic — model recalibration, new estimation approach, architectural changes that alter outputs for the same inputs.
- **MINOR** (.0 → .1): Bug fixes, UI changes, new features/tabs, documentation updates, display changes — anything that does not alter the core estimation output.

**Current version:** v39.26 | **Last calibration:** v30.0 (Feb 2026) | **Last estimate-structural change:** v37.0 (Jun 2026 — C45: the applied correction is continuous in flow across the low/mid bin boundaries, not a hard step). v37.1 retired the legacy System-1 gauge travel-time learning (display-only); v37.2 fixed cron failure-ping observability (server-only); v37.3 was an internal decomposition; v37.4 replaced the render-path setter-injection scaffolding with an event bus and removed the 4s NWS render gate (client display/timing only); v37.5 parallelized the cold-load learning-data SELECTs (server perf, behavior-neutral); v37.6 added a PIN-gated learning-data backup export, v37.7 a System Diagnostics panel, v37.8 admin audit logging, v37.9 validation-failure logging, v37.10 an offline service worker, v37.11 a mobile sidebar-scroll fix, v37.12 hollow-marker display of hard-flagged validations in the accuracy chart, v37.13 the EF divergence advisory (display-only confidence downgrade + explanatory note during sustained EF-above-model divergence; the v38.0 estimator change failed its pre-registered gate and was NOT implemented), v37.14 divergence-episode logging, and v37.15 the LF-residual advisory (a second display-only honesty signal driven by the model’s own validated LF residual — catches below-EF ungauged-inflow events the EF cross-check cannot see) (all additive/read-only, server-only, client-only, or CSS-only). All leave the GF estimate unchanged. v37.16 corrected the forecast VALIDATION CLOCK — a forecast for wall-clock t predicts flow at Great Falls at t, so it is now scored against Little Falls at t + the GF→LF travel time rather than at t (the behavior §8.6 already specified) — and retired the two NWS skill baselines, which on the model's own clock are the model plus a constant; persistence (observed LF) is now the sole comparison. Metrics/display only. v37.21 gated the low-flow/high-stage hard flag (Check 3) on ice plausibility — water temp ≤ 5 °C, or Nov–Mar UTC when temp is unknown (server-only; estimate unchanged). v39.0 (MAJOR; v38 skipped — the label belongs to the failed estimator gate) made statistical outliers soft flags and moved the soft-flag clamp to pre-observation statistics (bounded at 0.6·σ_pre per observation) — a change to the learning rule and to what the accuracy headline counts, server-only; the estimator, weights and correction application are unchanged.

For the complete version history (v16 through v39.26), see [CHANGELOG.md](CHANGELOG.md).

**v39.26 (2026-12-29, MINOR, client only):** The forecast uses the Great Falls to Little Falls travel time the card and header already show (TODO 24), so the screen carries one such number. Through v39.25 the forecast computed its own, without the shorter travel on a rising river. The forecast values change, mostly on rising water at high flow. The forecast comparison (TODO D26) found no accuracy gain from this change and a cost under 1 point on two scoring clocks that are not neutral (it tested the server's travel time, a close proxy of the one shown); the owner chose it for consistency. When the shown value is missing (the Edwards Ferry-only ice state), the old formula is used. `SERVER_VERSION` stays v39.25.

**v39.25 (2026-12-29, MINOR, server only):** The forecast scorer claims each ripe forecast before it scores it (TODO 26, A3q): it deletes the row first and scores it only if that delete removed it, the pattern the estimate's scorer has used since C12. Through v39.24 the running totals were written first and the row deleted after, so a failed delete let the next run count the same forecast again, and two overlapping runs could both count it. Also fixed: a failed read of a horizon's running totals was treated as "no totals yet" and reset them; now the run skips that forecast instead. A forecast whose scoring fails after the claim is lost, never counted twice. The estimate, the learning and the forecast values are unchanged.

**v39.24 (2026-12-29, MINOR, client only):** A load guard for the service worker update. Right after a deploy, a page served by the outgoing service worker can ask for an app file that the incoming worker has just removed from its cache (it deletes every file of the old version when it takes over) and that the server no longer has, because each deploy replaces the site. The page then stays empty, because the automatic update reload is inside that file. Seen once, on the second load after the v39.23 deploy; this is the most likely sequence, not a replayed one, and how often it happens is unknown. The new `public/boot-guard.js`, the first script on the page, reloads the page when one of the app's own files (`/assets/` on this site) fails to load, at most once in 5 minutes per tab, and only until the page has loaded. It is a separate file because the security policy allows scripts from the site only. Limits: the release that first ships the guard can still hit the race once (an old cached page has no guard); a file that loads but fails is not covered; a missing update-helper file (loaded later by the app) is not seen, and then the page works but misses the automatic update reload. The estimate, the forecast and the server are unchanged.

**v39.23 (2026-12-29, MINOR, client only):** The forecast's Edwards Ferry branch is removed (TODO A3o). It would have blended an Edwards Ferry forecast into the forecast values, but it never ran, because no Edwards Ferry forecast is requested. The never-shown hover text for that blend is removed too. No forecast value changes: on the 764 archived hours of the forecast comparison (TODO D26) the forecasts are identical before and after, and a test shows that even an Edwards Ferry forecast placed in the data now has no effect. The estimate's own Edwards Ferry blend (§5.4) is unchanged.

**v39.22 (2026-12-29, MINOR, client only):** The forecast uses the Little Falls forecast whenever it arrives. Through v39.21 it chose its path by the Point of Rocks forecast alone, so when only the Point of Rocks request failed, the page showed the rough projection, said "No Weather Service forecast" and posted nothing. Now it shows the normal forecast and posts it as a normal row (validated after the travel time). The other cases are unchanged. In the normal case (both forecasts received) the forecasts are identical before and after on the 764 archived hours of the forecast comparison (TODO D26); the case with only the Point of Rocks forecast rests on the tests. A Little Falls series without readable times does not open the path on its own. The estimate is unchanged. Not seen on a real screen: the case cannot be produced on the live site on demand.

**v39.21 (2026-12-29, MINOR, client only, text only):** Technical Appendix sections 8.5 and 8.7 now describe the forecast fallback as the code runs it: the whole Weather Service path needs a Point of Rocks forecast; with one, a missing Little Falls forecast falls back to the Point of Rocks forecast; without one, the forecast uses linear extrapolation even when a Little Falls forecast was received. Through v39.20 the text said linear extrapolation is used only without any Weather Service forecast. Found by the plan audit of the forecast comparison (TODO D26). The estimate, the forecast and the screen are unchanged.

**v39.20 (2026-12-28, MINOR, client only, text only):** A new plain-text summary of the app for AI tools, `public/llms.txt` (served at `/llms.txt`; what the app shows, how the estimate works, why one gauge can mislead, the limits, links), and a correction in Technical Appendix section 4: Edwards Ferry is about 16 river miles above Great Falls (13.6 miles in a straight line by the USGS site coordinates), not "~2-3 miles" as that one sentence said. The estimate, the forecast and the screen are unchanged.

**v39.19 (2026-12-28, MINOR, client only, search title only):** The page title (and the matching link-preview title) is now "Potomac Pulse: Great Falls, Little Falls and Potomac River levels", was "Potomac Pulse: Great Falls and Potomac River flow for paddlers". It adds "Little Falls" and "levels", the words of the two real paddler searches in Search Console ("little falls gauge", "edwards ferry water level"; about 6 impressions in 3 months), on the owner's yes of 2026-12-28. The description, the heading on the page, the estimate and the forecast are unchanged.

**v39.18 (2026-12-11, MINOR, client only, display only):** a clean-up release of 13 small items. The "90% CI" row is no longer shown on the page (section 5.10; the band is still computed and logged). The card label says when its number rests on old readings or on a saved copy. The forecast graph calls past points "(earlier estimate)". In the Edwards Ferry-only state the Point of Rocks row names the gauge that is iced. The gauge list's "Next 24h" cell is empty when a gauge has no 24 h forecast point. Wording corrections in the gauge hover text, the creek banner and How It Works (what lowers the confidence; the travel table runs to Little Falls). This appendix: the Edwards Ferry blend in the forecast never runs (sections 8.5 and 8.6), and the log sections 6.10 and 6.10.1 state what the logs hold. Dead code removed. The estimate, the forecast numbers, the learning and the server are unchanged.

**v39.17 (2026-12-10, MINOR, client only):** the visit counter works again. The page pinned the counter script `count.js`, the provider's "latest" file, to a fingerprint; the file changed on 2026-07-28 and browsers refused it from then on. The page now pins the versioned file `count.v5.js` with its matching fingerprint, and the image rule of the security policy lists the counter's address. The estimate, the forecast and the screen are unchanged.

**v39.16 (2026-11-26, MINOR, server only, logging only):** the limit on the two Weather Service requests of the forecast archive is now 5 s when a full log write still fits after it before the 25 s deadline; with less time, the longest wait that still leaves room for a full log write, but never less than before (2 s, or the time left below 2 s). It was 2 s. In the live check of 2026-11-26, 16 of 90 requests ran into the old limit. The new limit is never shorter than the old one (section 6.10.2). A run in which a request hangs ends up to 3 s later; the success ping and the tick row are not delayed. The estimate, the learning and the scoring are unchanged. `SERVER_VERSION` is v39.16. Not yet checked live (TODO A3s).

**v39.15 (2026-11-24, MINOR, server only, logging only):** the hourly job archives the Weather Service forecast (new row type `nws_fc`, section 6.10.2). After the success ping it asks the Weather Service for its river forecast at Little Falls (`BRKM2`) and Point of Rocks (`PORM2`) and keeps the answer as received, with the issue time, the status of each call and a few numbers from the same tick. One row per tick, kept 730 days. The request starts after the ping and the row is written after the tick row, under one deadline (tick start plus 25 s), in its own try/catch. `NWS_ARCHIVE=off` turns off the request, the write, the extra health flush and the prune. The estimate, the learning and the scoring do not read it. `SERVER_VERSION` is v39.15; `LOG_SCHEMA` stays 3.

**v39.14 (2026-11-24, MINOR, client only, display only):** On the Great Falls card the caption "on the Little Falls gauge scale" is its own line under both numbers, centred in the card (owner's request). Through v39.13 it was the second line of the "ft" label inside the right-hand column, which made that column wider than its number and pushed the cfs number to the left. Wording unchanged; `index.html` only; estimate, learning, server and service worker unchanged; `SERVER_VERSION` stays v39.11.

**v39.13 (2026-11-17, MINOR, client only):** USGS service move, Step 2 push B: the app reads USGS through `/api/usgs`: The browser no longer calls the old USGS service or the two CORS relays. Every USGS request now has two stages: stage 1 is our own function (`/api/usgs?set=main|creeks|ef|temp`, same origin; page timer 8 s for `main`, 7 s for the others), stage 2 is USGS's new service called directly without a key (`api.waterdata.usgs.gov`; `main` is two parallel calls, flow and stage, merged, the older `timeStamp` used; page timers 8 s and 7 s; a 429, any error or a paged answer ends the stage and is not retried); then the localStorage copy, then the UNAVAILABLE state, as before. New `src/data/usgs-source.js` (the helper) and `src/data/usgs-adapter.js` (browser copy of the server adapter: the text between the `// --- BEGIN SHARED ---` and `// --- END SHARED ---` markers is byte-identical in both files, enforced by `test/usgs-adapter-parity.test.mjs`). `fetchUSGS` keeps its body-time classification, `directOld`, `chainSuppressed`, early refetch and data-source rules (a stage 1 answer that is a saved copy still walks on to stage 2); the relay loop and `PROXIES_LIST` are deleted. Service worker (`config/runtime-caching.mjs`): NetworkFirst for `/api/usgs?set=main` (7 s, `pp-data-main`), the other sets 6 s and NWS 4 s (`pp-data`), no route for the direct calls; the test requires function cap + 1.5 s < service worker timeout < page timer for both groups (strict). A `main` answer without at least one Little Falls flow reading and one Point of Rocks flow reading is a failure of the stage in the app and a 502 in the function (never shared, never saved); the small sets are not guarded. `connect-src` lists `https://api.waterdata.usgs.gov` and no longer the old host or the relays. The device-clock tolerance of the saved-copy rule is now about 7.5 minutes (the shared copy can be up to 150 s old). No visible wording changes. Not verified live: the keyless direct stage, the real screen, clients that already have the old version installed. `SERVER_VERSION` stays v39.11. Plan: `analysis/usgs-step2-app-plan-2026-11-17.md`.

**v39.12 (2026-11-17, MINOR, server only):** USGS service move, Step 2 push A: the `/api/usgs` function: a new server function `/api/usgs` exists (push A of Step 2); nothing in the app calls it yet, so the app is unchanged. It serves four named sets (`main`, `creeks`, `ef`, `temp`) of USGS readings from the new service, converted to the old structure, from one shared cache, with the key in the `X-Api-Key` header only. Modern Netlify function format (`netlify/functions/usgs-proxy.mjs`, `config.path` `/api/usgs`, GET only); accepts only a raw query exactly `?set=<name>`; `main` is two upstream calls (flow, stage). Cache numbers live in one object, `CACHE_POLICY` in `netlify/functions/shared/usgs-sets.js` (provisional: 120 s + 30 s grace; the owner may change them within the tested bounds). `USGS_API_KEY_APP` is read before `USGS_API_KEY`. `npm test` also clears `USGS_API_KEY_APP`. `SERVER_VERSION` stays v39.11. Plan: `analysis/usgs-step2-app-plan-2026-11-17.md`.

**v39.11 (2026-11-17, MINOR, server only):** USGS service move, Step 1. The hourly job reads the new USGS service (`api.waterdata.usgs.gov`, key in `X-Api-Key`) when `USGS_API_KEY` is set and `USGS_SOURCE` is not `old`, and the old service otherwise; the app is unchanged in this step. `shared/usgs-adapter.js` converts rows to the old structure (instantaneous rows only, sorted, missing value `-999999`, `ICE`/`EQUIP` as `Ice`/`Eqp`, `P` from `approval_status`), so the parsers are unchanged. Guards: a paged answer, rows with no 00011 statistic, and two series for one gauge and parameter fail the request (duplicates are caught by `time_series_id` when two ids appear and by two readings at one instant; two id-less series whose instants never collide would not be caught); a key that is not printable ASCII is treated as no key. `validation_log` and `bin_snapshot` rows also carry `v: 3` from v39.11 because they share `LOG_SCHEMA`; their fields are unchanged. Main request 5 s plus one 4 s retry, none on 429, no fallback inside a run. `tick_log` schema 3 adds `src`, `att`, `pub` and `aux.unkQ` (logging only). Estimate and learning unchanged. Plan: `analysis/usgs-service-move-plan-2026-11-17.md`.

**v39.10 (2026-11-14, MINOR, client only, display only):** the gauge-list column label "24h Trend" is now "Next 24h" (the explanation text is unchanged); a tap or click anywhere on the "Next 24h" or "Basin" header cell opens or closes that cell's explanation (class `col-info-cell`; the "i" button stays the keyboard control); `fetchNWSForecasts()` no longer requests each gauge's flood stage, so the 17 gauge-status requests per refresh (`api.water.noaa.gov/nwps/v1/gauges/{lid}`) are gone and the forecast requests are unchanged (`data[id].floodCategory` no longer exists; nothing read it). The estimate, the 48 h forecast, the trend arrows and percentages, model files, server and service worker config are unchanged.

**v39.9 (2026-11-14, MINOR, client only, display only):** removals, a header line and column explanations. Removed: the map and the Leaflet library (the map button, the map, the two outline files, the tile hosts in the Content-Security-Policy), the Toby Woby footer sentence and its hover egg, the "11,560 sq mi" line under Little Falls, the "vs persistence" row of the forecast accuracy line, and the second About line (it now reads "Built by Gordon Shumway."). Removing the map also removes the flood-category rings on the map markers, which were the only flood-stage sign anywhere on the page. The server still scores persistence, although the row is no longer shown. Added: a "Great Falls to Little Falls" line under the Point of Rocks line in the header (the model's own Great Falls to Little Falls travel time, the same number as the inputs panel row, shown as whole hours; "--" when there is no estimate); an "i" button beside "24h Trend" and "Basin" in the gauge list that shows a one-line explanation (tap, click or keyboard; Escape or a tap elsewhere closes it); on phones the gauge list columns are 8px 1fr 82px 50px 42px 38px so the labels and icons fit; the footer name "Gordon Shumway" is now a link to the American Whitewater home page. Estimate, model, server and `period=P7D` unchanged.

**v39.8 (2026-11-12, MINOR, client only, display only):** clean screen. Plain labels ("Edwards Ferry" instead of "EF", "Point of Rocks to Little Falls" instead of "PoR to LF", "Flow band", "Display cap (120% of Little Falls)"); one notice box (`#gf-notice`, pure logic in `src/ui/estimate-notice.js`) replaces the cap note and the two advisory boxes, with lines in the order cap, Edwards Ferry, Little Falls and one shared closing sentence that appears only when an advisory is on; forecast cards show rounded flow (`src/ui/forecast-format.js`: flow to 10 cfs below 1,000, 50 cfs below 5,000, 100 cfs from 5,000 cfs up; the stage stays at two decimals so it cannot contradict the arrow) with one source line under the cards, while the stored and posted forecast values stay exact; never-shown page elements and the creeks "Last ran" line are removed. When a note shows, the confidence notches, the estimate, the cap, the learning and the server (`SERVER_VERSION` v39.6) are unchanged. Described in sections 5.6 and 5.9.

**v39.7 (2026-11-12, MINOR, client only):** startup and refresh. Startup no longer waits for the learning call: the corrections load and the river data fetch start together, and the Great Falls card shows "..." until both have settled. The learning call has a 10 second deadline that covers headers and body (a timer races the request, so a stalled body also ends); after a timeout or failure the card is computed with the last good corrections, or with empty corrections on a first load, which is the failure behaviour of earlier versions reached by a new route. A tap on the refresh button or Try again, a wake refresh, or the next 15 minute cycle loads the corrections again. Refresh on wake: when the tab becomes visible, a page is restored from the back-forward cache, or the network comes back, the page fetches if the readings are at least 10 minutes old by the server's own response time (`requestDT`; the fetch time counts only for a live answer), with at least 60 seconds between attempts. A server time up to 5 minutes in the future is treated as clock skew (age 0). If a fetch is already running, the event is remembered and checked once when that fetch ends. If the radio is not up yet after a wake, this can add up to three from the wake itself; a later online event or the timer can add one each, at most once a minute. Unavailable state: once a fetch has finished, if Edwards Ferry or USGS data did not load, or Little Falls or Point of Rocks readings are missing, the card shows UNAVAILABLE, one reason line and a Try again button. A computed estimate is never replaced. Ice conditions keep their own message. The map outline files load on the first map open. Not changed: the estimate, the model files, the server (`SERVER_VERSION` stays v39.6), the service worker config, `period=P7D` (a shorter period would change the ice lookback, which reads up to 7 days of a series), the NWS calls and the cache write. Plan and audit: `analysis/startup-refresh-plan-2026-11-12.md`.

**v39.6 (2026-11-10, MINOR, server only):** the audit log gains the Difficult Run reading (TODO A5) and the fresh-load confidence label and 90 percent band (TODO A8). Logging only: the estimate, the learning and the truth (Little Falls) are unchanged. Described in section 6.10.1.

**v39.5 (2026-11-10, MINOR, client only):** search basics. Added robots.txt, sitemap.xml, a canonical link, absolute Open Graph URLs and a descriptive page title. The version moved from the title to a `app-version` meta tag and the page footer. The estimate, the server and the learning are unchanged.

**v39.4 (2026-11-10, MINOR, client only):** creek level bands (TODO A9). The Creeks tab shows each creek's flow as a multiple of its minimum runnable flow, truncated to one decimal: green from 1x to under 2x, amber from 2x to under 5x, red from 5x. From 2x up the card states that Potomac Pulse has no high-water level for the creek and cannot say whether the flow is too high; the cuts are conventions. The banner and tab dot take the colour of the highest band. A reading more than 2 h old shows a grey old-reading state that keeps the old level as history ("Old reading: 3 h ago it was 1600 cfs, 8.0x the 200 cfs minimum. The current level is unknown."). When no creek has a current reading at or above its minimum and some are old or without data, the banner says the levels are unknown rather than "Nothing running". Creeks are rain-dependent runs that are NOT used in the Great Falls estimate. How It Works and this appendix were corrected where the October 2026 flood contradicted them (the hourly-check and learning statements in section 6.7). The estimate, the server and the learning are unchanged.

**v39.3 (2026-11-10, MINOR, client only):** cap indicator (TODO A4a). The Great Falls card says when the 120% cap is holding the number down, and the inputs panel gains a "120% ceiling" row. The estimate, the cap, the learning and the server are unchanged. See section 5.6.

**v39.2 (2026-11-10, MINOR, server only):** audit logging for the hourly cron (TODO A3). Four append-only log types in the existing table; the estimate and the learning are unchanged. Full description in section 6.10.

**v39.1 (2026-11-10, MINOR, client only):** live river data is network-first in the service worker, and the "last update" label shows the age of the readings instead of the time of the fetch. The label uses the older of the Little Falls and Point of Rocks reading times, because the Great Falls estimate needs both. This is a deliberate deviation from "newest observation of any gauge". Edwards Ferry freshness is not in the label (known gap). Estimation is unchanged. Post-review: an old direct USGS payload (readings 120 min or older, for example a service worker fallback served as a normal 200) no longer ends the fetch chain; both CORS proxies are tried and the payload with the newest reading is kept. The live-but-old label suffix reads `, no newer data received`. The label is not redrawn while a fetch is in flight. Amendment (body time): the page reads the time the USGS server generated the response (`requestDT` in `value.queryInfo.note`). With old readings, a body at most 10 minutes old is a live answer (the gauges are behind): no proxy calls, no early refetch. An older body is a saved copy: the proxies are tried, the newest reading is kept, and the label says `Saved copy`. With no body time, or with a saved copy, the proxy chain and early refetch run at most once per 60 minutes per reading time (about 8.7 MB per run: two proxy downloads and one early main call). On equal readings the payload with the newer body time wins. A gauge outage therefore costs no extra downloads when the direct call answers in time and the device clock is within 10 minutes of USGS time. A clock more than 10 minutes fast makes live bodies look like saved copies (label `Saved copy`, one chain per hour); a clock more than 5 minutes slow gives no body time (one chain per hour). Fresh readings behave as before.

---

*Generated by Potomac Pulse v39.26 - the forecast uses the Great Falls to Little Falls travel time the card shows. Previous: v39.25 - the forecast scorer claims each forecast before it counts it (no double counts; a failed read no longer resets the totals). Previous: v39.24 - a load guard reloads the page once if an app file fails to load right after a deploy. Previous: v39.23 - the forecast's Edwards Ferry branch, which never ran, is removed (no forecast value changes). Previous: v39.22 - the Little Falls forecast is used whenever it arrives, also when the Point of Rocks forecast is missing (a rare case; the estimate is unchanged). Previous: v39.21 - the forecast fallback described correctly in Technical Appendix sections 8.5 and 8.7 (text only). Previous: v39.20 - llms.txt added and the Edwards Ferry distance in section 4 corrected (text only; the estimate and the forecast are unchanged). Previous: v39.19 - the page title names Great Falls, Little Falls and Potomac River levels (search title only; the estimate and the forecast are unchanged). Previous: v39.18 - clean-up release: 13 small display and wording items, the "90% CI" row no longer shown, the card label says when its number rests on old readings or a saved copy (MINOR, client-only, display-only, estimation unchanged). Previous: v39.17 - the visit counter works again: a versioned counter script with its matching fingerprint, and the image rule lists the counter's address (MINOR, client-only, estimation unchanged). Previous: v39.16 - the limit on the Weather Service requests of the forecast archive is 5 s when a full log write still fits after it before the 25 s deadline; with less time, the longest wait that still leaves room for a full log write, but never less than before (2 s, or the time left below 2 s) (MINOR, server-only, logging-only, estimation unchanged). Previous: v39.15 - the hourly job archives the Weather Service forecast in a new log row type, `nws_fc` (MINOR, server-only, logging-only, estimation unchanged). Previous: v39.14 - the caption "on the Little Falls gauge scale" on the Great Falls card is its own centred line under both numbers (MINOR, client-only, display-only, estimation unchanged). Previous: v39.13 - the app reads USGS through our own function `/api/usgs`, then USGS's new service directly, then its saved copy; the old service and the CORS relays are gone from the app (MINOR, client-only, estimation unchanged). Previous: v39.12 - a new server function `/api/usgs` exists and nothing in the app calls it yet; the app is unchanged (MINOR, server-only, estimation unchanged). Previous: v39.11 - the hourly job reads USGS's new data service when a key is set, the old one otherwise (MINOR, server-only, logging added, estimation unchanged; the app is unchanged in this step). Previous: v39.10 - gauge list label "Next 24h", the whole header cell opens its explanation, and the per-gauge flood-stage requests are removed (MINOR, client-only, display-only, estimation unchanged). Previous: v39.9 - removals (map, Toby egg, sq mi line, "vs persistence" row), a Great Falls to Little Falls header line and column explanations (MINOR, client-only, display-only, estimation unchanged). Previous: v39.8 - clean screen: plain labels, one notice box, rounded forecast flow with one source line, never-shown elements and the creeks "Last ran" line removed (MINOR, client-only, display-only, estimation unchanged). Previous: v39.7 - startup and refresh: no wait on the learning call, refresh on wake, map outlines on first open, an unavailable state with Try again (MINOR, client-only, estimation unchanged). Previous: v39.6 - Difficult Run and the fresh-load confidence label are logged (MINOR, server-only, logging only, estimation unchanged). Previous: v39.5 - search basics (robots.txt, sitemap, canonical link, title; MINOR, client-only, estimation unchanged). Previous: v39.4 - creek level bands and How It Works corrections (MINOR, client-only, display-only, estimation unchanged). Previous: v39.3 - cap indicator (the card says when the 120% cap binds; MINOR, client-only, display-only, estimation unchanged). Previous: v39.2 - audit logging for the hourly cron (tick, validation, snapshot and health rows; MINOR, server-only, estimation unchanged). Previous: v39.1 - river data is network-first in the service worker and the last-update label shows reading age, not fetch time (MINOR, client only). Previous: v39.0 — statistical outliers (Check 5, z > 3) are soft flags: learned through a ±2σ clamp computed from pre-observation bin statistics (≤ 0.6·σ_pre per observation) and counted in accuracy (MAJOR, server-only). Previous: v37.21 — Check 3 (low flow + high stage) requires ice plausibility (water temp ≤ 5 °C, or Nov–Mar UTC when temp unknown; MINOR, server-only). Previous: v37.16 — forecast validation clock + NWS baselines retired (MINOR, metrics/display only; the GF estimate and EMA learning are untouched): a forecast for wall-clock t predicts flow at GREAT FALLS at t, but the validator compared it against Little Falls at t, omitting the GF→LF travel time — 1.65h at 50,000 cfs, ~9h at 2,800 cfs, up to 16.95h at the 1,000-cfs floor, i.e. larger than the +6h horizon itself at typical summer flows. This is the behavior CLAUDE.md and §8.6 already documented ("validated when water arrives at LF"); the code simply did not implement it. Forecasts are now scored at targetTime + travel (PoR-fallback rows, which carry no offset by construction, stay at targetTime via a new travelApplied flag); the stale sweep widens 72h→90h so a +48h forecast at the discharge floor cannot be deleted before it ripens; the fetch cap rises 100→300 so a long-horizon backlog is far less likely to crowd out due rows, and rows are processed in ripeness rather than insertion order (that sort runs after the fetch, so it does not change which rows arrive — it makes a tick that dies part-way have done the due work); a corrupt targetTime is now cleaned instead of scoring garbage. The two NWS baselines were RETIRED: on the model's own clock the bias-corrected baseline is the identical value and the raw baseline is the model minus a batch constant, so the "vs NWS" delta could not be made informative — persistence (observed LF) is the one external reference that survives and is now the displayed skill comparison. Existing NWS counters are frozen as an audit trail. Accumulated forecast accuracy accrued under the old comparison and needs a reset to be interpretable. Plan + 18-finding independent audit: analysis/forecast-validation-timing-fix-plan-2026-08-28.md. 744→757 tests. Recent: v37.15 — LF-residual advisory (MINOR, display-only): a second honesty banner driven by the model’s own validated LF residual — a validated pair ≤ −15% latches, > −7.5% clears, 12h signal staleness (decision-gated on the frozen v38 backtest, blind Python/R dual-verified: banner-up hours ~6× worse median error, ~21× the big-miss rate, ~4.9% duty; inherently reactive — the first miss of each episode is unflagged); catches below-EF ungauged-inflow events the EF divergence advisory is structurally blind to (2026-07-22: −21% miss at D̄ 1.15); state row + append-only episode rows + validation stamps; second amber banner + one more confidence notch (stacking intended). Nothing feeds the estimate, weights, or learning. Recent: v37.14 divergence-episode logging + advisory copy trim (MINOR, server-only + copy): each completed advisory firing is now recorded as an append-only `ef_divergence_episode` row (start/end, cycles, peak/mean D̄, LF range, per-cycle trail capped at 336 entries) so duty cycle and flow-regime concentration are durably documented with actual numbers; the displayed advisory copy drops the history-stats sentence (the evidence remains in §5.9). Recent: v37.13 EF divergence advisory (MINOR, display-only): when the Edwards Ferry cross-check has read well above the model's upstream inputs for a sustained 5h window (D̄≥1.20, fail-closed detector on the hourly cron, cold-water-ineligible), the GF card downgrades its displayed confidence one notch and explains why — replayed history shows such hours are ~2.4× less accurate with ~3× the >25%-miss rate, mostly under-reads. The v38.0 estimator change this descends from FAILED its pre-registered gate and was not implemented; nothing here feeds the estimate, the weights, or learning. Recent: v37.12 hard-flagged validations shown in the accuracy chart (MINOR, client display, additive): the Prediction Accuracy (7d) chart merges the append-only `validation_failure` log (v37.9) into its timeline as hollow markers — excluded from the line paths, the y-domain, and the headline average (which stays byte-identical over clean validations) — so anomalous events (e.g. local-runoff misses) are visible instead of appearing as silent gaps; pure client change via a new tested `src/ui/validation-merge.js` helper. No model/learning/accuracy-metric/estimate change. Recent: v37.11 mobile sidebar scrolling (Tier 4 #20) (MINOR, CSS-only): `#app` uses `100dvh` (with a `100vh` fallback) so it fills the visual viewport, and on mobile the sidebar is a single scroll container with sticky tabs — removing the nested double-scroll. No model/learning/estimate change. Recent: v37.10 service worker / offline cache (Tier 4 #19) (MINOR, client, additive): an offline service worker (`vite-plugin-pwa` / Workbox `generateSW`, `autoUpdate`) precaches the app shell + runtime-caches (stale-while-revalidate) the `sync-learning` GETs and USGS/NWS data, so a returning user can open the app offline with last-known state; `skipWaiting`+`clientsClaim`+`cleanupOutdatedCaches` fully bust the precache per deploy (no stale code). No model/learning/accuracy/estimate change. Recent: v37.9 log validation failures (Tier 4 #18) (MINOR, server-only, additive): hard-flagged validations (excluded from both learning and accuracy) are written to an append-only `validation_failure` observation row via a non-fatal `insertObs`, surfaced by a GET `validation-failures` endpoint. v37.8 admin audit logging (MINOR, additive): the 3 PIN-gated reset actions now append to an `audit_log` observation type via a non-fatal `logAdminAction` helper; a GET `audit-log` endpoint + a "🧾 Recent Admin Actions" list in the Learning tab surface them. v37.7 admin monitoring diagnostics (MINOR, additive display, read-only): a "🔧 System Diagnostics" panel surfaces previously-captured-but-unshown metrics already loaded in `gfLearningData` — throughput, stage error, bin-write health, last-flag recency + reason, EF regression R². v37.6 admin learning-data backup export (MINOR, additive, read-only): a PIN-gated "Download Backup (JSON)" button fetches the live GF learning state + forecast accuracy and downloads it as a timestamped JSON. v37.5 parallelized `loadGFLearningData`'s 5 independent SELECTs via `Promise.all` (MINOR, server-only perf, behavior-neutral; ~100–400ms off cold load). v37.4 render-path event-bus refactor (MINOR, client display/timing; no estimate-output change): replaced the setter-injection lazy-callback scaffolding + manually-scattered re-render triggers with a synchronous pub/sub bus (`src/state/event-bus.js`, producers emit / UI subscribes once in `init.js`) and removed the 4s NWS render gate (the page paints immediately on USGS+EF data; trends/forecast re-render on an `nws:arrived` event when NWS lands). Render functions unchanged; estimate math untouched (parity/characterization green). Recent: v37.3 Phase 2 internal decomposition (extracted `computeGFEstimate()` + server-only `shared/observations.js`); v37.2 fixed cron `/fail`-ping observability; v37.1 retired the legacy System-1 gauge travel-time learning (display-only). Full version history: [CHANGELOG.md](CHANGELOG.md).*
