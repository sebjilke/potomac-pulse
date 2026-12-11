# Index of the studies and plans in `analysis/`

Written 2026-12-10 on the owner's word ("Overview doc only"; TODO C13). It lists every study, plan and audit in this folder with its question, its outcome and the files to open first. **No file was moved or renamed for it**, so every path in other documents still holds.

## How to use it

- **Looking for a decision or a verdict:** use the table below, then open the document under "read first".
- **Looking for what is still open:** that is `TODO.md` at the top of the repository, not this file. The status words here are those of 2026-12-10.
- **Looking for what a file belongs to:** the appendix lists every loose data and code file in this folder with the documents that name it.
- **How the app works today:** `CLAUDE.md` (rules and every version's description), `README.md`, `src/assets/tech-appendix.md` (the technical appendix shown in the app) and `src/assets/CHANGELOG.md`.
- **Keeping it true:** run `python3 -I analysis/check_index.py` after adding a study. It fails when a top-level entry of this folder is not named here or a path named here does not exist.

## How it was made, and how far to trust it

- Six readers went through the documents (the top of each and its verdict sections, not every line) and wrote one entry per piece of work. Their entries are kept as they wrote them; three double entries were merged.
- A fresh checker compared a sample of entries with their sources; its report and what was changed are in `analysis/INDEX_CHECK.md`.
- "Not established" under an entry is the reader's own note of what it could not find. An outcome quoted in double quotes is the document's own wording.
- Data files were not opened for this index. Some folders hold raw pulls that are kept unopened on purpose; the entries say so.

## All pieces of work at a glance

**November and December 2026**

| When | Piece of work | Status | Read first |
|---|---|---|---|
| 2026-12-10 | [Read-only check sweep of the rows marked "a check is still missing"](#read-only-check-sweep-of-the-rows-marked-a-check-is-still-missing) | done 2026-12-10 (TODO D35) | `analysis/check_sweep_2026-12-10/REPORT.md` |
| 2026-12-10 | [Clean-up release v39.18: 13 small display and wording items](#clean-up-release-v3918-13-small-display-and-wording-items) | shipped v39.18 (TODO C14) | `analysis/v39.18-cleanup-plan-2026-12-10.md (its Part 3 is the specification)` |
| 2026-11-30 | [Opening the sealed rise of 28 to 29 November](#opening-the-sealed-rise-of-28-to-29-november) | done (opened 2026-12-01; related D31, D34 closed for now) | `analysis/sealed_rise_2026-11-30/REPORT.md` |
| 2026-11-28 | [The 120% cap: options and evidence sheet](#the-120-cap-options-and-evidence-sheet) | closed (D32) | `analysis/cap_options_2026-11-28/EVIDENCE.md` |
| 2026-11-28 | [Fresh look at whether the cap makes sense](#fresh-look-at-whether-the-cap-makes-sense) | closed (D33; work continued under D31) | `analysis/cap_first_principles_2026-11-28/MEMO.md` |
| 2026-11-28 | [The Little Falls rule, the cap, and a cap that also reads Edwards Ferry](#the-little-falls-rule-the-cap-and-a-cap-that-also-reads-edwards-ferry) | done (D31; D32 answered by it) | `analysis/lf_rule_study_2026-11-28/REPORT.md` |
| 2026-11-28 | [What changed in November: versions, USGS data, learning](#what-changed-in-november-versions-usgs-data-learning) | done (D30) | `analysis/version_review_2026-11-28/REPORT.md` |
| 2026-11-27 | [Where the first look at the app's clock came from](#where-the-first-look-at-the-apps-clock-came-from) | done (D28; superseded by clock_study) | `analysis/clock_first_look_2026-11-27/README.md` |
| 2026-11-27 | [How long water takes from Great Falls to Little Falls](#how-long-water-takes-from-great-falls-to-little-falls) | done (D28) | `analysis/clock_study_2026-11-27/REPORT.md` |
| 2026-11-27 | [What the measured clock would change in the app (replay)](#what-the-measured-clock-would-change-in-the-app-replay) | closed (D28 step 2) | `analysis/clock_build_2026-11-27/CLOSEOUT.md` |
| 2026-11-27 | [Creek-fed rises: how much Little Falls water never passed Great Falls](#creek-fed-rises-how-much-little-falls-water-never-passed-great-falls) | done (D29) | `analysis/creek_look_2026-11-27/REPORT.md` |
| 2026-11-26 | [Does the 120% cap hold up? Cap study with ten looser rules](#does-the-120-cap-hold-up-cap-study-with-ten-looser-rules) | done (D27) | `analysis/cap_study_2026-11-26/REPORT.md` |
| 2026-11-26 | [Is there a longer river forecast source than the one the app uses?](#is-there-a-longer-river-forecast-source-than-the-one-the-app-uses) | closed 2026-12-03. TODO A3r (row stays open for the measurement in the D26 comparison, not before about 2026-12-22, owner's call). | `analysis/forecast_source_check_2026-11-26/SUMMARY.md` |
| 2026-11-26 | [Forecast archive: raise the request time limit to 5 seconds](#forecast-archive-raise-the-request-time-limit-to-5-seconds) | shipped v39.16 (TODO A3s, closed 2026-12-10 after the check sweep) | `analysis/forecast-archive-limit-plan-2026-11-26.md` |
| 2026-11-25 | [Does correcting rise onsets more gradually lower the error? (onset study)](#does-correcting-rise-onsets-more-gradually-lower-the-error-onset-study) | closed by the owner's decision 2026-11-26; one later check of the mix on the app's own log before about 2027-05-20. TODO D20. | `analysis/onset_correction_2026-11-25/REPORT.md` |
| 2026-11-24 | [Can water measured upstream improve the 48 h forecast? (Stage 1)](#can-water-measured-upstream-improve-the-48-h-forecast-stage-1) | done for Stage 1; Stage 2 not recommended now; the forecast archive (separate plan) was built as v39.15 (TODO A3f). TODO D26. | `analysis/forecast_from_measured_water_2026-11-24/REPORT.md` |
| 2026-11-24 | [Forecast archive: store the Weather Service forecast hourly](#forecast-archive-store-the-weather-service-forecast-hourly) | shipped v39.15 (Part A of TODO A3f); Part B-lite open | `analysis/forecast-archive-plan-2026-11-24.md` |
| 2026-11-22 | [Why did the error jump from about 7% to about 15%? (Point of Rocks revision and daily wave)](#why-did-the-error-jump-from-about-7-to-about-15-point-of-rocks-revision-and-daily-wave) | done; unknowns open (size of correction above 3,000 cfs, 30 or 54 hour wave travel, wave season ends about 15 Dec, USGS may revise again). TODO D24; remedies D25. | `analysis/por_revision_and_wave_2026-11-22/REPORT.md` |
| 2026-11-17 | [Does a fresher Point of Rocks reading improve the estimate? (job timing)](#does-a-fresher-point-of-rocks-reading-improve-the-estimate-job-timing) | closed 2026-11-19. TODO D19; D21 (band re-derivation) parked to spring 2027 with A8 (owner, 2026-12-10). | `analysis/replay_lag_2026-11-17/replay_lag_FINAL.md` |
| 2026-11-17 | [USGS service move, Step 1: hourly job reads the new service](#usgs-service-move-step-1-hourly-job-reads-the-new-service) | shipped v39.11 (D6 closed, D10 closed; D1 to D3 open follow-ups) | `analysis/usgs-service-move-plan-2026-11-17.md` |
| 2026-11-17 | [USGS service move, Step 2: app reads USGS through /api/usgs](#usgs-service-move-step-2-app-reads-usgs-through-apiusgs) | shipped v39.12 and v39.13 (TODO D5 closed 2026-12-10 after the check sweep; A1f closed) | `analysis/usgs-step2-app-plan-2026-11-17.md` |
| 2026-11-17 | [USGS service move, Step 3: run the hourly job after USGS publishes](#usgs-service-move-step-3-run-the-hourly-job-after-usgs-publishes) | closed, not shipped, job stays at minute :00 (follow-ups D19 to D21) | `analysis/usgs-step3-job-timing-plan-2026-11-17.md` |
| 2026-11-14 | [v39.9 removals: map, Leaflet, footer jokes, "vs persistence"](#v399-removals-map-leaflet-footer-jokes-vs-persistence) | shipped v39.9 (TODO C3 and C6 touched by it) | `analysis/v39.9-removals-plan-2026-11-14.md` |
| 2026-11-14 | [v39.10 gauge list: "Next 24h" label, tap target, drop flood-stage requests](#v3910-gauge-list-next-24h-label-tap-target-drop-flood-stage-requests) | shipped v39.10 (TODO C7 for the dead export, C6 phone check) | `analysis/v39.10-gauge-list-plan-2026-11-14.md` |
| 2026-11-12 | [Clean screen: plain labels and one notice box](#clean-screen-plain-labels-and-one-notice-box) | shipped v39.8 | `analysis/clean-screen-plan-2026-11-12.md` |
| 2026-11-12 | [v39.7 startup and refresh: no endless "Loading", refresh on wake](#v397-startup-and-refresh-no-endless-loading-refresh-on-wake) | shipped v39.7 (follow-ups S1 to S5) | `analysis/startup-refresh-plan-2026-11-12.md` |
| 2026-11-11 | [Does faster hourly learning help the estimate early in big rises? (A6)](#does-faster-hourly-learning-help-the-estimate-early-in-big-rises-a6) | closed 2026-11-12, gate failed. TODO A6. | `analysis/multipending-responsiveness-verdict-2026-11-12.md` |
| 2026-11-11 | [Customer-experience review of the site](#customer-experience-review-of-the-site) | partly shipped (v39.7, v39.8); F3 (TODO S4) shipped in v39.18 (2026-12-11) | `analysis/cx-review-2026-11-11.md` |
| 2026-11-10 | [Who is writing orphan rise_event rows into the database? (A10)](#who-is-writing-orphan-riseevent-rows-into-the-database-a10) | done, follow-ups open (table-level grants for anon; whether net.http_get is reachable). TODO A10 and A3g. | `analysis/orphan-writer-2026-11-10/verdict.md` |
| 2026-11-10 | [Post-mortem of the October 2026 flood, through the whole app](#post-mortem-of-the-october-2026-flood-through-the-whole-app) | done; follow-up items tracked in TODO A1 to A12 (most closed; A5 and A8 parked to spring 2027 by the owner on 2026-12-10) | `analysis/pulse-audit-2026-10/REPORT.md` |
| 2026-11-10 | [Rising-limb travel lookup and Point of Rocks change correction (A7 backtest)](#rising-limb-travel-lookup-and-point-of-rocks-change-correction-a7-backtest) | closed 2026-11-11, gate failed. TODO A7. | `analysis/rising-limb-travel-verdict-2026-11-11.md` |
| 2026-11-10 | [Audit logging for the hourly job (tick, validation, bin rows)](#audit-logging-for-the-hourly-job-tick-validation-bin-rows) | shipped v39.2 (TODO A3, closed 2026-12-10 after the check sweep; the first real delete of old rows, A3c, and three rare outcomes, A3d, are still unseen) | `analysis/prediction-logging-plan-2026-11-10.md` |
| 2026-11-10 | [How the 120% cap works, and what it did in October](#how-the-120-cap-works-and-what-it-did-in-october) | closed (A4b); the display half shipped as v39.3 (see cap indicator) | `analysis/cap-mechanism-map-2026-11-10.md` |
| 2026-11-10 | [Show when the 120% cap holds the number down](#show-when-the-120-cap-holds-the-number-down) | shipped v39.3 (TODO A4a) | `analysis/cap-indicator-plan-2026-11-10.md` |
| 2026-11-10 | [Creek level bands and How It Works corrections](#creek-level-bands-and-how-it-works-corrections) | shipped v39.4 (TODO A9) | `analysis/creeks-highwater-and-howitworks-plan-2026-11-10.md` |
| 2026-11-10 | [Decision brief for audit items A5 to A8](#decision-brief-for-audit-items-a5-to-a8) | superseded by the per-item outcomes: A5 logging v39.6, backtest parked to spring 2027; A6 gate failed; A7 gate failed; A8 logging v39.6, "90% CI" row removed in v39.18, rebuild parked to spring 2027 (owner, 2026-12-10) | `analysis/decision-brief-A5-A8-2026-11-10.md` |
| 2026-11-10 | [Search basics: robots.txt, sitemap, title and meta tags](#search-basics-robotstxt-sitemap-title-and-meta-tags) | shipped v39.5 (owner-side steps such as Search Console are left to the owner; whether done is not recorded) | `analysis/seo-basics-2026-11-10.md` |
| 2026-11-10 | [Stale-cache fix: network-first river data, honest "Updated" label](#stale-cache-fix-network-first-river-data-honest-updated-label) | shipped v39.1 (A1; follow-ups listed in TODO under "Follow-ups from A1") | `analysis/stale-cache-fix-plan-2026-11-10.md` |
| 2026-11-10 | [Log Difficult Run, confidence label and 90% band](#log-difficult-run-confidence-label-and-90-band) | shipped v39.6 (A5, A8) | `analysis/truth-and-confidence-logging-plan-2026-11-10.md` |
| 2026-11-09 | [Check 3 ice gate (v37.21) and Check 5 rework plan](#check-3-ice-gate-v3721-and-check-5-rework-plan) | shipped v37.21; v37.22 superseded by v39.0 | `analysis/anomaly-gate-rework-plan-2026-11-09.md` |
| 2026-11-09 | [Check 5 outliers become soft flags (v39.0, option A1)](#check-5-outliers-become-soft-flags-v390-option-a1) | shipped v39.0 | `analysis/outlier-always-soft-plan-2026-11-09.md` |

**June to October 2026**

| When | Piece of work | Status | Read first |
|---|---|---|---|
| 2026-08-28 | [Forecast validation timing bug and its fix (v37.16)](#forecast-validation-timing-bug-and-its-fix-v3716) | shipped v37.16 | `analysis/forecast-validation-timing-fix-plan-2026-08-28.md` |
| 2026-08-28 | [Little Falls ground-truth bias (C32): what the app really estimates](#little-falls-ground-truth-bias-c32-what-the-app-really-estimates) | closed | `analysis/lf-ground-truth-bias-scoping-2026-08-28.md` |
| 2026-07-23 | [Little Falls residual advisory banner](#little-falls-residual-advisory-banner) | shipped v37.15 | `analysis/lf-residual-advisory-plan-2026-07-23.md` |
| 2026-07-20 | [EF divergence advisory (display warning after the gate failed)](#ef-divergence-advisory-display-warning-after-the-gate-failed) | shipped v37.13 | `analysis/ef-divergence-advisory-plan-2026-07-20.md` |
| 2026-07-20 | [Version 38 gate: Edwards Ferry divergence estimator](#version-38-gate-edwards-ferry-divergence-estimator) | gate failed | `analysis/v38_gate_verdict_2026-07-20.md` |
| 2026-06-23 | [Service worker for offline use](#service-worker-for-offline-use) | shipped v37.10 | `analysis/service-worker-offline-plan-2026-06-23.md` |
| 2026-06-22 | [Log hard-flagged validation failures](#log-hard-flagged-validation-failures) | shipped v37.9 | `analysis/validation-failure-logging-plan-2026-06-22.md` |
| 2026-06-21 | [Admin audit log for PIN-gated resets](#admin-audit-log-for-pin-gated-resets) | shipped v37.8 | `analysis/audit-logging-plan-2026-06-21.md` |
| 2026-06-19 | [Multi-pending versus single-pending learning backtest](#multi-pending-versus-single-pending-learning-backtest) | rejected | `analysis/multipending-learning-findings-2026-06-19.md` |
| 2026-06-19 | [Phase 4 render path: event bus](#phase-4-render-path-event-bus) | shipped v37.4 | `analysis/phase4-render-path-plan-2026-06-19.md` |
| 2026-06-19 | [Parallelize the learning-data database reads](#parallelize-the-learning-data-database-reads) | shipped v37.5 | `analysis/sync-learning-parallel-selects-plan-2026-06-19.md` |
| 2026-06-18 | [Server travel-time parity with the client (C8 and C16)](#server-travel-time-parity-with-the-client-c8-and-c16) | shipped v36.4 | `analysis/c8-c16-parity-fix-plan-2026-06-18.md` |
| 2026-06-18 | [Fire the failure ping when the USGS fetch comes back empty](#fire-the-failure-ping-when-the-usgs-fetch-comes-back-empty) | shipped v37.2 | `analysis/cron-failping-fix-2026-06-18.md` |
| 2026-06-18 | [Low-flow flow-state floor fix: tested and rejected](#low-flow-flow-state-floor-fix-tested-and-rejected) | rejected | `analysis/flow-state-floor-gate-findings-2026-06-18.md` |
| 2026-06-18 | [Phase 2 internal decomposition (behavior-neutral refactor)](#phase-2-internal-decomposition-behavior-neutral-refactor) | shipped v37.3 | `analysis/phase2-decomposition-plan-2026-06-18.md` |
| 2026-06-18 | [Retire the old gauge travel-time learning (System 1)](#retire-the-old-gauge-travel-time-learning-system-1) | shipped v37.1 | `analysis/system1-retirement-plan-2026-06-18.md` |
| 2026-06-17 | [Smoothing the bin-edge jumps in the learned correction (C45 Phase 1)](#smoothing-the-bin-edge-jumps-in-the-learned-correction-c45-phase-1) | shipped v37.0 (narrow low/mid version only) | `analysis/c45-phase1-flow-interp-plan-2026-06-18.md` |
| 2026-06-17 | [Documentation-accuracy sweep (v36.3)](#documentation-accuracy-sweep-v363) | shipped v36.3 | `analysis/docsweep-v36.3-plan-2026-06-17.md` |
| 2026-06-17 | [Travel-time relation refit plan (Wave-3 Tier-0)](#travel-time-relation-refit-plan-wave-3-tier-0) | closed | `analysis/travel-time-refit-plan-2026-06-17.md` |
| 2026-06-16 | [Corrected-residual 90% confidence band (v36.1)](#corrected-residual-90-confidence-band-v361) | shipped v36.1 | `analysis/ci_v36.1_backtest_plan.md` |
| 2026-06-10 | [Science review of the whole model (53 claims)](#science-review-of-the-whole-model-53-claims) | addressed piecemeal (v35.6 to v37.0; C32 closed 2026-08-28); no single closing record | `analysis/science-review-2026-06-10.md` |

**February to May 2026**

| When | Piece of work | Status | Read first |
|---|---|---|---|
| 2026-05-06 | [Widen the flow-state lookback from 2h to 6h](#widen-the-flow-state-lookback-from-2h-to-6h) | shipped v35.0 | `analysis/flow_state_window_diagnostic.md` |
| 2026-02-26 | [Fixing EMA learning from nowcast validation (forecast-error plan rejected)](#fixing-ema-learning-from-nowcast-validation-forecast-error-plan-rejected) | shipped v34.0 (forecast-learning plan rejected) | `analysis/ema_nowcast_fix_plan.md` |
| 2026-02-20 | [Seven-approach horse race for the Great Falls estimate](#seven-approach-horse-race-for-the-great-falls-estimate) | shipped v30.0 | `analysis/horserace_v2_audit.md` |
| 2026-02-19 | [Ceiling and decay grid search on 117k hourly rows: keep settings](#ceiling-and-decay-grid-search-on-117k-hourly-rows-keep-settings) | closed | `analysis/backtest_117k_audit.md` |
| 2026-02-19 | [Audit of the 0.80 Searcy travel-time factor](#audit-of-the-080-searcy-travel-time-factor) | closed | `analysis/travel_time_audit.md` |
| 2026-02-19 | [Edwards Ferry power-law refit audit](#edwards-ferry-power-law-refit-audit) | closed | `analysis/powerlaw_refit_audit.md` |
| 2026-02-18 | [Data verification: duplicate rows and weight provenance](#data-verification-duplicate-rows-and-weight-provenance) | shipped v24.16 | `analysis/verification_report.md` |

## November and December 2026

### Read-only check sweep of the rows marked "a check is still missing"

- **When:** 2026-12-10
- **Status:** done 2026-12-10 (TODO D35)
- **Folder:** analysis/check_sweep_2026-12-10/
- **Asked:** The owner, 2026-12-10: "Yes, one sweep", asked whether the 22 rows that were built and live but never confirmed should get one read-only check.
- **Question:** Which of those rows can be confirmed today from the logs, the code and the live site, and what is left over?
- **Outcome:** Of 22 rows, 9 were checked that day and all 9 passed, 5 were already answered by earlier checks, 5 need the owner's own device, and 3 wait for a real event. Found on the way: the daily delete of old log rows has no second try when the 03:00 UTC run is slow (it was skipped once, on 2026-11-17), and the shared copy of the river data was not reused on one repeated request (cause not settled). Nothing in the app changed.
- **Read first:** analysis/check_sweep_2026-12-10/REPORT.md
- **Other documents:** none
- **Data and code:** the live site's answers of that day as saved by the checker (the page, its headers, the four data sets with their headers) and inspect.py, the small program that unpacks them

### Clean-up release v39.18: 13 small display and wording items

- **When:** 2026-12-10 (plan, audit, build) and 2026-12-11 (re-audit, release)
- **Status:** shipped v39.18 (TODO C14)
- **Asked:** The owner, 2026-12-10: he decided the contents item by item ("so we can close this all out") and approved a sorted list of small leftovers ("yes approved"); shipped on his "resume and ship".
- **Question:** Build 13 small display and wording items without changing the estimate, the forecast numbers, the learning or the server.
- **Outcome:** Plan audit: "PROCEED AFTER CHANGES" (no blocker, 13 findings, all accepted). Re-audit of the build: "SHIP" (three wording points, taken up). The estimate is byte-identical before and after on every characterization fixture; the forecast cards and posted bodies differ only in the hover text "(earlier estimate)". The "Next 24h" fix was made on the display side only, because the same trend value also feeds the estimate.
- **Read first:** analysis/v39.18-cleanup-plan-2026-12-10.md (its Part 3 is the specification)
- **Other documents:** analysis/v39.18-cleanup-plan-2026-12-10.PLAN_AUDIT.md; analysis/v39.18-cleanup-plan-2026-12-10.REAUDIT.md
- **Data and code:** analysis/v39.18-cleanup-proof/ (two scripts and the dumps before and after the change)
- **Not established:** How the new labels and sentences look on a real screen; the three ice states and the two new card labels have been seen in fixtures only.

### Opening the sealed rise of 28 to 29 November

- **When:** plan 2026-11-30; opened and reported 2026-12-01
- **Status:** done (opened 2026-12-01; related D31, D34 closed for now)
- **Folder:** analysis/sealed_rise_2026-11-30/
- **Asked:** The owner on 2026-11-30 about 10:34 am Eastern: "1. open", with the rule written first; his weights were that too low and too high count the same, too high slightly worse. The rise had been kept sealed since 2026-11-29 so it could be a clean later check of the cap. Followed lf_rule_study.
- **Question:** On the part of that rise that nobody had seen, did the capped card or the model's number before the cap land nearer to Little Falls later?
- **Outcome:** "On the part of this rise that nobody had seen, the cap helped." That is 9 of 9 capped hourly runs at the central clock. The report warns it is one night, picked because the owner's doubt arose there, and rests on an assumed travel time. The label turns to "no clear difference" if the water took about 3.5 to 4 h, and to "the cap hurt" from about 4.2 to 4.8 h. "Nothing follows for the app." The rise is now used up as an unseen case.
- **Read first:** analysis/sealed_rise_2026-11-30/REPORT.md; analysis/sealed_rise_2026-11-30/PLAN.md
- **Other documents:** PLAN_v1.md, PLAN_AUDIT.md, ANALYSIS_SPEC.md (plus v1.0), SPEC_REVIEW.md, RESULTS_AUDIT.md, REPORT_CHECK.md, report_tables.md
- **Data and code:** py/ and r/ with 9 output csv each, identical byte for byte (RESULTS_AUDIT.md), plus run_all.py and run_all.R, audit/ (the auditor's own programs and output csv), data/ (the one pull of the app's log and USGS readings with fetch scripts and a sql file), chart_night.R and chart_night.png, make_report_tables.py. data/raw/ and data/raw_dryrun/ hold the raw pulls (not opened).

### The 120% cap: options and evidence sheet

- **When:** 2026-11-28
- **Status:** closed (D32)
- **Folder:** analysis/cap_options_2026-11-28/
- **Asked:** The owner, 2026-11-28: "I still wanna adjust the 120% cap. lay out my oprtions and the evidence so far. I feel it supresses a unvioased estimate of GF". Followed the cap study and the clock work.
- **Question:** What are the owner's options for the cap, and what does the evidence so far say about each?
- **Outcome:** A sheet of options A to E, nothing newly computed. It says the cap pulls the average down but, on hours where it acts, the uncapped number reads 19% too high on average and the capped number 1% too high. The owner said "ok" to putting the cap settings into the Little Falls rule study (D31) with 125% as the looser candidate. That study later kept the cap. No change to the app.
- **Read first:** analysis/cap_options_2026-11-28/EVIDENCE.md
- **Other documents:** none
- **Data and code:** none (one document only)

### Fresh look at whether the cap makes sense

- **When:** 2026-11-28 evening; check finished 2026-11-29 about 02:14 UTC
- **Status:** closed (D33; work continued under D31)
- **Folder:** analysis/cap_first_principles_2026-11-28/
- **Asked:** The owner, 2026-11-28 about 3:55 pm Eastern, after seeing "Edwards Ferry check 18,707 cfs" beside a Great Falls estimate held at 14,880 by the cap: "Your way of exmining the problem is not leading to resutls. wE need otg e tback tot he starting point. span ioff an entirely new agent to think whetehr the cap really makes sens ein its current form." A new agent with no part in the earlier studies.
- **Question:** Does the cap make sense in its current form?
- **Outcome:** Memo: "Only in named situations." Its own assumption fails on 1.45% of hours (about 21 episodes a year), 10% of Little Falls rising hours, with big swings by assumed travel time. As built it looks only at Little Falls, is too tight on a steep main-stem front and too loose on rises fed by creeks below the falls. At 20:50 UTC on 28 November the card was 7 to 10% above what later arrived at Little Falls, not too low. The independent check: "the numbers HOLD WITH CORRECTIONS". The proposed next step, a cap that also reads Edwards Ferry, was folded into the Little Falls rule study. No change to the app.
- **Read first:** analysis/cap_first_principles_2026-11-28/MEMO.md; analysis/cap_first_principles_2026-11-28/CHECK.md
- **Other documents:** analysis/cap_first_principles_2026-11-28/PREREGISTERED_CHECK.md (prediction written before the readings came in), data/MEMO_part1_as_written_before_reading_studies.md (first draft kept unchanged)
- **Data and code:** scripts/ (6 py), check/ (the checker's 6 py plus fails_central.csv), 4 result txt files at top level, data/ with 2 csv. Folders data/raw/ (including followup/) and check/raw/ exist. The rise of 28 to 29 November was sealed, and TODO D31 says the follow-up gauge pulls after about 02:00 UTC on 29 November were left unanalysed until the sealed rise was opened on 2026-12-01. Not to be opened without need.
- **Not established:** whether the seal on followup/ still applies now that the rise was opened. TODO D31 says the opened rise cannot count as unseen any more, but I did not confirm anything about the raw files.

### The Little Falls rule, the cap, and a cap that also reads Edwards Ferry

- **When:** 2026-11-28 to 2026-11-29; owner's weights 2026-11-30
- **Status:** done (D31; D32 answered by it)
- **Folder:** analysis/lf_rule_study_2026-11-28/
- **Asked:** The owner, 2026-11-28: "go ahead and study it", about the lead found in the clock build. He also said the cap "supresses a unvioased estimate of GF" and, after the fresh memo on 2026-11-29, "yes, go ahead" to a cap that also reads Edwards Ferry. Followed clock_build, creek_look, cap_options and cap_first_principles.
- **Question:** Does "Little Falls now plus its rise", or a looser cap, or a cap that also reads Edwards Ferry, beat today's cap on a replay of past years?
- **Outcome:** "The cap that also reads Edwards Ferry did worse than today's cap on the hours where the two differ." The owner's claim "is not supported on this record"; "the cap does its job" in every band that could be judged. "0 of 3 candidates qualified" (125% cap, lower limit at Little Falls now, Edwards Ferry cap). "Little Falls now plus its rise" does not hold up on rising water, and the lead is closed. This is a replay, not a test. By the plan the cap stays; no release. On 2026-11-30 the owner said "both equally; well too high is actually slightly worse", so a looser cap is not pursued. No change to the app.
- **Read first:** analysis/lf_rule_study_2026-11-28/REPORT.md; analysis/lf_rule_study_2026-11-28/PLAN.md
- **Other documents:** PLAN_v1.md, PLAN_v2.md, PLAN_v3.md, PLAN_AUDIT.md, PLAN_AUDIT_v3.md, FACTS.md, ANALYSIS_SPEC.md (v1.3 current; v1.0 to v1.2 kept), SPEC_REVIEW_v1.1.md, SPEC_REVIEW_v1.2.md, RESULTS_AUDIT.md, REPORT_CHECK.md, py/README.md, r/README.md
- **Data and code:** py/ and r/ with 15 identical output csv each (539 checks passed), run_all.py and run_all.R

### What changed in November: versions, USGS data, learning

- **When:** 2026-11-28
- **Status:** done (D30)
- **Folder:** analysis/version_review_2026-11-28/
- **Asked:** The owner, 2026-11-28: "the app did a much better job pre Nov ... lets review the version change history and its effects on the app". What had looked better was the Great Falls number on the card.
- **Question:** Did the app's code or rule changes make the estimate worse in November?
- **Outcome:** "The app's code did not make the estimate worse in November." The estimate code is unchanged and gives the same number on 126,042 of 126,042 hours. The rule changes of 9 and 10 November "helped slightly". "What changed was the data": USGS's rewrite of five weeks of Point of Rocks readings on 13 November left the card 15 to 19% too high for about five days, and the app unlearned it by 25 November. The error was 9.7% against 3.9% on corrected readings (ratio 0.40). Nothing in the app changed. This also answered the D25 check early.
- **Read first:** analysis/version_review_2026-11-28/REPORT.md; analysis/version_review_2026-11-28/PLAN.md
- **Other documents:** PLAN_v1.md, PLAN_AUDIT.md, FACTS.md, ANALYSIS_SPEC.md (plus v1.0, CLARIFICATIONS), SPEC_REVIEW.md, INPUT_AUDIT.md, PART3_AUDIT.md, RESULTS_AUDIT.md, part3_README.md, replay_README.md, data/README.md, py/README.md, r/README.md
- **Data and code:** py/ and r/ with 6 identical table csv each, tools/ (5 numbered pull and check scripts plus 3 comparison scripts), data/ (frozen inputs, hourly csv, json checks), replay_R/ and replay_S/ (replay outputs), part1 code diff and comparison txt, part3 results (csv, json, log)

### Where the first look at the app's clock came from

- **When:** 2026-11-27
- **Status:** done (D28; superseded by clock_study)
- **Folder:** analysis/clock_first_look_2026-11-27/
- **Asked:** Followed the owner's remark on 2026-11-27 that the app's number was off against the river on the rise of 26 and 27 November, and against the scoring in the locked section. Followed on from the cap study (D27).
- **Question:** Is the app's travel time from Great Falls to Little Falls far too long on a rise?
- **Outcome:** First look only, by the orchestrator, with "no second analyst, no auditor", "nothing here is a verified result". It suggested the clock was about 3 hours, not 9 to 14. The clock study replaced its figures the same day. Nothing in the app changed.
- **Read first:** analysis/clock_first_look_2026-11-27/README.md
- **Other documents:** none
- **Data and code:** five python scripts (lag.py, look.py, look2.py, look3.py, twodays.py); no output files in the folder

### How long water takes from Great Falls to Little Falls

- **When:** 2026-11-27
- **Status:** done (D28)
- **Folder:** analysis/clock_study_2026-11-27/
- **Asked:** The owner's "go" of 2026-11-27, after the first look (clock_first_look) found the clock suspect.
- **Question:** How long does a change in flow take from Great Falls to Little Falls, and is the app's clock right?
- **Outcome:** "Verdict: TOO LONG." The app's clock is "1.7 to 1.9 times the longest value the measurement allows" in all three cases that could be judged. Measured at most 6 to 7 h at 1,500 to 2,000 cfs, 4 to 5 h at 3,000 to 5,000, 3 to 3.5 h at 7,500 to 10,000. Flows of 12,000 cfs and above were not measured, and the split by distance stays an assumption. The creek-led rise of 26 and 27 November lies outside what this clock describes. No change to the app.
- **Read first:** analysis/clock_study_2026-11-27/REPORT.md; analysis/clock_study_2026-11-27/PLAN.md
- **Other documents:** PLAN_v1.md, PLAN_AUDIT.md, FACTS.md, ANALYSIS_SPEC.md (plus v1.0 and v1.1), SPEC_REVIEW.md, RESULTS_AUDIT.md, data/README.md, py/README.md, r/README.md
- **Data and code:** py/ and r/ with 15 identical output csv each (r/ also has lib.R and unit_tests.R), data/ with an hourly Difficult Run csv and its fetch script, tools/compare_analysts.py

### What the measured clock would change in the app (replay)

- **When:** 2026-11-27 (report); closed 2026-11-28
- **Status:** closed (D28 step 2)
- **Folder:** analysis/clock_build_2026-11-27/
- **Asked:** Followed the clock study's verdict TOO LONG; step 1 of its build plan, begun on the owner's yes of the evening of 2026-11-27. Step 2 was closed by the owner on 2026-11-28: "1. ok. make sure its well documented, so we can pick up frm there if that prob comes up again".
- **Question:** If the app used the measured clock, would readings that are badly low on a rise improve?
- **Outcome:** "Scoring the app at the measured travel time changes little of what the owner cares about." Badly low on Little Falls rising hours: 21.4% on today's clock, 20.6% on the measured one, a difference not clearly different from zero on the central truth. It also found a lead, that "Little Falls now plus its recent rise" cut badly-low rising hours from 906 to 157, which the Little Falls rule study (lf_rule_study) later closed. The owner chose no release: "the too-long clock is known and accepted, not fixed". The app is unchanged.
- **Read first:** analysis/clock_build_2026-11-27/CLOSEOUT.md; analysis/clock_build_2026-11-27/REPORT.md
- **Other documents:** PLAN.md, PLAN_v1.md, PLAN_AUDIT.md, FACTS.md, ANALYSIS_SPEC.md (plus v1.0, v1.1, CLARIFICATIONS), SPEC_REVIEW.md, TOOL_AUDIT.md, RESULTS_AUDIT.md, replay_NEW/README.md, py/README.md, r/README.md
- **Data and code:** py/ and r/ with 11 identical output csv each, replay_NEW/ (replay output of the new clock: 4 csv/txt files plus stdout), tools/ (replay_clock.mjs, replay_clock.diff, compare_analysts.py)

### Creek-fed rises: how much Little Falls water never passed Great Falls

- **When:** plan 2026-11-27; report 2026-11-28
- **Status:** done (D29)
- **Folder:** analysis/creek_look_2026-11-27/
- **Asked:** The owner's word of 2026-11-27: "look at the creeks", and "make sure not to make mistakes again". Followed from the clock study, which found the 26 and 27 November rise was creek-led.
- **Question:** How much of the Little Falls flow came in below Great Falls, and how should the app's number be judged then?
- **Outcome:** At Difficult Run alone, creek water that never passed the falls was about a quarter of the first day's rise on 26 and 27 November and 37% of the Little Falls flow at the worst hour. Scaling up to all creeks below the falls is refuted for that event. About a quarter of the too-low readings are creek water in the yardstick, but "the bad misses are real". On the evening of 26 November the capped card stood 40 to 100% above the flow at the falls for about four hours. Nothing in the app changed.
- **Read first:** analysis/creek_look_2026-11-27/REPORT.md; analysis/creek_look_2026-11-27/PLAN.md
- **Other documents:** PLAN_v1.md, PLAN_AUDIT.md, FACTS.md, ANALYSIS_SPEC.md (plus v1.0, v1.1, CLARIFICATIONS), SPEC_REVIEW.md, RESULTS_AUDIT.md, py/README.md, r/README.md
- **Data and code:** py/ and r/ with about 20 identical output csv each (r/ also has event.R, lib.R, unit_tests.R), data/ with a 15-minute event csv, the app's log extract for the event (csv and sql) and its fetch script, tools/compare_analysts.py

### Does the 120% cap hold up? Cap study with ten looser rules

- **When:** started 2026-11-26; plan v2 and report 2026-11-27
- **Status:** done (D27)
- **Folder:** analysis/cap_study_2026-11-26/
- **Asked:** The owner, 2026-11-26: "study the cap". His doubt: on a fast rise the water at Great Falls reaches Little Falls hours later, so the truth can sit far above 120% of the current Little Falls reading and the cap makes the app read low. He also proposed no cap unless ice is plausible, or a cap that depends on the speed of the rise.
- **Question:** Does the 120% cap do a good job, and is any looser rule better?
- **Outcome:** "Verdict: KEEP." None of the ten looser rules qualified, including both of the owner's ideas. On the rising limbs of large rises the app reads badly low on 43% of hours, but "the estimate itself is off on large rises; the cap only chooses which side the error falls on". Later notes in the report say the app's travel-time clock was too long (see clock_study), so the large-rise figures are probably too pessimistic about the cap. No change to the app.
- **Read first:** analysis/cap_study_2026-11-26/REPORT.md; analysis/cap_study_2026-11-26/PLAN.md
- **Other documents:** analysis/cap_study_2026-11-26/PLAN_v1.md, PLAN_AUDIT.md, ANALYSIS_SPEC.md (plus v1.0 and v1.1), SPEC_REVIEW.md, RESULTS_AUDIT.md; py/README.md and r/README.md (each folder also has its own REPORT.md)
- **Data and code:** py/ (run_all.py plus 14 output csv) and r/ (run_all.R plus the same 14 csv, identical byte for byte), tools/compare_analysts.py. It uses no new data; it reuses the replay files of the onset study (D20).

### Is there a longer river forecast source than the one the app uses?

- **When:** 2026-11-26 to 2026-12-03 (samples over 6.7 days; closed 2026-12-03)
- **Status:** closed 2026-12-03. TODO A3r (row stays open for the measurement in the D26 comparison, not before about 2026-12-22, owner's call).
- **Folder:** analysis/forecast_source_check_2026-11-26/
- **Asked:** The 48 h card is partly a held value because the official forecast reaches only 46 to 70 hours; owner: "check the source" (2026-11-26), later "close the sources check and write the summary".
- **Question:** Does the Weather Service river model serve longer series (10-day, 30-day) for our stretch, and how regularly?
- **Outcome:** "Served, but not reliably." In 17 of 35 answered samples no series reached further than 16 hours ahead; the 10-day series had data in 9, the 30-day in 10, both in 1. Presence only; quality not looked at. "Nothing follows for the app." The sampler is stopped and not to be recreated. Nothing changed. (An early README claim that the 10-day series was not served was corrected 2026-11-27.)
- **Read first:** analysis/forecast_source_check_2026-11-26/SUMMARY.md; analysis/forecast_source_check_2026-11-26/README.md
- **Other documents:** analysis/forecast_source_check_2026-11-26/SUMMARY_CHECK.md (fresh checker: no number wrong, 13 wording findings taken up), analysis/forecast_source_check_2026-11-26/summary_tables.md
- **Data and code:** 2 csv (including the sample table), 3 py (sampler and helpers), 1 txt, and a samples/ folder of raw answers (exists; not to be opened without need; I did not open it).

### Forecast archive: raise the request time limit to 5 seconds

- **When:** 2026-11-26
- **Status:** shipped v39.16 (TODO A3s, closed 2026-12-10 after the check sweep)
- **Question:** The two Weather Service requests shared a 2 s limit and about one in five timed out; raise the limit.
- **Outcome:** Plan audit: "PROCEED AFTER CHANGES" (one blocker: wrong test to change; late runs could lose the whole row). Implementation audit: "PUSH AFTER CHANGES" (documents only). Day check 2026-11-27 over 24 runs: "PASS WITH NOTES"; no timeout in 48 requests, versus 11 of 48 the day before; the timeout-`ms` rule and late-run branch are untested live. CHANGELOG and TODO: shipped v39.16 (A3s).
- **Read first:** analysis/forecast-archive-limit-plan-2026-11-26.md
- **Other documents:** analysis/forecast-archive-limit-plan-2026-11-26.v1.md; analysis/forecast-archive-limit-plan-2026-11-26.PLAN_AUDIT.md; analysis/forecast-archive-limit-plan-2026-11-26.IMPL_AUDIT.md; analysis/forecast-archive-limit-plan-2026-11-26.DAY_CHECK.md
- **Data and code:** none named in analysis/ (the auditors' working files were not kept in the repository)

### Does correcting rise onsets more gradually lower the error? (onset study)

- **When:** 2026-11-25 (study), owner decision 2026-11-26
- **Status:** closed by the owner's decision 2026-11-26; one later check of the mix on the app's own log before about 2027-05-20. TODO D20.
- **Folder:** analysis/onset_correction_2026-11-25/
- **Asked:** The replay found the rising-state corrections over-correct gentle onsets (TODO D20); owner confirmed the method on 2026-11-25 with "do it".
- **Question:** Would a gradual hand-over from the steady to the rising correction, by size of rise, lower error on rising hours below 25,000 cfs?
- **Outcome:** "UNCLEAR" (6 of 8 conditions met). The hand-over lowers rising-hour error by 0.66 points in 2020 to 2026, but a plain half-and-half mix gives most of it, so the gain is "mostly not an onset effect". Owner decided 2026-11-26: "keep the mix". No change to the app now; the rule is frozen as 0.5 times steady plus 0.5 times rising on rising hours below 25,000 cfs.
- **Read first:** analysis/onset_correction_2026-11-25/REPORT.md; analysis/onset_correction_2026-11-25/RESULTS_AUDIT.md
- **Other documents:** PLAN.md, PLAN_v1.md, PLAN_AUDIT.md, ANALYSIS_SPEC.md, ANALYSIS_SPEC_v1.md, ANALYSIS_SPEC_v1.1.md, SPEC_REVIEW.md, TOOL_AUDIT.md, replay_README.md, py/README.md, py/REPORT.md, r/README.md (all under the folder)
- **Data and code:** about 33 csv, 3 py, 1 R, 1 mjs, 1 diff, 4 txt, 1 pyc.
- **Not established:** Whether the mix is already live in the app: TODO wording says "keep the mix" and "frozen", but I did not find a version number for it.

### Can water measured upstream improve the 48 h forecast? (Stage 1)

- **When:** 2026-11-24 (plan, audit and Stage 1 report all dated that day)
- **Status:** done for Stage 1; Stage 2 not recommended now; the forecast archive (separate plan) was built as v39.15 (TODO A3f). TODO D26.
- **Folder:** analysis/forecast_from_measured_water_2026-11-24/
- **Asked:** The owner hoped a neural network could improve the 48 hour forecast; the orchestrator proposed a no-network first step, and the owner said "run stage 1 and store forecasts" (TODO D26).
- **Question:** Does the water already measured at Point of Rocks add information beyond "no change" (Little Falls held) at 6, 12 and 24 hours ahead?
- **Outcome:** By the rule fixed in advance: 6 hours "unclear" (gain 1.05 points, interval 0.70 to 1.40), 12 hours "adds information" (1.47), 24 hours "adds nothing" (-0.56); overall by the rule "propose Stage 2". The orchestrator recommended not starting Stage 2 now: the app's own estimate held flat scores as well or better inside the lead (6.47, 8.63, 11.77 against 6.89, 8.87, 14.00), the 12 hour "yes" is fragile, and the study cannot compare against today's forecast. Nothing in the app changed.
- **Read first:** analysis/forecast_from_measured_water_2026-11-24/REPORT.md; then analysis/forecast_from_measured_water_2026-11-24/RESULTS_AUDIT.md
- **Other documents:** PLAN.md (version 2), PLAN_v1.md, PLAN_AUDIT.md (verdict GO WITH CHANGES), ANALYSIS_SPEC.md, ANALYSIS_SPEC_v1.md, SPEC_REVIEW.md, py/README.md, py/REPORT.md, r/README.md, r/REPORT.md, replay_B/README.md (all under the folder); related loose plan: analysis/forecast-archive-plan-2026-11-24.md (with PLAN_AUDIT and IMPL_AUDIT)
- **Data and code:** about 20 csv, 3 py, 1 R, 2 txt, plus subfolders py, r, replay_B, tools; no reserved folders named in the documents I read.
- **Not established:** Whether the later same-hours comparison was done; it is "not before about 2026-12-22". TODO D26's status cell still says "archive awaiting the owner", although A3f and CHANGELOG record the archive as built in v39.15.

### Forecast archive: store the Weather Service forecast hourly

- **When:** 2026-11-24
- **Status:** shipped v39.15 (Part A of TODO A3f); Part B-lite open
- **Question:** Keep the Weather Service river forecast for Little Falls and Point of Rocks every hour, so forecasts can be rebuilt and scored later.
- **Outcome:** Plan v2 came after a plan audit verdict "GO WITH CHANGES" (the first write order delayed the tick row; the 730-day archive outlives the 180-day inputs). Owner's go: "built it" (2026-11-24). Implementation audit: "PUSH MAY PROCEED AFTER THE LISTED FIXES" (one must: TODO id A3l collided). CHANGELOG and TODO: shipped as v39.15 (row type nws_fc, 730 days). Part B-lite (scoring visitor forecasts) is not built.
- **Read first:** analysis/forecast-archive-plan-2026-11-24.md
- **Other documents:** analysis/forecast-archive-plan-2026-11-24.v1.md; analysis/forecast-archive-plan-2026-11-24.PLAN_AUDIT.md; analysis/forecast-archive-plan-2026-11-24.IMPL_AUDIT.md
- **Data and code:** none named in analysis/

### Why did the error jump from about 7% to about 15%? (Point of Rocks revision and daily wave)

- **When:** 2026-11-22 (plan) to 2026-11-23 (report); remedies decided 2026-11-23
- **Status:** done; unknowns open (size of correction above 3,000 cfs, 30 or 54 hour wave travel, wave season ends about 15 Dec, USGS may revise again). TODO D24; remedies D25.
- **Folder:** analysis/por_revision_and_wave_2026-11-22/
- **Asked:** Owner, 2026-11-22: "study the wave, and do the same for the USGS correction. I wanna fully understand both patterns before discussing remedies!"
- **Question:** Why did the shown error rise, and what are the Point of Rocks revision and the autumn daily wave?
- **Outcome:** USGS corrected Point of Rocks flow for 8 Oct to 13 Nov in one batch on 13 Nov (about 10 to about 410 cfs); "the model's learned corrections were tuned to the old ones". Error of the shown estimate was 5.8% before and 16.0% after. The daily wave is a separate autumn pattern costing about 5 points, unchanged by the revision. Study is descriptive; remedies (D25): "no change to the app, the job or the model"; wait for re-learning, wave parked, faster learning withdrawn. Error was back near the replay level by 25 to 26 Nov (version review D30).
- **Read first:** analysis/por_revision_and_wave_2026-11-22/REPORT.md; analysis/por_revision_and_wave_2026-11-22/RESULTS_AUDIT.md
- **Other documents:** PLAN.md (v3), PLAN_v1_2026-11-22.md, PLAN_v2_2026-11-22.md, PLAN_AUDIT.md, TOOL_AUDIT.md, ANALYSIS_SPEC_COMMON.md, ANALYSIS_SPEC_R.md, ANALYSIS_SPEC_W.md, ANALYSIS_SPEC_W_ADDENDUM.md; tools/README.md, tools/LOG.md; replay/README.md, replay/LOG.md, replay/FIDELITY_SPEC.md, replay/GATE_ITERATIONS.md, replay/R8A_CODE_DIFF.md, replay/f_old/F_OLD_REPORT.md, replay/f_old/CURVE_DEFINITION.md; research/USGS_REVISIONS_BACKGROUND.md, research/WAVE_SOURCES.md, research/WITHDRAWALS_AND_INTAKES.md; analysis reports py_R/py_W/r_R/r_W (REPORT.md in each); data/tidy/DICTIONARY.md
- **Data and code:** large: about 226 csv, 75 html, 33 py, 21 js, 20 R, 20 json, 8 pdf, 7 cjs, 1 sh, 17 txt, 12 pyc; data/raw exists (not to be opened without need); the data/ folder is frozen under MANIFEST.json per TODO.
- **Not established:** Exact app version, if any, changed (none stated; D25 says no change).

### Does a fresher Point of Rocks reading improve the estimate? (job timing)

- **When:** 2026-11-17 (plan, owner confirmation) to 2026-11-18 (final record); decision 2026-11-19
- **Status:** closed 2026-11-19. TODO D19; D21 (band re-derivation) parked to spring 2027 with A8 (owner, 2026-12-10).
- **Folder:** analysis/replay_lag_2026-11-17/
- **Asked:** Would moving the hourly job from minute :00 to :10 (reading Point of Rocks an hour fresher) improve accuracy? (Step 3, TODO D19.)
- **Question:** On a replay of 124,631 scored hours, is the fresh reading better than the one an hour older?
- **Outcome:** The fresh reading is "WORSE by 0.35 points" on rising water (interval 0.22 to 0.49); the rule applied mechanically returns "MOVE" by a margin of 0.01, but the orchestrator recommended not moving. Owner decided "leave it": the job stays at minute :00. Nothing changed. Side finding: the state classifier over-corrects gentle onsets (led to D20) and the published 90% band was derived under conditions production never met (D21).
- **Read first:** analysis/replay_lag_2026-11-17/replay_lag_FINAL.md; analysis/replay_lag_2026-11-17/replay_lag_audit.md
- **Other documents:** PLAN.md, PLAN_AUDIT.md, ANALYSIS_SPEC.md, TOOL_AUDIT.md, README.md (builder), py/README.md, r/README.md (all under the folder)
- **Data and code:** about 28 csv, 3 mjs (including the replay harness), 1 py, 1 R, 3 sh, 2 log, 13 txt.

### USGS service move, Step 1: hourly job reads the new service

- **When:** 2026-11-17
- **Status:** shipped v39.11 (D6 closed, D10 closed; D1 to D3 open follow-ups)
- **Question:** Move the hourly job off the slow, soon-to-be-retired `waterservices.usgs.gov` to the new `api.waterdata.usgs.gov` service through an adapter that reproduces the old structure.
- **Outcome:** Plan audit found two BLOCKERs (ice and equipment markings not mapped; the "Ice" qualifier format contradictory). Re-audit of the build: "SHIP AFTER FIXES", with a BLOCKER that the duplicate-series guard could never fire because `time_series_id` was missing from the request properties. CLAUDE.md and CHANGELOG list it as shipped v39.11. TODO D6 closed it with a live check: 36 of 36 readings match USGS.
- **Read first:** analysis/usgs-service-move-plan-2026-11-17.md
- **Other documents:** analysis/usgs-service-move-plan-2026-11-17.PLAN_AUDIT.md, analysis/usgs-service-move-plan-2026-11-17.REAUDIT.md
- **Data and code:** none named
- **Not established:** whether the re-audit fixes were applied before the push (D6 live check suggests yes, not confirmed in text I read)

### USGS service move, Step 2: app reads USGS through /api/usgs

- **When:** 2026-11-17
- **Status:** shipped v39.12 and v39.13 (TODO D5 closed 2026-12-10 after the check sweep; A1f closed)
- **Question:** Make the browser read USGS through a new own function `/api/usgs` (push A) and then switch the app to it, with a direct new-service fallback and no CORS relays (push B).
- **Outcome:** Plan audit: "the build can start once the five MAJOR items are written into the plan". Re-audit A: "SHIP AFTER FIXES", no blockers. Re-audit B: "SHIP AFTER FIXES. No blockers, no majors, five minors." Shipped as v39.12 (function) and v39.13 (app); TODO A1f closes the dead relays. TODO D5 says "Step 2 built (v39.13), NOT verified live", open as an unverified gap.
- **Read first:** analysis/usgs-step2-app-plan-2026-11-17.md
- **Other documents:** analysis/usgs-step2-app-plan-2026-11-17.PLAN_AUDIT.md, analysis/usgs-step2-app-plan-2026-11-17.REAUDIT-A.md, analysis/usgs-step2-app-plan-2026-11-17.REAUDIT-B.md
- **Data and code:** none named

### USGS service move, Step 3: run the hourly job after USGS publishes

- **When:** 2026-11-17 (outcome 2026-11-18 and 2026-11-19)
- **Status:** closed, not shipped, job stays at minute :00 (follow-ups D19 to D21)
- **Question:** Move the hourly job from minute :00 to about :05 so it reads Point of Rocks and Edwards Ferry from the current batch, not one batch late.
- **Outcome:** The plan audit had no blocker but five MAJOR findings (minute 5 was the wrong trade-off). The replay found that the fresher reading made rising-water estimates "slightly worse (0.35 points of absolute percent error)". Owner's decision 2026-11-19: "leave it". "Step 3 is closed without a change." Found at the end of the plan; netlify.toml still reads `0 */1 * * *`.
- **Read first:** analysis/usgs-step3-job-timing-plan-2026-11-17.md
- **Other documents:** analysis/usgs-step3-job-timing-plan-2026-11-17.PLAN_AUDIT.md
- **Data and code:** analysis/replay_lag_2026-11-17/replay_lag_FINAL.md, analysis/ci_backtest_harness.mjs

### v39.9 removals: map, Leaflet, footer jokes, "vs persistence"

- **When:** 2026-11-14
- **Status:** shipped v39.9 (TODO C3 and C6 touched by it)
- **Question:** Remove the map and Leaflet and several display items (footer sentence and egg, "11,560 sq mi" line, "vs persistence" row, second About line), display only.
- **Outcome:** Plan audit: "safe to implement once the fixes below are made. It is not safe as written." (sidebar CSS, a vacuous test, loss of the flood-category display). Re-audit verdict: "SHIP". CLAUDE.md lists v39.9 as shipped.
- **Read first:** analysis/v39.9-removals-plan-2026-11-14.md
- **Other documents:** analysis/v39.9-removals-plan-2026-11-14.PLAN_AUDIT.md, analysis/v39.9-removals-plan-2026-11-14.REAUDIT.md
- **Data and code:** none named
- **Not established:** the plan carries rulings appended at the end that I did not read

### v39.10 gauge list: "Next 24h" label, tap target, drop flood-stage requests

- **When:** 2026-11-14
- **Status:** shipped v39.10 (TODO C7 for the dead export, C6 phone check)
- **Question:** Rename the "24h Trend" column to "Next 24h", make the whole header cell open its explanation, and stop the 17 unused NOAA flood-stage requests per refresh.
- **Outcome:** Plan audit: "safe with fixes". Re-audit: "SHIP", tests 1423 pass. CHANGELOG and CLAUDE.md describe v39.10 as shipped.
- **Read first:** analysis/v39.10-gauge-list-plan-2026-11-14.md
- **Other documents:** analysis/v39.10-gauge-list-plan-2026-11-14.PLAN_AUDIT.md, analysis/v39.10-gauge-list-plan-2026-11-14.REAUDIT.md
- **Data and code:** none named

### Clean screen: plain labels and one notice box

- **When:** 2026-11-12
- **Status:** shipped v39.8
- **Question:** Replace jargon (EF, LF scale, PoR) with plain labels, merge the stacked notices into one box, remove never-shown elements (client only, display only).
- **Outcome:** Plan audit verdict: "approve_with_changes" (three must-fix points: EF advisory loses its direction clause, null-safety guard too narrow, two tests and a rounding rule that could not catch what they claimed). CHANGELOG v39.8 (2026-11-12): shipped with plain labels, one notice box, removed elements with an id guard test. Follow-ups C1 to C5 are open in TODO; C4 (owner phone checks) was unverified.
- **Read first:** analysis/clean-screen-plan-2026-11-12.md
- **Other documents:** analysis/clean-screen-plan-2026-11-12.PLAN_AUDIT.md
- **Data and code:** none named in analysis/
- **Not established:** whether the audit's three must-fixes were all applied as written (CHANGELOG says shipped; I did not diff)

### v39.7 startup and refresh: no endless "Loading", refresh on wake

- **When:** 2026-11-12
- **Status:** shipped v39.7 (follow-ups S1 to S5)
- **Question:** Stop startup waiting on the learning call, refresh when the phone wakes, and replace an endless "Loading..." with a clear unavailable state and retry button.
- **Outcome:** The plan audit (verdict "approve_with_changes") found three defects: the settled flag was never seen by a render, the retry button would show always (the `hidden` attribute is overridden by `.btn` CSS), and two correctness holes in the new reset and wake logic. CHANGELOG: v39.7 shipped with "an UNAVAILABLE card state with a reason line and a Try again button"; follow-ups S1 to S5 recorded.
- **Read first:** analysis/startup-refresh-plan-2026-11-12.md
- **Other documents:** analysis/startup-refresh-plan-2026-11-12.PLAN_AUDIT.md
- **Data and code:** analysis/cx-review-2026-11-11.md
- **Not established:** whether every audit finding was applied as the audit worded it (I read only the audit top)

### Does faster hourly learning help the estimate early in big rises? (A6)

- **When:** plan 2026-11-11 (frozen on owner approval 2026-11-12); verdict 2026-11-12
- **Status:** closed 2026-11-12, gate failed. TODO A6.
- **Folder:** analysis/multipending-responsiveness/
- **Asked:** The October flood audit found learning was 23 h late at onset; owner decision "run A6" (2026-11-11), stage 1 only.
- **Question:** Does storing a pending prediction every hour ("multi") beat the production single slot on the displayed value in 21 large rises, without harm elsewhere?
- **Outcome:** "FAIL." Hourly learning learned sooner (median 5 h, 20 of 21 rises) but the displayed rising-limb error was 13.0 percent worse, better in only 8 of 21 rises; 6 of 14 rules passed. "Nothing is built." Closes multi-pending at learning rate 0.3 on this record; no retuning or rerun. The model stays as it was.
- **Read first:** analysis/multipending-responsiveness-verdict-2026-11-12.md; analysis/multipending-responsiveness-plan-2026-11-11.md
- **Other documents:** analysis/multipending-responsiveness/audit_work/a6_audit.md, analysis/multipending-responsiveness/audit_work/a7_gate_table.md, analysis/multipending-responsiveness-plan-2026-11-11.PLAN_AUDIT.md, analysis/multipending-responsiveness-plan-2026-11-11.DRAFTER_NOTES.md, analysis/multipending-responsiveness-plan-2026-11-11.REVISER_NOTES.md; earlier background: analysis/multipending-learning-backtest-plan-2026-06-19.md and analysis/multipending-learning-findings-2026-06-19.md
- **Data and code:** the folder holds no plan or verdict, only data and code: about 15 py, 3 R, 17 csv, 18 json, 22 txt, 2 log; no reserved folders named.

### Customer-experience review of the site

- **When:** 2026-11-11
- **Status:** partly shipped (v39.7, v39.8); F3 (TODO S4) shipped in v39.18 (2026-12-11)
- **Question:** Review the website and its functions from a paddler's point of view and rank what could be improved (review only, nothing changed).
- **Outcome:** Review states "Nothing here is a decision. The owner picks what, if anything, to do." Top finding: the card says "ESTIMATED NOW" with no age shown when inputs are old. TODO and CHANGELOG show parts were built: F1, F2, F6 in v39.7; F7, F8, F10, F12 in v39.8; F3 (old-estimate label) is still open as TODO S4.
- **Read first:** analysis/cx-review-2026-11-11.md
- **Other documents:** none
- **Data and code:** none named in analysis/
- **Not established:** how many of the review's other findings were taken up or dropped; I only traced those named in TODO and CHANGELOG

### Who is writing orphan rise_event rows into the database? (A10)

- **When:** 2026-11-10 investigation; cleanup 2026-11-13
- **Status:** done, follow-ups open (table-level grants for anon; whether net.http_get is reachable). TODO A10 and A3g.
- **Folder:** analysis/orphan-writer-2026-11-10/
- **Asked:** The October audit found rows being refilled into the table after the v37.1 deletion; owner approved "do what you recommend".
- **Question:** What keeps writing rise_event rows, and should it be stopped?
- **Outcome:** Established: the writer was Supabase edge function `potomac-learner`, fired every 15 minutes by pg_cron job 2; its inserts failed on the unique key. Job paused 2026-11-10 18:01 UTC, then on 2026-11-13 the job was unscheduled and the function, a database function and the eleven rows were deleted. The RLS policy "Allow public access" was removed by the owner 2026-11-13. The app itself was not changed.
- **Read first:** analysis/orphan-writer-2026-11-10/verdict.md; analysis/orphan-writer-2026-11-10/CHANGES.md
- **Other documents:** analysis/orphan-writer-2026-11-10/BACKUP-before-cleanup-2026-11-13.md (copies and undo), sweep-database.md, sweep-hosting.md, sweep-local.md (investigator reports)
- **Data and code:** six markdown files only; no data or code.
- **Not established:** Who deployed the function on 2026-01-14 (verdict lists it as unknown).

### Post-mortem of the October 2026 flood, through the whole app

- **When:** 2026-11-10
- **Status:** done; follow-up items tracked in TODO A1 to A12 (most closed; A5 and A8 parked to spring 2027 by the owner on 2026-12-10)
- **Folder:** analysis/pulse-audit-2026-10/
- **Asked:** Trace the October flood (Little Falls 1,330 to a 24,300 cfs crest) through every part of the app; owner asked for all ten ranked problems to be worked one at a time (TODO "October 2026 flood audit" section).
- **Question:** What went wrong, ranked, when the app handled the October 2026 flood?
- **Outcome:** Ten ranked problems, e.g. "The recession was under-read for about three days and every safety layer missed it", the 120 percent ceiling being shown on the rise, stale cache labelled "Updated just now", and lost evidence. 61 findings: 23 confirmed, 38 corrected, 0 refuted. Descriptive of one event, not skill estimates. It spawned TODO items A1 to A12: fixes shipped v39.0 (lockout fix), v39.1 (stale cache), v39.2 (logging), v39.3 (cap indicator), v39.4 (creeks and How It Works); A6 and A7 studies failed their gates.
- **Read first:** analysis/pulse-audit-2026-10/REPORT.md
- **Other documents:** analysis/pulse-audit-2026-10/PLAN.md, analysis/pulse-audit-2026-10/REPLAY_NOTES.md; (plan audit and critic are .txt, not opened)
- **Data and code:** 1 json (all results), 2 gz archives (inputs and outputs), 3 txt.
- **Not established:** Overall status of the whole A-series (parts open); I did not map each to its current state.

### Rising-limb travel lookup and Point of Rocks change correction (A7 backtest)

- **When:** plan 2026-11-10 (frozen); verdict 2026-11-11
- **Status:** closed 2026-11-11, gate failed. TODO A7.
- **Folder:** analysis/rising-limb-travel-backtest/
- **Asked:** The October flood audit suggested a travel-time and Point of Rocks delta fix; owner approved the gate in the decision brief; "ship only if the gate passes".
- **Question:** Do three changes to the raw estimator (A: delta on Point of Rocks only; B: travel lookup uses higher of Little Falls and Point of Rocks; C: both) cut rising-limb error without harming recessions or normal hours, over 21 large rises?
- **Outcome:** "FAIL." No arm meets every criterion; A and C pass the originally approved thresholds (gain +36.6% and +36.1%) but the displayed value on the rising limb gets 5.5% (A) and 8.3% (C) worse because the 120 percent cap already hides most of the overestimate; B gains only 6.0%. "Nothing ships"; no retuning or rerun. Production stays at v39.6.
- **Read first:** analysis/rising-limb-travel-verdict-2026-11-11.md; analysis/rising-limb-travel-backtest-plan-2026-11-10.md
- **Other documents:** analysis/rising-limb-travel-backtest/rising_limb_audit.md, PLAN_AUDIT.md, audit_work/a11_gate_table.md, model_check/RESULT.md (third implementation, PASS), model_check/ASSUMPTIONS.md, model_check/LOG.md, metrics_python/ and metrics_R/ (ASSUMPTIONS, LOG, REPORT_ONLY_README), STEP_1_2_LOG.md, STEP_3_LOG.md, TICK_SCHEMA.md, rising_limb_event_summary_v38.md, _v39.md, _R_v39.md, _v39_sensfill2.md, _v39_senstime.md
- **Data and code:** about 84 json, 25 csv, 18 py, 15 mjs, 2 R, 1 sh, 7 txt, 1 gz; no reserved folders named.

### Audit logging for the hourly job (tick, validation, bin rows)

- **When:** 2026-11-10
- **Status:** shipped v39.2 (TODO A3, closed 2026-12-10 after the check sweep; the first real delete of old rows, A3c, and three rare outcomes, A3d, are still unseen)
- **Question:** Store enough per-run data (inputs, raw values, flags, cap bound, bin snapshots) so the next flood can be audited from stored rows alone.
- **Outcome:** Plan is the "final specification" after the plan audit; four new row types (tick_log, validation_log, bin_snapshot, log_health), no estimate change. TODO A3: "implemented 2026-11-10 (v39.2) ... Production behaviour UNVERIFIED" until follow-ups are checked; CHANGELOG v39.2 agrees.
- **Read first:** analysis/prediction-logging-plan-2026-11-10.md
- **Other documents:** none
- **Data and code:** none named in analysis/ (flood audit is in analysis/pulse-audit-2026-10/)

### How the 120% cap works, and what it did in October

- **When:** 2026-11-10
- **Status:** closed (A4b); the display half shipped as v39.3 (see cap indicator)
- **Question:** Map where and how the 120% ceiling is applied, what it did in the October flood, and list options for keeping capped rows out of learning (A4b).
- **Outcome:** Read-only study. Its finding, as quoted in TODO A4b: the learning "never sees the cap" (bins learn raw estimate minus actual; "the same residuals would have been learned with no cap"). TODO A4b: CLOSED 2026-11-24 by the owner ("yes to all three"): no filter, capped rows stay in learning, replay dropped.
- **Read first:** analysis/cap-mechanism-map-2026-11-10.md
- **Other documents:** none
- **Data and code:** none kept as files: the scripts run/cf.cjs and run/cf2.cjs, the folders out/ and in/ and live_gf.json named in the document are not in the repository. The replay it draws on is analysis/pulse-audit-2026-10/REPLAY_NOTES.md.
- **Not established:** whether the scratch files are inside the two tar.gz archives of analysis/pulse-audit-2026-10/ (not opened); they are not on disk as files.

### Show when the 120% cap holds the number down

- **When:** 2026-11-10
- **Status:** shipped v39.3 (TODO A4a)
- **Question:** Tell the visitor on the Great Falls card when the cap is binding (display only, estimate unchanged).
- **Outcome:** Plan: "FINAL specification (revised after the independent plan audit, all 13 findings accepted)"; Option A chosen, a quiet note in the card plus one inputs row, new src/ui/cap-indicator.js. TODO A4a: "done 2026-11-10 (v39.3)"; browser checks on phone were still pending. CHANGELOG v39.3 agrees. Later, v39.8 folded the note into one notice box.
- **Read first:** analysis/cap-indicator-plan-2026-11-10.md
- **Other documents:** none
- **Data and code:** analysis/pulse-audit-2026-10/REPORT.md, analysis/cap-mechanism-map-2026-11-10.md
- **Not established:** whether the phone checks were ever done

### Creek level bands and How It Works corrections

- **When:** 2026-11-10
- **Status:** shipped v39.4 (TODO A9)
- **Question:** Stop the Creeks tab showing green "Running!" at any flow above the minimum (Difficult Run was at 8.1x on 2026-10-11) and fix four wrong How It Works statements.
- **Outcome:** Plan: "FINAL SPECIFICATION ... All 14 audit findings are accepted"; bands grey, green (1x to under 2x), amber (2x to under 5x), red (5x and up), with a statement that the app has no high-water level. TODO A9: "done 2026-11-10 (v39.4)"; CHANGELOG v39.4 agrees. Follow-ups A9z left open.
- **Read first:** analysis/creeks-highwater-and-howitworks-plan-2026-11-10.md
- **Other documents:** none
- **Data and code:** none named in analysis/

### Decision brief for audit items A5 to A8

- **When:** 2026-11-10
- **Status:** superseded by the per-item outcomes: A5 logging v39.6, backtest parked to spring 2027; A6 gate failed; A7 gate failed; A8 logging v39.6, "90% CI" row removed in v39.18, rebuild parked to spring 2027 (owner, 2026-12-10)
- **Question:** Put one decision each to the owner on Difficult Run scoring (A5), multi-pending (A6), rising-limb travel fix (A7) and confidence band and labels (A8).
- **Outcome:** Brief recommends: A5 "C then A" (log first, adopt only if a backtest passes); A6 do not build now, run a narrow backtest after A7; A7 gated backtest; A8 drop High/Medium/Low label, test a recalibrated band. TODO shows: A5 and A8 logging live in v39.6, backtests pending; A6 closed 2026-11-12, gate failed; A7 closed 2026-11-11, gate failed.
- **Read first:** analysis/decision-brief-A5-A8-2026-11-10.md
- **Other documents:** none
- **Data and code:** analysis/pulse-audit-2026-10/REPORT.md, CRITIC.txt (in the same audit folder), analysis/cap-mechanism-map-2026-11-10.md
- **Not established:** nothing beyond TODO A5 and A8. The brief's advice to drop the label was not taken: the owner chose "keep label, log it" (analysis/truth-and-confidence-logging-plan-2026-11-10.md).

### Search basics: robots.txt, sitemap, title and meta tags

- **When:** 2026-11-10
- **Status:** shipped v39.5 (owner-side steps such as Search Console are left to the owner; whether done is not recorded)
- **Question:** Why does the site not appear in Google, and what can be fixed in the page itself?
- **Outcome:** The note lists what was missing (no robots.txt, no sitemap, a version-stamped title, no canonical link) and what v39.5 adds. It names what only the owner can do: register in Search Console, get an inbound link, and accept that ranking for "Potomac River flow" is "a long shot". CHANGELOG and TODO list v39.5 as shipped.
- **Read first:** analysis/seo-basics-2026-11-10.md
- **Other documents:** none
- **Data and code:** none named (it names test/seo-basics.test.mjs, public/robots.txt, public/sitemap.xml)
- **Not established:** whether the owner ever did the Search Console registration

### Stale-cache fix: network-first river data, honest "Updated" label

- **When:** 2026-11-10
- **Status:** shipped v39.1 (A1; follow-ups listed in TODO under "Follow-ups from A1")
- **Question:** Stop the service worker from serving hours-old USGS data while the page says "Updated just now".
- **Outcome:** Plan (revised after an audit of 17 findings) switches river data to NetworkFirst with two routes and timeouts (8 s main, 4 s other) and drives the label from reading age. Shipped; TODO A1 says "done 2026-11-10 (v39.1)", with in-browser checks still pending (plan section 6). Later amended to use the USGS response time.
- **Read first:** analysis/stale-cache-fix-plan-2026-11-10.md
- **Other documents:** none
- **Data and code:** analysis/pulse-audit-2026-10/REPORT.md, analysis/service-worker-offline-plan-2026-06-23.md
- **Not established:** whether the pending in-browser checks were later done

### Log Difficult Run, confidence label and 90% band

- **When:** 2026-11-10
- **Status:** shipped v39.6 (A5, A8)
- **Question:** How can the hourly job log the Difficult Run reading beside the truth, and the label and band a fresh page load would show, without changing the estimate?
- **Outcome:** Final spec after an audit (15 findings, all accepted); invariant: "The estimate, learning and truth do not change". CHANGELOG: v39.6 logs Difficult Run and the fresh-load label and band (LOG_SCHEMA 2); "Production unverified until the first real ticks".
- **Read first:** analysis/truth-and-confidence-logging-plan-2026-11-10.md
- **Other documents:** none
- **Data and code:** analysis/decision-brief-A5-A8-2026-11-10.md, analysis/prediction-logging-plan-2026-11-10.md
- **Not established:** whether the first real ticks were verified (CLAUDE.md says logging is live; I did not find an explicit verification line)

### Check 3 ice gate (v37.21) and Check 5 rework plan

- **When:** 2026-11-09
- **Status:** shipped v37.21; v37.22 superseded by v39.0
- **Question:** Stop the anomaly checks from wrongly throwing out normal readings: Check 3 (low flow, high stage, "ice") and Check 5 (statistical outlier).
- **Outcome:** Plan status line: "AUDITED, v37.21 implemented and re-audited (PASS WITH FIXES, fixes applied)"; v37.22 "was ON HOLD and is SUPERSEDED" because option A1 was chosen on 2026-11-10 and built as v39.0. CHANGELOG row v37.21 confirms Check 3 now needs "isIcePlausible" (water temp at or below 5 C, or cold season if temp unknown).
- **Read first:** analysis/anomaly-gate-rework-plan-2026-11-09.md
- **Other documents:** none (its plan audits are named but are not in my list)
- **Data and code:** none named in analysis/ (it names analysis/outlier-always-soft-plan-2026-11-09.md)

### Check 5 outliers become soft flags (v39.0, option A1)

- **When:** 2026-11-09 (owner chose A1 2026-11-10)
- **Status:** shipped v39.0
- **Question:** Should a statistical outlier (z above 3) still be dropped from learning, or be learned through the normal soft-flag path?
- **Outcome:** Plan header: "Check 5 (STATISTICAL_OUTLIER) never hard-flags"; its "FINAL SPEC, option A1 (owner decision 2026-11-10: do A1)" supersedes the earlier text. CHANGELOG v39.0 (2026-11-10, MAJOR, server only): outliers "are learned, not dropped", so the headline accuracy reads worse for the same model.
- **Read first:** analysis/outlier-always-soft-plan-2026-11-09.md
- **Other documents:** none
- **Data and code:** none named in analysis/ (names analysis/anomaly-gate-rework-plan-2026-11-09.md)

## June to October 2026

### Forecast validation timing bug and its fix (v37.16)

- **When:** 2026-08-28
- **Status:** shipped v37.16
- **Question:** Why did forecasts score worse than persistence at +6h, and how should the validation clock be fixed?
- **Outcome:** The plan traces the defect to the validator scoring a Great Falls forecast against Little Falls flow one travel time too early. It calls the trigger a "CONFIRMED MISMATCH". The snapshot shows the signature: at +6h the model had 12.02% MAPE against 10.52% for persistence. It is called "corroboration rather than proof. The code trace was the proof." Per CHANGELOG v37.16 and TODO.md, the fix shipped as "Forecast validation clock + NWS baselines retired", display and metrics only. The accuracy counters were reset 2026-08-28 16:24Z (TODO #23).
- **Read first:** analysis/forecast-validation-timing-fix-plan-2026-08-28.md
- **Other documents:** analysis/forecast-accuracy-final-snapshot-pre-reset-2026-08-28.md (pre-reset counters kept as evidence)
- **Data and code:** gf-characterization.test.mjs (test, named in the plan); no analysis data or scripts

### Little Falls ground-truth bias (C32): what the app really estimates

- **When:** 2026-08-28
- **Status:** closed
- **Question:** Does the model target Little Falls rather than Great Falls, and does that distort the estimate enough to need a model change?
- **Outcome:** Its status line: "SCOPED, AUDITED, and substantially RETRACTED". The earlier claim of a ~243 cfs wedge was refuted by an independent audit and retracted in full. The document concludes this is "a documentation matter and Option A closes it", with the wedge bounded at roughly -10 to +70 cfs. TODO.md says "RESOLVED 2026-08-28 - documentation matter, no model change".
- **Read first:** analysis/lf-ground-truth-bias-scoping-2026-08-28.md
- **Other documents:** none
- **Data and code:** none named

### Little Falls residual advisory banner

- **When:** 2026-07-23
- **Status:** shipped v37.15
- **Question:** Should the app show a second display-only warning when its own recent validations ran badly low?
- **Outcome:** A backtest gate and a 10-finding plan audit (all accepted) led the user to choose rule R2, a user choice that "exceeds the duty bound". R2 has 4.93% duty and covers 44.5% of big misses. TODO.md says "v37.15 LF-residual advisory - SHIPPED 2026-07-23". CHANGELOG v37.15 confirms it as display-only.
- **Read first:** analysis/lf-residual-advisory-plan-2026-07-23.md
- **Other documents:** none
- **Data and code:** lf_residual_advisory_backtest.py, lf_residual_advisory_backtest_R.R, v38_residuals_single.csv, divergence-advisory.js

### EF divergence advisory (display warning after the gate failed)

- **When:** 2026-07-20
- **Status:** shipped v37.13
- **Question:** With the estimator fix rejected, ship only a display-honesty signal that downgrades confidence when Edwards Ferry diverges for hours.
- **Outcome:** Plan audited, 17 findings all accepted, no change to estimate, learning or weights. Threshold 1.20 chosen from gate residuals. Shipped: TODO.md item 22 "done" and CHANGELOG v37.13 (2026-07-20), followed by v37.14 (episode logging) and v37.15 (a second LF-residual advisory).
- **Read first:** analysis/ef-divergence-advisory-plan-2026-07-20.md
- **Other documents:** analysis/ef-divergence-gate-plan-v3-2026-07-20.md (the pre-registered fallback)
- **Data and code:** none in analysis/ beyond gate residuals (v38_residuals_multi.csv family) (code: netlify/functions/shared/model.js, scheduled-update.js, src/ui/divergence-advisory.js)
- **Not established:** Whether the advisory helped in later events was not checked.

### Version 38 gate: Edwards Ferry divergence estimator

- **When:** 2026-07-20
- **Status:** gate failed
- **Question:** Should the estimator trust Edwards Ferry more when it diverges from Point of Rocks, to catch inflow below Point of Rocks?
- **Outcome:** Verdict: "NO parameter cell passes. v38.0 is NOT implemented." The audit says "the gate FAIL is TRUSTWORTHY", with an exact Python/R match and 21/21 live USGS checks. TODO.md #22 and CHANGELOG v37.13 say the fallback, a display-only advisory, shipped.
- **Read first:** analysis/v38_gate_verdict_2026-07-20.md
- **Other documents:** analysis/v38_gate_audit_2026-07-20.md; the plans and reviews before the gate: analysis/ef-divergence-gate-plan-v3-2026-07-20.md (the active one), analysis/ef-divergence-gate-plan-2026-07-20.md, analysis/ef-divergence-gate-plan-v2-2026-07-20.md, analysis/ef-divergence-gate-plan-v2-external-review-2026-07-20.md
- **Data and code:** v38_gate_harness.mjs, v38_gate_metrics.py, census_below_por_events.py, hourly_backtest_data_v38.csv, v38_gate_results.json, v38_residuals_single.csv, v38_residuals_multi.csv, v38_summary_single.json, v38_headline_python_*.csv, v38_headline_R_*.csv
- **Not established:** The verdict notes that the census of events was reproduced only in part: 4 of 7 frozen flagged days reproduce exactly.

### Service worker for offline use

- **When:** 2026-06-23
- **Status:** shipped v37.10
- **Question:** How should the app cache its last-known state so a returning user can open it offline?
- **Outcome:** The user chose `vite-plugin-pwa` (Workbox `generateSW`, `autoUpdate`). TODO.md #19 and CHANGELOG v37.10 say it shipped. The plan admits service-worker behaviour can only be confirmed manually in a browser. Later, CHANGELOG v39.1 made river data network-first after a stale-cache problem.
- **Read first:** analysis/service-worker-offline-plan-2026-06-23.md
- **Other documents:** none
- **Data and code:** vite.config.js, main.js, offline-banner.js (app source only)

### Log hard-flagged validation failures

- **When:** 2026-06-22
- **Status:** shipped v37.9
- **Question:** Should dropped (hard-flagged) validations be stored as per-failure rows and exposed by a read-only endpoint?
- **Outcome:** The plan puts the write inside the `if (isHardFlagged)` block, after the claim-delete. It corrects the handoff, because writing before the claim was infeasible. TODO.md #18 and CHANGELOG v37.9 say it shipped.
- **Read first:** analysis/validation-failure-logging-plan-2026-06-22.md
- **Other documents:** none
- **Data and code:** scheduled-update.js, audit-logging.test.js (app source and tests only)

### Admin audit log for PIN-gated resets

- **When:** 2026-06-21
- **Status:** shipped v37.8
- **Question:** Record every admin reset in an append-only log and show it in the Learning tab.
- **Outcome:** TODO.md item 17 "done": "v37.8 ... the 3 PIN-gated reset actions append to a new audit_log observation type"; 9 new tests, verified in browser 2026-06-22. CHANGELOG v37.8 agrees. The 2026-08-28 forecast-accuracy reset was logged there.
- **Read first:** analysis/audit-logging-plan-2026-06-21.md
- **Other documents:** none
- **Data and code:** none in analysis/ (netlify/functions/sync-learning.js, src/ui/learning-ui.js, test/audit-logging.test.js)
- **Not established:** Not to be confused with the later cron audit logging (v39.2, TODO A3).

### Multi-pending versus single-pending learning backtest

- **When:** 2026-06-19
- **Status:** rejected
- **Question:** Should the learning loop validate every hourly prediction instead of one pending slot?
- **Outcome:** Findings: "QUALIFIED PASS - recommend REJECT / DEFER on cost-benefit". It helps only the rare flood tail, the pooled effect is not significant, and it mildly worsens all 7 everyday cells. TODO.md #14 says "NOT PURSUING". TODO.md A6 shows it was reopened for responsiveness and "CLOSED 2026-11-12, gate FAILED, nothing built".
- **Read first:** analysis/multipending-learning-findings-2026-06-19.md
- **Other documents:** analysis/multipending-learning-backtest-plan-2026-06-19.md
- **Data and code:** multipending_gate.mjs, ci_backtest_harness.mjs, c45_gate.mjs, hourly_backtest_data_v361.csv, fetch_hourly_backtest_data_v361.py, multipending_metrics_python.*, multipending_metrics_R.*

### Phase 4 render path: event bus

- **When:** 2026-06-19
- **Status:** shipped v37.4
- **Question:** Can the six setter-injection callbacks and scattered re-render calls be replaced by a small event bus?
- **Outcome:** The plan picks an event bus and explicitly rejects a full reactive store. TODO.md #11 and CHANGELOG v37.4 say it shipped, and the user verified it in the browser.
- **Read first:** analysis/phase4-render-path-plan-2026-06-19.md
- **Other documents:** none
- **Data and code:** event-bus.js, init.js, fetch.js, auth.js and other app modules (app source only)

### Parallelize the learning-data database reads

- **When:** 2026-06-19
- **Status:** shipped v37.5
- **Question:** Can the five independent selects in `loadGFLearningData` run in parallel without changing output?
- **Outcome:** The plan is test-first, with characterization tests locking the error behaviour before the change. TODO.md #12 and CHANGELOG v37.5 say it shipped, with 8 new tests (637 to 645).
- **Read first:** analysis/sync-learning-parallel-selects-plan-2026-06-19.md
- **Other documents:** none
- **Data and code:** sync-learning.js, test/sync-learning-loadgf.test.js (app source and tests only)

### Server travel-time parity with the client (C8 and C16)

- **When:** 2026-06-18
- **Status:** shipped v36.4
- **Question:** Make the server compute Point of Rocks to Great Falls travel time the same way as the client, and keep 72h of Point of Rocks history on the server.
- **Outcome:** Plan chose full algorithmic parity (C8) and retention 48h to 72h (C16), and says honestly it will not make client and server values bit-identical. CHANGELOG v36.4 (2026-06-18) records it shipped as "Server travel-time parity + PoR-history coverage (C8/C16) - MINOR".
- **Read first:** analysis/c8-c16-parity-fix-plan-2026-06-18.md
- **Other documents:** none
- **Data and code:** none in analysis/ (code is in netlify/functions/scheduled-update.js, shared/model.js, src/estimation/rise-rate-robust.mjs)
- **Not established:** The plan has no verdict section; the ship record is only the CHANGELOG entry. TODO.md "C8" is an unrelated item (forecast block rework).

### Fire the failure ping when the USGS fetch comes back empty

- **When:** 2026-06-18
- **Status:** shipped v37.2
- **Question:** A silent early return on missing USGS data skipped both the success and failure pings; make it alert.
- **Outcome:** One-line fix, return changed to throw, so the existing catch sends the /fail ping. CHANGELOG v37.2: "Cron observability: fire the healthchecks /fail ping on USGS-fetch failure - MINOR". TODO.md lists it as closed. Live alerting depends on HEALTHCHECKS_PING_URL being set in Netlify (TODO.md says it was a no-op until set).
- **Read first:** analysis/cron-failping-fix-2026-06-18.md
- **Other documents:** none
- **Data and code:** none in analysis/ (test/cron-fail-ping.test.js, netlify/functions/scheduled-update.js)
- **Not established:** Whether the Netlify env var has since been set was not checked.

### Low-flow flow-state floor fix: tested and rejected

- **When:** 2026-06-18
- **Status:** rejected
- **Question:** At low flow the 100 cfs floor labels many slow recessions "steady"; would lowering it in the 3,000-5,000 cfs band improve accuracy?
- **Outcome:** Leverage diagnostic: "LOW / marginal-concentrated leverage" (floor masks 17.65% of low-flow hours, but only the 3000-6000 bin differs by state, 100.7 cfs vs a 100 bar). Gate on the tapered candidate C3': "REJECT (close 0a)", "No model change shipped": 3000-6000 MAE +0.53 cfs worse, rising cell +2.33 worse, 54% of 949 flips got worse. TODO.md: "0a low-flow floor (REJECTED, low-leverage)".
- **Read first:** analysis/flow-state-floor-gate-findings-2026-06-18.md
- **Other documents:** analysis/flow-state-floor-methodology-2026-06-18.md, analysis/flow-state-floor-diagnostic-spec-2026-06-18.md, analysis/flow-state-floor-diagnostic-findings-2026-06-18.md, analysis/flow-state-floor-candidate-plan-2026-06-18.md
- **Data and code:** flow_state_floor_gate.mjs, ci_backtest_harness.mjs, flow_state_step1.py, flow_state_floor_diag_python.py/.csv, flow_state_floor_diag_R.R/.csv, hourly_backtest_data_v361.csv, ci_residuals_v361_multi.csv

### Phase 2 internal decomposition (behavior-neutral refactor)

- **When:** 2026-06-18
- **Status:** shipped v37.3
- **Question:** Can two pieces of internal code be pulled out without changing behavior?
- **Outcome:** The plan scopes only the model-invocation extraction and a shared data-access helper. Decomposing `validatePendingPredictions` is left out. TODO.md #9 and CHANGELOG say v37.3 shipped it as "done (partial)" and declined the rest as too risky.
- **Read first:** analysis/phase2-decomposition-plan-2026-06-18.md
- **Other documents:** none
- **Data and code:** observations.js, scheduled-update.js, sync-learning.js (app source and tests only)

### Retire the old gauge travel-time learning (System 1)

- **When:** 2026-06-18
- **Status:** shipped v37.1
- **Question:** Should the dead client-side gauge learning system be removed, accepting a small change to displayed arrival times?
- **Outcome:** The plan records the user's decision to retire it fully. Displayed arrival times shift by about 6.5% on average, and the Great Falls estimate does not change. CHANGELOG v37.1 and CLAUDE.md say it is retired.
- **Read first:** analysis/system1-retirement-plan-2026-06-18.md
- **Other documents:** none
- **Data and code:** gauge-learning.js and other app modules (app source only)

### Smoothing the bin-edge jumps in the learned correction (C45 Phase 1)

- **When:** 2026-06-17 (diagnostic) and 2026-06-18 (plan and gate)
- **Status:** shipped v37.0 (narrow low/mid version only)
- **Question:** The applied EMA correction jumps at flow-bin edges; can it be made continuous in flow without hurting accuracy?
- **Outcome:** The diagnostic found the largest jumps are sparse-cell artifacts. The plan's gate rejected full-width interpolation ("GATE RESULT (2026-06-18): REJECT") and a narrow band on all boundaries. A narrow +/-12% band on the low and mid boundaries (3k/6k/12k) only was "ACCEPT": pooled median -0.72%, MAE -1.12%, RMSE -0.60%, 25k/50k left as steps. Shipped as v37.0 (CHANGELOG, CLAUDE.md). The trend-state (Phase 2) smoothing is "NOT PURSUING", decided 2026-06-23 (TODO.md).
- **Read first:** analysis/c45-phase1-flow-interp-plan-2026-06-18.md
- **Other documents:** analysis/c45-bin-edge-diagnostic-2026-06-17.md
- **Data and code:** c45_gate.mjs, c45_gate_residuals_multi.csv, c45_gate_residuals_v3.csv, c45_gate_metrics_python/R files, c45_jump.py, ci_backtest_harness.mjs, ci_residuals_v361_multi.csv

### Documentation-accuracy sweep (v36.3)

- **When:** 2026-06-17
- **Status:** shipped v36.3
- **Question:** Fix wrong numbers and claims in the docs and three small code defects found by the science review.
- **Outcome:** Plan was audited: "substantially correct and well-scoped", 2 BLOCKER, 5 SHOULD-FIX, 4 NICE-TO-HAVE, with the code edits "behavior-preserving". CHANGELOG v36.3 (2026-06-17): "Documentation-accuracy sweep ... MINOR (documentation + health-telemetry only; no change to the GF estimation output)".
- **Read first:** analysis/docsweep-v36.3-plan-2026-06-17.md
- **Other documents:** analysis/docsweep-v36.3-plan-audit-2026-06-17.md
- **Data and code:** none named (source scope is analysis/science-review-2026-06-10.md)
- **Not established:** Whether every audit blocker was folded in was not checked.

### Travel-time relation refit plan (Wave-3 Tier-0)

- **When:** 2026-06-17
- **Status:** closed
- **Question:** Would refitting the PoR to Great Falls travel-time formula against 14 years of lag data reduce model error?
- **Outcome:** The document is a DRAFT plan, "No code until this plan is audited". CHANGELOG v36.2 says the refit was "closed as low-leverage" after diagnostics. v36.2 shipped only the documentation correction of the travel-time range. TODO.md repeats this ("travel-time refit closed low-leverage").
- **Read first:** analysis/travel-time-refit-plan-2026-06-17.md
- **Other documents:** none
- **Data and code:** hourly_backtest_data_v361.csv, fetch_hourly_backtest_data_v361.py, constants.js, shared/model.js, correction-parity.test.mjs, ensemble-parity.test.mjs

### Corrected-residual 90% confidence band (v36.1)

- **When:** 2026-06-16 to 2026-06-17
- **Status:** shipped v36.1
- **Question:** Re-derive the empirical 90% band on the corrected residual and fix its sign and asymmetry, using a production-faithful replay.
- **Outcome:** Plan (two auditors, all findings accepted) and a spec that Python and R must match within 0.01. CHANGELOG v36.1 (2026-06-17): "Corrected-residual confidence band (C2) - MINOR", band now [estimate - q95, estimate - q05]. TODO.md later flags the band as derived under conditions production never met (D21); its re-derivation is parked to spring 2027 with A8 (owner, 2026-12-10), and the "90% CI" row was removed from the inputs panel in v39.18 (A8).
- **Read first:** analysis/ci_v36.1_backtest_plan.md
- **Other documents:** analysis/ci_v361_derivation_spec.md
- **Data and code:** ci_backtest_harness.mjs, ci_residuals_v361_multi.csv, ci_residuals_v361_single.csv, hourly_backtest_data_v361.csv, fetch_hourly_backtest_data_v361.py, error_distribution_v2_python.py, ci_v361_python.csv, ci_v361_R.csv
- **Not established:** Plan header still reads "PLAN (pre-audit)" although amendments are folded in later in the file.

### Science review of the whole model (53 claims)

- **When:** 2026-06-10
- **Status:** addressed piecemeal (v35.6 to v37.0; C32 closed 2026-08-28); no single closing record
- **Question:** Which scientific claims about the app are true, overstated or wrong, after independent re-verification?
- **Outcome:** The review is "salvaged": the original run was cut off, and its 53 claims (C1 to C53) were re-verified by two adversarial verifiers. Its headline finding is that the model scored and reported is not the model users see, because the browser applies the learned correction and the server does not. Fixes were done piecemeal: v35.6 (reliability and data-integrity hardening from this review), v36.0 (closed the learning loop, C1, the headline finding), v36.1 (C2, the band), v36.2 and v36.3 (documentation claims), v36.4 (C8, C16), v37.0 (C45), and C32 closed via the 2026-08-28 scoping document. I did not find a single closing entry for the whole review.
- **Read first:** analysis/science-review-2026-06-10.md
- **Other documents:** none
- **Data and code:** backtest_comprehensive.py, backtest_comprehensive_hourly.csv, gf-characterization.test.mjs, plus app modules
- **Not established:** Whether every claim was closed or whether any remain open. I read only the top of the review.

## February to May 2026

### Widen the flow-state lookback from 2h to 6h

- **When:** 2026-05-06
- **Status:** shipped v35.0
- **Question:** The app classified almost every hour as "steady" (3 rising / 87 steady / 3 falling in production); is the 2-hour lookback too short?
- **Outcome:** Decision in the document: widen the lookback to 6 hours, threshold max(100 cfs, 2%) unchanged. On 117k hours: 2h gives 9.0/81.9/9.1 rising/steady/falling, 6h gives 19.2/44.8/36.0. CHANGELOG v35.0 (2026-05-06) confirms it shipped.
- **Read first:** analysis/flow_state_window_diagnostic.md
- **Other documents:** none
- **Data and code:** hourly_backtest_data.csv, analysis/flow_state_window_diagnostic_live.js, analysis/flow_state_window_diagnostic_backtest.js (first run from /tmp, then saved here)

### Fixing EMA learning from nowcast validation (forecast-error plan rejected)

- **When:** plan undated, audit 2026-02-26; shipped 2026-02-26
- **Status:** shipped v34.0 (forecast-learning plan rejected)
- **Question:** Make the EMA correction learn from clean errors. First plan: learn from +6h forecast errors. Second plan: fix four flaws in nowcast validation.
- **Outcome:** Forecast-learning plan was rejected by two auditors: NWS forecast inputs are a different framework than the observation-based nowcast, so it would inject NWS bias (ema_nowcast_fix_plan.md). Replacement plan audit: "APPROVE", "Proceed with implementation." CHANGELOG v34.0 (2026-02-26): validate against raw LF, cap late validations at 2.5h, server-only updates.
- **Read first:** analysis/ema_nowcast_fix_plan.md
- **Other documents:** analysis/ema_nowcast_fix_audit.md, analysis/ema_forecast_learning_plan.md
- **Data and code:** none named in analysis/
- **Not established:** The forecast-learning plan has no date or status line; "rejected" comes from the nowcast fix plan's own text. The audit lists two MODERATE findings; I did not trace their handling.

### Seven-approach horse race for the Great Falls estimate

- **When:** 2026-02-20
- **Status:** shipped v30.0
- **Question:** Which of seven ways of estimating Great Falls flow is best out of sample?
- **Outcome:** Python and R agree on the winner, `5_ef_dominant`. The recommendation is to "Proceed with Approach 5 implementation as v30.0". CHANGELOG v30.0 says the logistic Edwards Ferry weight ramp replaced the flat step and gave an OOS RMSE of 1,907 cfs.
- **Read first:** analysis/horserace_v2_audit.md
- **Other documents:** none
- **Data and code:** horserace_v2_python.py, horserace_v2_R.R, horserace_v2_python.csv, horserace_v2_R.csv, hourly_backtest_data.csv, tributary_hourly_data.csv

### Ceiling and decay grid search on 117k hourly rows: keep settings

- **When:** 2026-02-19
- **Status:** closed
- **Question:** Do the soft-ceiling (120%) and decay cap (0.50) chosen earlier still hold on the expanded 117,704-row hourly dataset?
- **Outcome:** Independent audit, Python and R agree exactly on all 25 configs. "Do NOT change v29.0's ceiling or decay parameters"; "VERDICT: APPROVED" (backtest_117k_audit.md). No later change found. CHANGELOG v28.0 logs the original grid search that set these values (25 configs on 42,837 hourly pairs); this re-run on 117,704 rows has no CHANGELOG entry of its own.
- **Read first:** analysis/backtest_117k_audit.md
- **Other documents:** none
- **Data and code:** backtest_117k.py, backtest_117k_R.R, backtest_117k_hourly_python.csv, backtest_117k_hourly_R.csv
- **Not established:** Nothing in TODO.md or CLAUDE.md mentions this audit by name. (The ceiling and decay date from v28.0; v29.0 was released the same day, 2026-02-19.)

### Audit of the 0.80 Searcy travel-time factor

- **When:** 2026-02-19
- **Status:** closed
- **Question:** Can cross-correlation analysis validate the 0.80 travel-time correction factor?
- **Outcome:** "KEEP current 0.80; pursue event-based validation if needed". The method is valid only at high flows, and the fit has R^2=0.11. The document says "No change to the app is warranted". It is not mentioned in TODO.md, CLAUDE.md or CHANGELOG. CHANGELOG v20 shows the 0.80 factor came from earlier work.
- **Read first:** analysis/travel_time_audit.md
- **Other documents:** none
- **Data and code:** validate_travel_time_python.py, validate_travel_time_R.R, validate_travel_time_python.csv, validate_travel_time_R.csv, hourly_backtest_data.csv
- **Not established:** Whether the "event-based validation" it suggested was ever done.

### Edwards Ferry power-law refit audit

- **When:** 2026-02-19
- **Status:** closed
- **Question:** Do the 117k-row hourly data justify changing the Edwards Ferry power-law parameters?
- **Outcome:** "VERDICT: APPROVED". "Do NOT change v29.0's power-law parameters." Autocorrelation is present but does not bias the estimates. CLAUDE.md still lists 126×EF^2.46 and 160×EF^2.36.
- **Read first:** analysis/powerlaw_refit_audit.md
- **Other documents:** none
- **Data and code:** refit_powerlaw_hourly.py, refit_powerlaw_hourly_R.R, powerlaw_refit_python.csv, powerlaw_refit_R.csv

### Data verification: duplicate rows and weight provenance

- **When:** 2026-02-18
- **Status:** shipped v24.16
- **Question:** Are the primary Edwards Ferry datasets and flow weights correct and reproducible?
- **Outcome:** It found "two critical issues": duplicate rows (10,434 rows for 5,220 dates) and flow-weight numbers with no provenance. It lists the fixes needed, including the ~126/2.46 power-law coefficients. The report says both issues were "identified, documented, and corrected". CHANGELOG v24.16 (2026-02-18) records the fix: the primary dataset deduplicated (10,434 to 5,220 rows), the Edwards Ferry model recalibrated to 126×EF^2.46, the cold-water model to 160×EF^2.36, and the flow weights set to 10 to 50%.
- **Read first:** analysis/verification_report.md
- **Other documents:** none
- **Data and code:** ef_lf_daily_longterm.csv, ef_lf_temp_merged.csv, flow_weight_optimization_realistic.csv, ice_data_raw.csv, verify_data_python.py, verify_analysis_R.R, optimize_flow_weights.py, fetch_ef_longterm.py
- **Not established:** Whether every other correction listed in the report was applied. TODO.md and CLAUDE.md hold no entry for this report.

## Appendix: every loose data and code file in this folder

Made by a search for each file name in the documents of this folder and of its subfolders, in `CLAUDE.md`, `README.md`, `TODO.md`, the technical appendix and the changelog, and in the loose scripts. "Named in" lists up to four documents; "also in scripts" lists loose scripts that mention the file (for a data file, usually the script that writes or reads it). A file that no document names is marked "in no document"; that does not mean it is unused.

| File | Named in (documents) | Also in scripts |
|---|---|---|
| `analyze_error_distribution_R.R` | **in no document** |  |
| `analyze_error_distribution_python.py` | **in no document** |  |
| `analyze_ice_and_ef.py` | `verification_report.md` |  |
| `approach_backtest_results.csv` | **in no document** | `backtest_approaches.py` |
| `backtest_117k.py` | `backtest_117k_audit.md`, `cap_study_2026-11-26/PLAN.md`, `cap_study_2026-11-26/PLAN_AUDIT.md` |  |
| `backtest_117k_R.R` | `backtest_117k_audit.md` |  |
| `backtest_117k_hourly_R.csv` | `backtest_117k_audit.md` | `backtest_117k_R.R` |
| `backtest_117k_hourly_python.csv` | `backtest_117k_audit.md`, `cap_study_2026-11-26/PLAN.md`, `cap_study_2026-11-26/PLAN_v1.md` | `backtest_117k.py` |
| `backtest_approaches.py` | `src/assets/tech-appendix.md` |  |
| `backtest_comprehensive.py` | `science-review-2026-06-10.md`, `cap_study_2026-11-26/PLAN.md`, `cap_study_2026-11-26/PLAN_AUDIT.md`, `cap_study_2026-11-26/PLAN_v1.md` and 1 more |  |
| `backtest_comprehensive_R.R` | **in no document** |  |
| `backtest_comprehensive_combined.csv` | `cap_study_2026-11-26/PLAN.md`, `cap_study_2026-11-26/PLAN_AUDIT.md`, `cap_study_2026-11-26/PLAN_v1.md` | `backtest_comprehensive.py` |
| `backtest_comprehensive_daily.csv` | **in no document** | `backtest_comprehensive.py`, `backtest_comprehensive_R.R` |
| `backtest_comprehensive_daily_R.csv` | **in no document** | `backtest_comprehensive_R.R` |
| `backtest_comprehensive_hourly.csv` | `science-review-2026-06-10.md` | `backtest_comprehensive.py`, `backtest_comprehensive_R.R` |
| `backtest_comprehensive_hourly_R.csv` | **in no document** | `backtest_comprehensive_R.R` |
| `backtest_delta_cap.py` | `cap_study_2026-11-26/PLAN.md`, `cap_study_2026-11-26/PLAN_AUDIT.md`, `cap_study_2026-11-26/PLAN_v1.md`, `lf_rule_study_2026-11-28/FACTS.md` | `verify_backtest_delta_cap.py` |
| `backtest_delta_cap_R.R` | `lf_rule_study_2026-11-28/FACTS.md` |  |
| `backtest_delta_cap_results.csv` | `lf_rule_study_2026-11-28/FACTS.md` | `backtest_delta_cap.py` |
| `below_por_event_census.csv` | `ef-divergence-gate-plan-v3-2026-07-20.md`, `creek_look_2026-11-27/FACTS.md` | `census_below_por_events.py` |
| `bin-reset-2026-11-10-12000-25000-steady.json` | `cap-mechanism-map-2026-11-10.md`, `version_review_2026-11-28/FACTS.md`, `TODO.md` |  |
| `build_outlier_replay_fixture.mjs` | **in no document** |  |
| `c45_gate.mjs` | `anomaly-gate-rework-plan-2026-11-09.md`, `c45-phase1-flow-interp-plan-2026-06-18.md`, `decision-brief-A5-A8-2026-11-10.md`, `flow-state-floor-methodology-2026-06-18.md` and 7 more |  |
| `c45_gate_metrics_R.R` | **in no document** |  |
| `c45_gate_metrics_R.csv` | **in no document** | `c45_gate_metrics_R.R` |
| `c45_gate_metrics_R.json` | **in no document** | `c45_gate_metrics_R.R` |
| `c45_gate_metrics_nb_R.R` | **in no document** |  |
| `c45_gate_metrics_nb_R.json` | **in no document** | `c45_gate_metrics_nb_R.R` |
| `c45_gate_metrics_nb_python.json` | **in no document** | `c45_gate_metrics_nb_python.py` |
| `c45_gate_metrics_nb_python.py` | **in no document** |  |
| `c45_gate_metrics_python.json` | **in no document** | `c45_gate_metrics_python.py` |
| `c45_gate_metrics_python.py` | **in no document** |  |
| `c45_gate_metrics_v3_R.R` | **in no document** |  |
| `c45_gate_metrics_v3_R.json` | **in no document** | `c45_gate_metrics_v3_R.R` |
| `c45_gate_metrics_v3_python.json` | **in no document** | `c45_gate_metrics_v3_python.py` |
| `c45_gate_metrics_v3_python.py` | **in no document** |  |
| `c45_gate_residuals_multi.csv` | `c45-phase1-flow-interp-plan-2026-06-18.md` | `c45_gate_metrics_R.R`, `c45_gate_metrics_python.py` |
| `c45_gate_residuals_nb.csv` | **in no document** | `c45_gate_metrics_nb_R.R`, `c45_gate_metrics_nb_python.py` |
| `c45_gate_residuals_v3.csv` | `c45-phase1-flow-interp-plan-2026-06-18.md` | `c45_gate_metrics_v3_R.R`, `c45_gate_metrics_v3_python.py` |
| `census_below_por_events.py` | `ef-divergence-gate-plan-v2-external-review-2026-07-20.md`, `ef-divergence-gate-plan-v3-2026-07-20.md`, `v38_gate_verdict_2026-07-20.md`, `creek_look_2026-11-27/FACTS.md` |  |
| `ci_backtest_harness.mjs` | `anomaly-gate-rework-plan-2026-11-09.md`, `c45-phase1-flow-interp-plan-2026-06-18.md`, `ci_v36.1_backtest_plan.md`, `ef-divergence-gate-plan-2026-07-20.md` and 20 more | `c45_gate.mjs`, `flow_state_floor_gate.mjs`, `multipending_gate.mjs` and 1 more |
| `ci_corrected_residuals_R.R` | **in no document** |  |
| `ci_corrected_residuals_python.py` | `ci_v36.1_backtest_plan.md` |  |
| `ci_residuals_v361_multi.csv` | `ci_v361_derivation_spec.md`, `flow-state-floor-diagnostic-findings-2026-06-18.md`, `flow-state-floor-diagnostic-spec-2026-06-18.md`, `replay_lag_2026-11-17/PLAN.md` and 1 more | `ci_corrected_residuals_R.R`, `ci_corrected_residuals_python.py`, `ci_v361_coverage.py` and 4 more |
| `ci_residuals_v361_single.csv` | `ci_v361_derivation_spec.md`, `replay_lag_2026-11-17/PLAN_AUDIT.md`, `replay_lag_2026-11-17/README.md` | `ci_corrected_residuals_R.R`, `ci_corrected_residuals_python.py`, `ci_v361_coverage.py` |
| `ci_v361_FINAL_table.js` | **in no document** |  |
| `ci_v361_FINAL_table.json` | **in no document** |  |
| `ci_v361_R.csv` | `ci_v36.1_backtest_plan.md`, `ci_v361_derivation_spec.md` | `ci_corrected_residuals_R.R` |
| `ci_v361_R_rolling.csv` | **in no document** | `ci_corrected_residuals_R.R` |
| `ci_v361_R_sensitivity.csv` | **in no document** | `ci_corrected_residuals_R.R` |
| `ci_v361_R_single.csv` | **in no document** | `ci_corrected_residuals_R.R` |
| `ci_v361_coverage.py` | **in no document** |  |
| `ci_v361_python.csv` | `ci_v36.1_backtest_plan.md`, `ci_v361_derivation_spec.md` | `ci_corrected_residuals_python.py` |
| `ci_v361_python_rolling.csv` | `ci_v361_derivation_spec.md` | `ci_corrected_residuals_python.py` |
| `ci_v361_python_sensitivity.csv` | `ci_v361_derivation_spec.md` | `ci_corrected_residuals_python.py` |
| `ci_v361_python_single.csv` | `ci_v361_derivation_spec.md` | `ci_corrected_residuals_python.py` |
| `ef_high_flow_test_R.csv` | **in no document** | `test_ef_high_flow_weight.R` |
| `ef_high_flow_test_python.csv` | **in no document** | `test_ef_high_flow_weight.py` |
| `ef_lf_comparison.csv` | `verification_report.md` | `analyze_ice_and_ef.py` |
| `ef_lf_daily_longterm.csv` | `verification_report.md`, `lf_rule_study_2026-11-28/FACTS.md` | `backtest_approaches.py`, `backtest_comprehensive.py`, `backtest_comprehensive_R.R` and 11 more |
| `ef_lf_temp_merged.csv` | `verification_report.md`, `CLAUDE.md` | `verify_analysis_R.R`, `verify_data_python.py` |
| `ef_lf_with_temp.csv` | `verification_report.md` | `fetch_ef_longterm.py`, `verify_data_python.py` |
| `error_distribution_R.csv` | **in no document** | `analyze_error_distribution_R.R` |
| `error_distribution_python.csv` | **in no document** | `analyze_error_distribution_python.py` |
| `error_distribution_v2_R.R` | **in no document** |  |
| `error_distribution_v2_R.csv` | **in no document** | `error_distribution_v2_R.R` |
| `error_distribution_v2_python.csv` | **in no document** | `error_distribution_v2_python.py` |
| `error_distribution_v2_python.py` | `ci_v36.1_backtest_plan.md` |  |
| `fetch_ef_longterm.py` | `verification_report.md` |  |
| `fetch_hourly_backtest_data.py` | `ci_v36.1_backtest_plan.md` | `backtest_comprehensive.py`, `fetch_hourly_backtest_data_v361.py` |
| `fetch_hourly_backtest_data_v361.py` | `ef-divergence-gate-plan-2026-07-20.md`, `flow-state-floor-diagnostic-spec-2026-06-18.md`, `multipending-learning-backtest-plan-2026-06-19.md`, `travel-time-refit-plan-2026-06-17.md` and 2 more | `fetch_hourly_backtest_data_v38.py` |
| `fetch_hourly_backtest_data_v38.py` | `ef-divergence-gate-plan-v2-2026-07-20.md`, `ef-divergence-gate-plan-v3-2026-07-20.md`, `rising-limb-travel-backtest-plan-2026-11-10.md`, `clock_study_2026-11-27/FACTS.md` |  |
| `fetch_ice_data.py` | `verification_report.md` |  |
| `flow_state_floor_diag_R.R` | **in no document** |  |
| `flow_state_floor_diag_R.csv` | **in no document** | `flow_state_floor_diag_R.R` |
| `flow_state_floor_diag_python.csv` | **in no document** | `flow_state_floor_diag_python.py` |
| `flow_state_floor_diag_python.py` | **in no document** |  |
| `flow_state_floor_gate.mjs` | `anomaly-gate-rework-plan-2026-11-09.md`, `flow-state-floor-gate-findings-2026-06-18.md`, `version_review_2026-11-28/FACTS.md`, `TODO.md` and 1 more |  |
| `flow_state_floor_gate_metrics_R.csv` | **in no document** |  |
| `flow_state_floor_gate_metrics_python.csv` | **in no document** |  |
| `flow_state_floor_residuals_base.csv` | **in no document** | `flow_state_floor_gate.mjs` |
| `flow_state_floor_residuals_c3.csv` | **in no document** | `flow_state_floor_gate.mjs` |
| `flow_state_step1.R` | **in no document** |  |
| `flow_state_step1.py` | `flow-state-floor-diagnostic-spec-2026-06-18.md` | `flow_state_floor_diag_python.py` |
| `flow_state_step1_R.csv` | **in no document** | `flow_state_step1.R` |
| `flow_state_step1_python.csv` | **in no document** | `flow_state_step1.py` |
| `flow_state_window_diagnostic_backtest.js` | `flow_state_window_diagnostic.md` |  |
| `flow_state_window_diagnostic_live.js` | `flow_state_window_diagnostic.md` |  |
| `flow_weight_optimization.csv` | `verification_report.md` | `optimize_flow_weights.py` |
| `flow_weight_optimization_realistic.csv` | `verification_report.md` | `optimize_flow_weights.py`, `verify_data_python.py` |
| `gradient_weights_117k_R.csv` | **in no document** | `optimize_gradient_weights_117k_R.R` |
| `gradient_weights_117k_R_summary.txt` | **in no document** | `optimize_gradient_weights_117k_R.R` |
| `gradient_weights_117k_python.csv` | **in no document** | `optimize_gradient_weights_117k.py` |
| `gradient_weights_R.csv` | **in no document** | `optimize_gradient_weights.R` |
| `gradient_weights_hourly_R.csv` | **in no document** | `optimize_gradient_weights_hourly.R` |
| `gradient_weights_hourly_python.csv` | **in no document** | `optimize_gradient_weights_hourly.py` |
| `gradient_weights_hourly_v2_R.csv` | **in no document** | `optimize_gradient_weights_hourly_v2.R`, `optimize_gradient_weights_hourly_v2_verify.R` |
| `gradient_weights_hourly_v2_python.csv` | **in no document** | `optimize_gradient_weights_hourly_v2.py`, `optimize_gradient_weights_hourly_v2_verify.R` |
| `gradient_weights_python.csv` | **in no document** | `optimize_gradient_weights.py` |
| `horserace_v2_R.R` | `src/assets/tech-appendix.md` |  |
| `horserace_v2_R.csv` | **in no document** | `horserace_v2_R.R` |
| `horserace_v2_python.csv` | **in no document** | `horserace_v2_python.py` |
| `horserace_v2_python.py` | `src/assets/tech-appendix.md` |  |
| `hourly_backtest_data.csv` | `ci_v36.1_backtest_plan.md`, `flow_state_window_diagnostic.md`, `horserace_v2_audit.md`, `travel_time_audit.md` and 2 more | `analyze_error_distribution_R.R`, `analyze_error_distribution_python.py`, `backtest_117k.py` and 29 more |
| `hourly_backtest_data_v361.csv` | `ci_v36.1_backtest_plan.md`, `ef-divergence-gate-plan-2026-07-20.md`, `ef-divergence-gate-plan-v2-2026-07-20.md`, `ef-divergence-gate-plan-v3-2026-07-20.md` and 16 more | `c45_gate.mjs`, `census_below_por_events.py`, `ci_backtest_harness.mjs` and 8 more |
| `hourly_backtest_data_v38.PROVENANCE.txt` | `rising-limb-travel-backtest-plan-2026-11-10.md`, `por_revision_and_wave_2026-11-22/PLAN_AUDIT.md` | `fetch_hourly_backtest_data_v38.py` |
| `hourly_backtest_data_v38.csv` | `decision-brief-A5-A8-2026-11-10.md`, `ef-divergence-gate-plan-2026-07-20.md`, `ef-divergence-gate-plan-v2-2026-07-20.md`, `ef-divergence-gate-plan-v3-2026-07-20.md` and 6 more | `census_below_por_events.py`, `fetch_hourly_backtest_data_v38.py`, `lf_residual_advisory_backtest.py` and 2 more |
| `ice_data_raw.csv` | `verification_report.md` | `analyze_ice_and_ef.py`, `fetch_ice_data.py`, `verify_data_python.py` |
| `ice_stage_discharge.csv` | `verification_report.md` | `fetch_ice_data.py` |
| `lf_floor_horserace.R` | **in no document** |  |
| `lf_floor_horserace.py` | `lf_rule_study_2026-11-28/FACTS.md` |  |
| `lf_floor_horserace_R.csv` | `lf_rule_study_2026-11-28/FACTS.md` | `lf_floor_horserace.R` |
| `lf_floor_horserace_python.csv` | `lf_rule_study_2026-11-28/FACTS.md` | `lf_floor_horserace.py` |
| `lf_residual_advisory_backtest.py` | `lf-residual-advisory-plan-2026-07-23.md` |  |
| `lf_residual_advisory_backtest_R.R` | `lf-residual-advisory-plan-2026-07-23.md`, `src/assets/CHANGELOG.md` |  |
| `lf_residual_advisory_backtest_R.csv` | **in no document** | `lf_residual_advisory_backtest_R.R` |
| `lf_residual_advisory_backtest_results.csv` | **in no document** | `lf_residual_advisory_backtest.py` |
| `multipending_gate.mjs` | `decision-brief-A5-A8-2026-11-10.md`, `multipending-learning-backtest-plan-2026-06-19.md`, `multipending-learning-findings-2026-06-19.md`, `TODO.md` |  |
| `multipending_metrics_R.R` | **in no document** |  |
| `multipending_metrics_R.csv` | **in no document** | `multipending_metrics_R.R` |
| `multipending_metrics_python.csv` | **in no document** | `multipending_metrics_python.py` |
| `multipending_metrics_python.py` | **in no document** |  |
| `multipending_residuals.csv` | **in no document** | `multipending_gate.mjs`, `multipending_metrics_R.R`, `multipending_metrics_python.py` |
| `optimize_flow_weights.py` | `verification_report.md` |  |
| `optimize_gradient_weights.R` | **in no document** |  |
| `optimize_gradient_weights.py` | **in no document** | `optimize_gradient_weights_hourly.py` |
| `optimize_gradient_weights_117k.py` | **in no document** |  |
| `optimize_gradient_weights_117k_R.R` | **in no document** |  |
| `optimize_gradient_weights_hourly.R` | **in no document** |  |
| `optimize_gradient_weights_hourly.py` | **in no document** |  |
| `optimize_gradient_weights_hourly_v2.R` | **in no document** |  |
| `optimize_gradient_weights_hourly_v2.py` | **in no document** |  |
| `optimize_gradient_weights_hourly_v2_verify.R` | **in no document** |  |
| `powerlaw_refit_R.csv` | `powerlaw_refit_audit.md` | `refit_powerlaw_hourly_R.R` |
| `powerlaw_refit_python.csv` | `powerlaw_refit_audit.md` | `refit_powerlaw_hourly.py` |
| `refit_powerlaw_hourly.py` | `powerlaw_refit_audit.md`, `src/assets/tech-appendix.md` |  |
| `refit_powerlaw_hourly_R.R` | `powerlaw_refit_audit.md` |  |
| `science-review-2026-06-10-claims.json` | **in no document** |  |
| `snapshot-2026-11-10-gf.json` | `pulse-audit-2026-10/PLAN.md`, `version_review_2026-11-28/FACTS.md`, `version_review_2026-11-28/PART3_AUDIT.md`, `version_review_2026-11-28/PLAN_AUDIT.md` and 1 more | `build_outlier_replay_fixture.mjs` |
| `snapshot-2026-11-10-validation-failures.json` | `pulse-audit-2026-10/PLAN.md` | `build_outlier_replay_fixture.mjs` |
| `spot_check_hourly_backtest.py` | **in no document** |  |
| `test_ef_high_flow_weight.R` | **in no document** |  |
| `test_ef_high_flow_weight.py` | **in no document** |  |
| `tributary_hourly_data.csv` | `horserace_v2_audit.md` | `horserace_v2_R.R`, `horserace_v2_python.py`, `validate_tributary_timing_R.R` and 1 more |
| `v29_verify_R_script.R` | **in no document** |  |
| `v29_verify_backtest.py` | **in no document** |  |
| `v38_gate_harness.mjs` | `decision-brief-A5-A8-2026-11-10.md`, `ef-divergence-gate-plan-v3-2026-07-20.md`, `rising-limb-travel-backtest-plan-2026-11-10.md`, `v38_gate_verdict_2026-07-20.md` and 2 more | `v38_gate_metrics.py` |
| `v38_gate_metrics.py` | `v38_gate_audit_2026-07-20.md`, `v38_gate_verdict_2026-07-20.md` | `lf_residual_advisory_backtest.py` |
| `v38_gate_results.json` | `v38_gate_audit_2026-07-20.md` | `v38_gate_metrics.py` |
| `v38_headline_R_multi.csv` | **in no document** |  |
| `v38_headline_R_single.csv` | **in no document** |  |
| `v38_headline_metrics.R` | **in no document** |  |
| `v38_headline_python_multi.csv` | **in no document** |  |
| `v38_headline_python_single.csv` | **in no document** |  |
| `v38_pending_multi.csv` | **in no document** |  |
| `v38_pending_single.csv` | **in no document** |  |
| `v38_residuals_multi.csv` | `v38_gate_audit_2026-07-20.md` |  |
| `v38_residuals_single.csv` | `lf-residual-advisory-plan-2026-07-23.md`, `v38_gate_audit_2026-07-20.md` | `lf_residual_advisory_backtest.py`, `lf_residual_advisory_backtest_R.R` |
| `v38_summary_multi.json` | **in no document** |  |
| `v38_summary_single.json` | `v38_gate_audit_2026-07-20.md` |  |
| `validate_ef_lag_R.R` | **in no document** |  |
| `validate_ef_lag_R.csv` | **in no document** | `validate_ef_lag_R.R` |
| `validate_ef_lag_python.csv` | **in no document** | `validate_ef_lag_python.py` |
| `validate_ef_lag_python.py` | `clock_study_2026-11-27/FACTS.md` |  |
| `validate_travel_time_R.R` | `travel_time_audit.md` |  |
| `validate_travel_time_R.csv` | `travel_time_audit.md` | `validate_travel_time_R.R` |
| `validate_travel_time_python.csv` | `travel_time_audit.md` | `validate_travel_time_python.py` |
| `validate_travel_time_python.py` | `travel_time_audit.md`, `clock_study_2026-11-27/FACTS.md` |  |
| `validate_tributary_timing_R.R` | **in no document** |  |
| `validate_tributary_timing_R.csv` | **in no document** | `validate_tributary_timing_R.R` |
| `validate_tributary_timing_python.csv` | **in no document** | `validate_tributary_timing_python.py` |
| `validate_tributary_timing_python.py` | **in no document** |  |
| `verify_analysis_R.R` | `verification_report.md` |  |
| `verify_backtest_delta_cap.py` | `lf_rule_study_2026-11-28/FACTS.md` |  |
| `verify_data_python.py` | `verification_report.md` |  |
| `verify_results_R.csv` | **in no document** | `verify_analysis_R.R` |
| `verify_results_python.csv` | **in no document** | `verify_data_python.py` |
| `verify_results_python_full.json` | **in no document** | `verify_data_python.py` |

178 loose data and code files; 48 of them are named in no document and no loose script.
