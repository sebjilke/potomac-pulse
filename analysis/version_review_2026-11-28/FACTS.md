# Version review fact sheet (written 2026-11-28)

Facts only, each with a source (file and line, or commit hash). No conclusions, no recommendations. What could not be verified is in section 9.

Conventions.
- All paths are relative to the repository root `/Users/sebjilke/Desktop/PotomacPulse`.
- "Release" = the commit that bumped the version (matching method in section 1).
- Dashes inside quotations were normalised to plain hyphens.
- Nothing in this fact sheet was run against the database or network. Tests were not run by me.
- Sources read: `git log`, `git show`, `git diff` (read-only); `src/assets/CHANGELOG.md`; `CLAUDE.md`; `src/assets/tech-appendix.md`; `README.md`; `TODO.md`; the `analysis/` folder; the handoff files on disk in `.claude/` (not in git: `git ls-files .claude` returns nothing).

## 1. The release table, v35.0 to v39.16

How releases were matched to commits. For each version, the first commit in `git log --reverse` order whose subject begins with the version label (`vX.Y`, or `chore: bump to vX.Y` for v35.6). Two exceptions: for v39.9 and v39.10 the first commit with that label is a plan-only commit (`70dcde7`, `cf3822a`, "no code change"); the code commits `111624c` and `98e2c93` are used instead. There is no v38 release: the CHANGELOG row for v39.0 says "'v38' is skipped because the docs already use that label for the failed estimator gate (`analysis/v38_gate_verdict_2026-07-20.md`)". Version v35.4 has no row in `src/assets/CHANGELOG.md`; it has one in `README.md` line 223.

Dates. The first date is the CHANGELOG row date; where the commit date (`git log --date=short`, committer zone UTC-4/-5) differs it is given in brackets. Hours of release inside a day are not recorded in the notes, except where section 7 gives them.

Follow-up commits that carry the same version label and are NOT the release commit: v37.16: `528bef2`, `8258e95`, `9a4d190`, `e44036a` (docs) and `f606f2f` (chore, reset of forecast accuracy); v37.18/v37.19: `7727e7a`, `34bec22` (code fixes after verification); v39.1: `5d796ba` (test fix after the first Netlify build failed; stale-cache-fix-plan-2026-11-10.md line 291: "The first push of v39.1 (932d24d) failed in Netlify's build; the live site stayed on v39.0"); v39.9: `62846c3` (test fix, "it failed the Netlify build"), `369ff87`, `a7ed387` (display follow-ups); v39.11: `962e71e` (tests ignore ambient USGS key, "the first v39.11 build failed on Netlify").

`SERVER_VERSION`: the constant first appears in v39.2 (`git log -S SERVER_VERSION -- netlify/functions/scheduled-update.js` returns only `f760635` and `a25ad2b`). At HEAD it is `const SERVER_VERSION = 'v39.16';` at `netlify/functions/scheduled-update.js:2363`. Before v39.2 no such constant exists (value shown as "none"). Between releases it can lag the site version because it is only bumped when the server changes (the CHANGELOG rows for v39.3 to v39.5 say "`SERVER_VERSION` stays v39.2").

Touch codes: E = the estimate itself (number computed from the same inputs); L = learning (what the corrections learn, when, how fast); S = scoring (what the accuracy line counts, the truth, flags); D = data path (service, caching, freshness); V = display only; G = logging only. The codes are my reading of the notes plus, from v37.0 on, of the diffs in section 2. "none" = refactor with no effect stated.

| Version | Date | Commit | MAJOR / MINOR | Server / client | What changed (CHANGELOG, CLAUDE.md, tech-appendix) | Touches |
|---|---|---|---|---|---|---|
| v35.0 | 2026-05-06 | `9118c31` | MAJOR (row says "MAJOR bump") | both; `SERVER_VERSION` after: none (constant not yet defined) | Flow-state lookback widened from 2 h to 6 h of Point of Rocks (PoR) history. "all `gf_correction_bin` rows were wiped along with `gf_prediction:pending`, the shadow leaderboard, and the contaminated learning fields in `gf_metadata` (health stats preserved)". Side effect stated: rise rate now smoothed over 6 h. | E L |
| v35.1 | 2026-05-23 | `ad56d4f` | not stated in row (MINOR by number) | both; `SERVER_VERSION` after: none (constant not yet defined) | Hierarchical correction fallback: a flow-bin x state with under 5 observations falls back to pooled other states, then the adjacent bin, then 0, with linear blend weight = count/5. "Read-side only; no changes to server validation or EMA learning." | E |
| v35.2 | 2026-05-23 | `4646aaa` | not stated (MINOR by number) | both; `SERVER_VERSION` after: none (constant not yet defined) | Validation accuracy chart on the Learning tab; the cron stores predicted-vs-actual pairs at each validation; 7-day chart. | V G |
| v35.3 | 2026-05-23 | `8635d16` | not stated (MINOR by number) | client (docs); `SERVER_VERSION` after: none (constant not yet defined) | How It Works tab and Technical Appendix reorganised. "No estimation logic changes." | V |
| v35.4 | (not in CHANGELOG) (commit 2026-05-27) | `ca86942` | not stated; row missing from CHANGELOG.md, present in README.md line 223 | both; `SERVER_VERSION` after: none (constant not yet defined) | Shadow-model horse race (LF Feedback, Online Regression, Kalman) moved from the browser to the server cron "to eliminate selection bias"; leaderboard reset on first server-side round. Scores the shadow models only. | S (shadow leaderboard only) |
| v35.5 | 2026-06-01 | `3f5a33e` | not stated (MINOR by number) | both (files: shared/model.js, history.js, great-falls.js, rise-rate-robust.mjs); `SERVER_VERSION` after: none (constant not yet defined) | Client flow-state and graph robustness: rise rate takes current and 6 h-ago PoR readings by median over a window, needs at least 3 recent points and a 3 to 9 h baseline, else NWS trend; history kept sorted; only impossible values (>500,000 cfs) rejected. "server-side data and learning were unaffected". | E (browser side) V |
| v35.6 | 2026-06-16 | `e50d650` | not stated (commit "chore: bump to v35.6") | both; `SERVER_VERSION` after: none (constant not yet defined) | Wave 1 reliability: C20 Netlify deploys gated on `npm test`; C24 three forecast baselines now stored; C12 learning deadlock fixed and learning made idempotent by claiming (deleting) the validated row before learning; C13a write-path validation; C49 stops fabricating a stage. "No change to the GF estimate". | L D S |
| v36.0 | 2026-06-16 | `ab2298d` | MAJOR | both; `SERVER_VERSION` after: none (constant not yet defined) | "Closed the learning loop (C1)". Server and browser now subtract the learned bin correction after the ensemble and after the 120% ceiling (`corrected = raw - correction`, shared `applyGFCorrection`); EMA learns on the RAW residual; the headline accuracy "now scores the CORRECTED residual, prequentially"; server becomes sole prediction writer; bins carried over "without reset". | E L S |
| v36.1 | 2026-06-17 | `e165734` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Corrected-residual 90% band: sign-aware, asymmetric `[estimate - q95, estimate - q05]`, table re-derived on 126,916 hourly observations. "the point estimate is unchanged". | V |
| v36.2 | 2026-06-17 | `19e310e` | MINOR | client (docs/display); `SERVER_VERSION` after: none (constant not yet defined) | Travel-time documentation: displayed PoR to GF range corrected from "19-33h" to about 5 h to about 50 h. "docs/display only; no estimation-logic change". | V |
| v36.3 | 2026-06-17 | `c7c8fa8` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Documentation sweep plus health telemetry (`computeRunHealth`, `correlationCount` sentinel removed). "no change to the GF estimation output". | V G |
| v36.4 | 2026-06-18 | `cfb0867` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Server travel-time parity: server now iterates PoR to GF travel time up to 3 times to PoR-self-consistency and uses the robust historic-reading pick, as the browser does; server PoR history 48 h to 72 h. "Normal/high steady flow is bit-identical to v36.3 (frozen golden test)... the low-flow validated estimate does shift ... and the sparse low-flow EMA bins re-learn against it." | E L S (GF to LF travel time sets the scoring due time, see section 2) |
| v37.0 | 2026-06-18 | `cf8935a` | MAJOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Flow-edge correction smoothing: within +/-12% flow of 3,000/6,000/12,000 cfs the applied correction ramps in log-flow between adjacent bins; 25,000/50,000 stay steps; learning unchanged. Note says: "the accuracy series has a discontinuity at the v36 to v37 boundary - a methodology change, not a model regression." | E |
| v37.1 | 2026-06-18 | `8062113` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Retired the legacy "System 1" per-gauge travel-time learning; it had multiplied 15 frozen factors (mean 0.935) into the DISPLAYED per-gauge travel and arrival times. "GF estimate unchanged". | V |
| v37.2 | 2026-06-18 | `2ab3999` | MINOR | server; `SERVER_VERSION` after: none (constant not yet defined) | Healthchecks `/fail` ping fires when the USGS fetch fails (the failure path now `throw`s instead of returning silently). | G |
| v37.3 | 2026-06-18 (commit 2026-06-19) | `8b72402` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Phase 2 internal decomposition: `computeGFEstimate()` extracted in the browser; server data-access helper `shared/observations.js` replaces about 21 inline Supabase calls. "behavior-neutral". | none (refactor) |
| v37.4 | 2026-06-19 | `3387c52` | MINOR | client; `SERVER_VERSION` after: none (constant not yet defined) | Render-path event bus replaces 6 setter callbacks; the 4 s NWS render gate in `fetch.js` removed (the card now renders without waiting for NWS and re-renders when NWS arrives). "no estimate-output change". | V |
| v37.5 | 2026-06-19 | `310f658` | MINOR | server (sync-learning.js); `SERVER_VERSION` after: none (constant not yet defined) | `loadGFLearningData` SELECTs run in parallel (`Promise.all`); shaves "~100-400ms off the cold-load critical path". "Behavior preserved exactly". A docs-only JSDoc commit 22476c4 lies between v37.4 and v37.5. | D (speed of the learning load) |
| v37.6 | 2026-06-19 | `6da07aa` | MINOR | client; `SERVER_VERSION` after: none (constant not yet defined) | Learning-data backup export button (admin). | V |
| v37.7 | 2026-06-21 | `81ec475` | MINOR | client; `SERVER_VERSION` after: none (constant not yet defined) | Admin "System Diagnostics" panel (display of existing counters). | V |
| v37.8 | 2026-06-21 | `ecf71b0` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Admin audit log: PIN-gated resets append `audit_log` rows; `endpoint=audit-log`; stale hardcoded `resetReason` replaced by `manual_admin_reset`. | G |
| v37.9 | 2026-06-22 (commit 2026-06-23) | `3294558` | MINOR | both (server writes; client files unchanged); `SERVER_VERSION` after: none (constant not yet defined) | Hard-flagged validations append a `validation_failure` row. "no model/learning/accuracy/estimate change". | G |
| v37.10 | 2026-06-23 | `ef8d8b5` | MINOR | client; `SERVER_VERSION` after: none (constant not yet defined) | Service worker added (vite-plugin-pwa). Two StaleWhileRevalidate runtime routes: `pp-api` (sync-learning GETs) and `pp-data` (cross-origin USGS-via-proxy, NWS), maxEntries 32, TTL 1 d / 6 h. "In-browser verification ... is a pending manual gap." | D |
| v37.11 | 2026-06-23 | `77cb598` | MINOR | client (CSS); `SERVER_VERSION` after: none (constant not yet defined) | Mobile sidebar scrolling. | V |
| v37.12 | 2026-07-13 (commit 2026-07-14) | `98cdd75` | MINOR | client; `SERVER_VERSION` after: none (constant not yet defined) | Hard-flagged validations drawn as hollow rings in the 7-day accuracy chart (fetches `endpoint=validation-failures`). | V |
| v37.13 | 2026-07-20 | `546dc2e` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | EF divergence advisory: server keeps a 5 h median D-bar of bare-EF estimate over PoR-side estimate (on 1.20, off 1.15) in an `ef_divergence/state` row; the browser downgrades the confidence label one notch and shows a line. "Never feeds the estimate, weights, or learning." Same release: loader keeps the last good learning payload on a failed refresh and now runs on the 15-minute cycle. | V G |
| v37.14 | 2026-07-20 (commit 2026-07-21) | `591d6a3` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Each finished EF-divergence firing logged as `ef_divergence_episode`; advisory copy trimmed. | G V |
| v37.15 | 2026-07-23 | `5f62ef9` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | LF-residual advisory (second display-only signal): validated corrected error <= -15% latches, > -7.5% clears, needs newest pair <= 12 h old. Rows `lf_residual/state`, `lf_residual_episode`. | V G |
| v37.16 | 2026-08-28 | `37ccd8b` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Forecast (48 h) validation clock: forecasts now validate at targetTime + GF to LF travel, stale sweep 72 h to 90 h, fetch cap 100 to 300; NWS baselines retired. "(metrics/display only; the GF estimate, the EMA bins and the correction are untouched)". Followed by `resetForecastAccuracy` on 2026-08-28. | S (forecast accuracy only) V |
| v37.17 | 2026-09-02 | `8a6f29c` | MINOR | server; `SERVER_VERSION` after: none (constant not yet defined) | `stageSkipped` counter for clean validations with no stage pair; display-only row. | G V |
| v37.18 | 2026-09-02 | `4717b66` | MINOR | both; `SERVER_VERSION` after: none (constant not yet defined) | Dead `resetLowFlowBins` action deleted; `errorStage` test changed from truthiness to `Number.isFinite`; reset keeps bin-write health counters. "No model, learning, correction or estimate change." | S G |
| v37.19 | 2026-09-02 | `08e89b7` | MINOR | server; `SERVER_VERSION` after: none (constant not yet defined) | Stage error averaged only over non-hard-flagged observations (`stageObsClean`, `avgStageErrorClean`); legacy stage average frozen. "Moves a published number; no model, learning, correction or estimate change." | S |
| v37.20 | 2026-09-02 | `bfb2da9` | MINOR | server; `SERVER_VERSION` after: none (constant not yet defined) | A failed read of the CFS correction bin (any error except PGRST116) now excludes the observation from learning AND accuracy (`binReadFailures`). Before, a failed read acted as "new bin" and could overwrite a bin of n=71 with n=1. "no change to the model, the correction formula or any displayed value under normal operation." | L S |
| v37.21 | 2026-11-09 | `573d8eb` | MINOR | server; `SERVER_VERSION` after: none (constant not yet defined) | Check 3 (`LOW_FLOW_HIGH_STAGE`, under 1,500 cfs at over 2.45 ft) hard-flags only when ice is plausible: water temp <= 5 C, or Nov to Mar UTC when temp is unknown. 15 validations had been hard-flagged 2026-09-16 to 2026-10-10 at 19 to 26 C water. | S L |
| v39.0 | 2026-11-10 (commit 2026-11-09) | `4dc2ce6` | MAJOR | server; `SERVER_VERSION` after: none (constant not yet defined) | Statistical outliers (Check 5, z > 3) are learned through a pre-observation +/-2 sigma clamp and counted in accuracy, not hard-flagged. Full quotation in section 5. | L S |
| v39.1 | 2026-11-10 | `932d24d` | MINOR | client; `SERVER_VERSION` after: none (constant not yet defined) | Service worker: river data NetworkFirst (main call 8 s, other data 4 s), `cache: no-cache`; "last update" label shows reading age, not fetch time; one early refetch about 60 s after an old payload. Full figures in section 4. | D V |
| v39.2 | 2026-11-10 | `f760635` | MINOR | server; `SERVER_VERSION` after: v39.2 | Audit logging: `tick_log` (one row per run), `validation_log`, `bin_snapshot` (daily), `log_health`. "estimation unchanged". First release with the `SERVER_VERSION` constant. | G |
| v39.3 | 2026-11-10 | `5e1cba2` | MINOR | client; `SERVER_VERSION` after: v39.2 | Card says when the 120% cap holds the number down; new read-only fields on the estimate (`uncappedCFS`, `ceilingLimitCFS`, `lfCFS`, `lfReadMs`). | V |
| v39.4 | 2026-11-10 | `94f1233` | MINOR | client; `SERVER_VERSION` after: v39.2 | Creeks tab shows multiples of each creek minimum in colour bands; How It Works text corrected. | V |
| v39.5 | 2026-11-10 | `6e3c8e2` | MINOR | client; `SERVER_VERSION` after: v39.2 | Search basics: robots.txt, sitemap, canonical link, page title; version moved from `<title>` to a meta tag. | V |
| v39.6 | 2026-11-10 | `20ed8d8` | MINOR | server; `SERVER_VERSION` after: v39.6 | Logs gain Difficult Run reading, fresh-load confidence label and band, EF stage tail. "The truth used for learning stays Little Falls alone". | G |
| v39.7 | 2026-11-12 (commit 2026-11-11) | `58fd4d8` | MINOR | client; `SERVER_VERSION` after: v39.6 | Startup and refresh: no wait for the learning call (10 s deadline), refresh on wake if readings at least 10 min old (at most once a minute), map outlines lazy, UNAVAILABLE state with Try again. "The estimate ... unchanged." | D V |
| v39.8 | 2026-11-12 | `1c1117f` | MINOR | client; `SERVER_VERSION` after: v39.6 | Clean screen: plain labels, one notice box for cap and advisories. | V |
| v39.9 | 2026-11-14 | `111624c` | MINOR | client (plus netlify.toml CSP); `SERVER_VERSION` after: v39.6 | Removed the map and Leaflet, "vs persistence" row and other items; added a Great Falls to Little Falls header line and column explanations. | V |
| v39.10 | 2026-11-14 | `98e2c93` | MINOR | client; `SERVER_VERSION` after: v39.6 | "Next 24h" label; whole header cell opens explanation; `fetchNWSForecasts()` no longer requests each gauge flood stage, "so the 17 gauge-status requests per refresh ... are gone". | V D |
| v39.11 | 2026-11-17 | `cd7b0c3` | MINOR | server; `SERVER_VERSION` after: v39.11 | Hourly job reads USGS new data service (`api.waterdata.usgs.gov`, header `X-Api-Key`) when `USGS_API_KEY` is set and `USGS_SOURCE` is not `old`; old service otherwise; new `shared/usgs-adapter.js`. "estimate logic unchanged". | D |
| v39.12 | 2026-11-17 | `2781168` | MINOR | server; `SERVER_VERSION` after: v39.11 | New function `/api/usgs` (sets main, creeks, ef, temp); cache 120 s + 30 s grace. "nothing in the app calls it yet". | D |
| v39.13 | 2026-11-17 | `d015ed2` | MINOR | client (plus netlify.toml, config/runtime-caching.mjs); `SERVER_VERSION` after: v39.11 | App reads USGS through `/api/usgs`, then the new service directly, then localStorage; CORS relays and old host removed. Figures in section 4. | D |
| v39.14 | 2026-11-24 | `a97f3f3` | MINOR | client (index.html only); `SERVER_VERSION` after: v39.11 | Caption "on the Little Falls gauge scale" centred under both numbers. | V |
| v39.15 | 2026-11-24 | `a25ad2b` | MINOR | server; `SERVER_VERSION` after: v39.15 | Hourly archive of the Weather Service river forecast (`nws_fc` rows, switch `NWS_ARCHIVE=off`). "Nothing in the estimate, the learning or the scoring reads it." | G |
| v39.16 | 2026-11-26 | `56f0a4c` | MINOR | server; `SERVER_VERSION` after: v39.16 | Limit on the two Weather Service requests of the archive 2 s to 5 s (when a log write still fits before the 25 s deadline). | G |

## 2. Did the code on the estimate's path change? Verified in git

Method. For each pair of consecutive releases (the commits of section 1) from v36.4 to v37.0 (the v37.0 change itself) up to v39.15 to v39.16, I ran `git diff --stat <older>..<newer> -- netlify/functions/scheduled-update.js netlify/functions/shared netlify/functions/sync-learning.js src/estimation src/model src/learning src/data` and read the full diff (`git diff -U0`, comment-only lines filtered, filtered view checked by eye). Each range includes every commit between the two release commits (so follow-up fixes such as `7727e7a`, `34bec22` fall into the later range). "Paths" below means that list.

Three questions are answered for every pair: (a) did a line that computes the estimate change (inputs combination, correction applied, cap, flow state or bin, travel time, historic PoR lookup)? (b) did a line that computes the learning update, flags, or truth/scoring change? (c) else: logging, display, data fetching or comments only.

### 2.0 Summary table

| Pair (older to newer) | Files changed in the paths (`git diff --numstat`: insertions/deletions) | (a) Estimate lines changed? | (b) Learning, flags, scoring lines changed? | Otherwise |
|---|---|---|---|---|
| v36.4 to v37.0 | model.js +33/-3; shared-model.js +33/-2 | YES: correction applied (smoothing near 3k/6k/12k) | no | - |
| v37.0 to v37.1 | sync-learning.js +6/-188; fetch.js +3/-13; cloud-sync.js and gauge-learning.js deleted; constants.js +1/-3 | no | no | display of per-gauge travel times; dead endpoints removed |
| v37.1 to v37.2 | scheduled-update.js +4/-1 | no | no | monitoring ping |
| v37.2 to v37.3 | scheduled-update.js +52/-120; observations.js +111 (new) | no | no | data-access helper swap, same queries |
| v37.3 to v37.4 | fetch.js +13/-27; history.js +5/-11; gf-learning.js +4/-14 | no | no | render wiring; NWS render gate removed |
| v37.4 to v37.5 | 13 files, +893/-38 (all 38 deletions in sync-learning.js) | no | no | comments (JSDoc commit `22476c4`) except `loadGFLearningData` SELECTs run in parallel |
| v37.5 to v37.6; v37.6 to v37.7 | none | - | - | - |
| v37.7 to v37.8 | sync-learning.js +65/-2 | no | no | admin audit log; `resetReason` text |
| v37.8 to v37.9 | scheduled-update.js +35/-0; sync-learning.js +40/-1 | no | no | log rows, new GET endpoint |
| v37.9 to v37.10; v37.10 to v37.11; v37.11 to v37.12 | none | - | - | - |
| v37.12 to v37.13 | scheduled-update.js +50/-4; model.js +84; sync-learning.js +25/-8; gf-learning.js +6/-2; constants.js +5 | no | no | advisory state; stamps on rows; learning payload kept on failed refresh |
| v37.13 to v37.14 | scheduled-update.js +15/-1; model.js +37/-3 | no | no | episode logging |
| v37.14 to v37.15 | scheduled-update.js +94/-4; model.js +99; sync-learning.js +25/-8; constants.js +5 | no | no | second advisory |
| v37.15 to v37.16 | scheduled-update.js +84/-25; sync-learning.js +15/-5; gf-learning.js +5/-3 | no | forecast (48 h) scoring only; nowcast headline not touched | - |
| v37.16 to v37.17 | scheduled-update.js +21/-0 | no | no | counter |
| v37.17 to v37.18 | scheduled-update.js +8/-1; sync-learning.js +10/-79; gf-learning.js +0/-33 | no | stage-error test (`errorStage`) | dead reset action removed |
| v37.18 to v37.19 | scheduled-update.js +28/-4 | no | YES: stage-error series (displayed stage error) | - |
| v37.19 to v37.20 | scheduled-update.js +112/-21; sync-learning.js +13/-3 | no | YES: a failed bin read now excludes learning and accuracy | - |
| v37.20 to v37.21 | scheduled-update.js +14/-4; model.js +21 | no | YES: Check 3 hard flag gated by ice plausibility | - |
| v37.21 to v39.0 | scheduled-update.js +115/-45; model.js +81/-22; sync-learning.js +5/-2; great-falls.js +3/-1 (comment); constants.js +1 (comment) | no | YES: Check 5 and the clamp | - |
| v39.0 to v39.1 | fetch.js +119/-41 | no | no | browser data path and freshness label |
| v39.1 to v39.2 | scheduled-update.js +678/-20 | no | no | logging (adds a `trace` argument and local variables to `makeGFPrediction`) |
| v39.2 to v39.3 | great-falls.js +8/-3 | no | no | read-only display fields |
| v39.3 to v39.4; v39.4 to v39.5 | none | - | - | - |
| v39.5 to v39.6 | scheduled-update.js +265/-2; ci-table.js +50 (new) | no | no | logging |
| v39.6 to v39.7 | fetch.js +39/-1; refresh.js +171 (new); gf-learning.js +77/-18 | no | no | browser startup and refresh |
| v39.7 to v39.8 | fetch.js +2/-12 | no | no | display text; a creek localStorage write removed |
| v39.8 to v39.9 | none | - | - | - |
| v39.9 to v39.10 | nws.js +5/-37 | no | no | stops the 17 per-gauge flood-stage requests |
| v39.10 to v39.11 | scheduled-update.js +190/-25; shared/usgs-adapter.js +151 (new) | no | no | data fetching: source of the readings |
| v39.11 to v39.12 | shared/usgs-sets.js +37 (new) | no | no | new function's table |
| v39.12 to v39.13 | fetch.js +44/-58; src/data/usgs-adapter.js +152 (new); usgs-source.js +159 (new); edwards-ferry.js +9/-11; shared/usgs-adapter.js +2 | no | no | browser data fetching |
| v39.13 to v39.14 | none | - | - | - |
| v39.14 to v39.15 | scheduled-update.js +314/-17 | no | no | logging (forecast archive) |
| v39.15 to v39.16 | scheduled-update.js +12/-5 | no | no | logging (timeout 2 s to 5 s) |

Result of the table: the lines that compute the raw estimate and its combination of inputs (`makeGFPrediction` body logic, `getFlowState`, `getEFWeight`, `getPoRtoGFTravelTime`, historic lookup) have no changed numeric line in any pair from v36.4 to v37.0 onward except the correction-applied change in v37.0. The earlier study's own comparison (`analysis/por_revision_and_wave_2026-11-22/replay/R8A_CODE_DIFF.md`) found `netlify/functions/shared/model.js` byte-identical (MD5 `59ee150bf8294bd7b835aa84fccb64d8`) in v39.2, v39.6, v39.11 and at HEAD. I did not recompute that MD5.

### 2.1 Pair by pair, with the numeric lines quoted

**v36.4 to v37.0 (`cfb0867` to `cf8935a`): the correction applied changed.**
`netlify/functions/shared/model.js` and its twin `src/model/shared-model.js` add `getGFCorrectionInterpolated` and `applyGFCorrection` now calls it. Quoted:
```
const CORR_SMOOTH_BAND = 0.12;   // +/-12% flow around each smoothed boundary (gated value)
const CORR_SMOOTH_BOUNDARIES = [
    { B: 3000,  below: '0-3000',     above: '3000-6000' },
    { B: 6000,  below: '3000-6000',  above: '6000-12000' },
    { B: 12000, below: '6000-12000', above: '12000-25000' },
];
...
        if (lnf > lnLo && lnf < lnHi) {                 // inside a smoothed boundary's band -> ramp
            const t = (lnf - lnLo) / (lnHi - lnLo);
            ...
            return (1 - t) * cLo + t * cHi;
-    const correction = getGFCorrection(correctionBins, flowBin, flowState);
+    const correction = getGFCorrectionInterpolated(correctionBins, rawFinalUnclipped, flowState);  // C45 v37.0: continuous in flow
```
`const flowBin = getFlowBin(rawFinalUnclipped);` is kept ("still the discrete learn-bin (telemetry + CI lookup)"), so learning keys are unchanged. Away from 3k/6k/12k boundaries the function returns the exact binned value. The 25,000 and 50,000 boundaries stay steps.

**v37.0 to v37.1 (`cf8935a` to `8062113`): display and dead endpoints.**
`src/data/fetch.js` `calcTravelTimes()`: removed `travelHrs *= correction` where `correction = getCorrectionFactor(id)` and removed the `recordObservation()` call; now `const travelHrs = g.baseHrs * multInfo.mult;`. `calcTravelTimes` is not referenced from `src/estimation/great-falls.js` (checked at `cf8935a`: 0 references); it is called from `src/data/fetch.js:249`. `sync-learning.js` lost the default (System 1) load/save handlers (hunks `-258,14 +258,3` and `-288,171`); the file now answers 404 "Unknown or missing endpoint" for those. `cloud-sync.js` and `gauge-learning.js` deleted; one constant removed. No line of the estimate, correction, cap, flow state, travel time (PoR to GF), lookup, learning update, flags or truth changed.

**v37.1 to v37.2 (`8062113` to `2ab3999`): monitoring.**
```
-            return { statusCode: 500, body: 'Failed to fetch USGS data' };
+            throw new Error('Failed to fetch USGS data');
```
(inside the USGS-null branch; the catch block then fires the healthchecks `/fail` ping). No numeric logic.

**v37.2 to v37.3 (`2ab3999` to `8b72402`): refactor.**
About 21 inline `client.from('potomac_observations')...` calls replaced by `getObs`, `upsertObs`, `insertObs`, `deleteObs`, `deleteObsById`, `getObsRows` from the new `shared/observations.js` (same table, same keys: `ON_CONFLICT = 'observation_type,gauge_id'`). Same filters and ordering in each swapped call; I compared them hunk by hunk. No numeric line changed.

**v37.3 to v37.4 (`8b72402` to `3387c52`): render wiring.**
`fetch.js`: the block `Promise.race([nwsFetch, new Promise(resolve => setTimeout(resolve, 4000))])` and the `nwsFinished` late re-render were removed; now `emit('data:updated'); fetchNWSForecasts().then(() => emit('nws:arrived'))`. `history.js` and `gf-learning.js`: setter-injected callbacks replaced by `emit(...)`. The browser falls back to NWS trend for the flow state when its PoR history is too sparse (`src/estimation/great-falls.js:183,193,468`; tech-appendix line 496); with the gate removed the first render no longer waits up to 4 s for NWS. No numeric line of the estimate changed.

**v37.4 to v37.5 (`3387c52` to `310f658`): comments plus parallel reads.**
The range includes the commit `22476c4` ("docs: exhaustive JSDoc across src/ + netlify/functions/"); in the 12 files other than `sync-learning.js` in this range, no non-comment line changed (checked with a comment filter: only comment lines appear). The one code change is in `sync-learning.js` `loadGFLearningData`: five sequential SELECTs become `const [binsRes, pendRes, metaRes, efRes, shadowRes] = await Promise.all([...])`. Same queries. Also `exports._test` gains `loadGFLearningData`.

**v37.7 to v37.8 (`81ec475` to `ecf71b0`) and v37.8 to v37.9 (`ecf71b0` to `3294558`): logging and admin.**
New helper `logAdminAction` writing `audit_log` rows (try/catch, non-fatal); `resetReason: 'flow_state_window_fix_v35.0'` changed to `'manual_admin_reset'` (text shown in the admin panel); new `endpoint === 'audit-log'` and `'validation-failures'` GETs; inside the `isHardFlagged` branch a `validation_failure` row is inserted via `insertObs` in try/catch. No flag, learning or estimate line changed.

**v37.12 to v37.13 (`98cdd75` to `546dc2e`), v37.13 to v37.14 (`591d6a3`), v37.14 to v37.15 (`5f62ef9`): advisories.**
`shared/model.js` adds `EF_DIVERGENCE` constants (`on: 1.20`, `off: 1.15`, `windowMs: 5 * 60 * 60 * 1000`, `minSamples: 3`, `efMaxAgeMs: 2 h`, `coldLockC: 10`, `coldUnlockC: 11`, `minCFS: 500`, `maxCFS: 500000`), `updateEfDivergenceState`, `LF_RESIDUAL = { onPct: -15, offPct: -7.5, signalStaleMs: 12 h, clientStaleMs: 2 h }`, `updateLfResidualState`. The handler computes these after the prediction and stamps `prediction.efDivergence`, `prediction.divergenceActive`, `prediction.lfResidualActive`, `prediction.lfResidualLastErrPct` on the stored row. These feed the displayed confidence label and a notice line (CLAUDE.md lines 188 to 215: "Never feeds the estimate, weights, or learning."). The parse gained `data[siteId].hTime`. `gf-learning.js` (v37.13): on a failed learning refresh `if (!gfLearningData) setGfLearningData(emptyData)` (keeps the last good payload; empty only at cold start). No line computing the estimate, correction, cap, flow state, travel time, learning update or truth changed.

**v37.15 to v37.16 (`5f62ef9` to `37ccd8b`): forecast (48 h) scoring.**
```
+const FORECAST_STALE_MAX_AGE_HRS = 90;   // 72h base + 18h (> the 16.95h physical maximum)
+    const forecastTravelHrs = getGFtoLFTravelTime(getFlowMultiplier(lf.q));
-        limit: 100
+        limit: 300
+        const travelOffsetHrs = pred.data.travelApplied === true ? forecastTravelHrs : 0;
+        const dueTime = new Date(targetTime.getTime() + travelOffsetHrs * 60 * 60 * 1000);
-        if (ageHours > 72) {
+        if (ageHours > FORECAST_STALE_MAX_AGE_HRS) {
```
and the NWS baseline counters (`nwsRawAvgErrorPercent`, `nwsCorrectedAvgErrorPercent`) removed from `validateForecastPredictions`. These lines belong to the 48 h forecast validation (`gf_forecast_pending`, `gf_forecast_metadata`), not to the nowcast estimate or to `validatePendingPredictions`.

**v37.16 to v37.17 (`8a6f29c`): counter.** `} else if (!isHardFlagged) { metaData.stageSkipped = (metaData.stageSkipped || 0) + 1;`. Counter only.

**v37.17 to v37.18 (`4717b66`, plus fixes `7727e7a`, `34bec22` in the next range): stage-error test.**
```
-            const errorStage = (predictedStage && actualStage)
+            const errorStage = (Number.isFinite(predictedStage) && Number.isFinite(actualStage))
```
(a stage of exactly 0 was falsy before). The v24 `resetLowFlowBins` server action and client function were deleted (79 + 33 lines); `resetGFLearning` now copies `binWriteSuccesses`, `binWriteFailures`, `lastBinError` from the old metadata.

**v37.18 to v37.19 (`08e89b7` plus `7727e7a`, `34bec22`): stage-error series (a displayed number).**
```
-                metaData.sumAbsStageError = (metaData.sumAbsStageError || 0) + Math.abs(errorStage);
-                metaData.avgStageError = metaData.sumAbsStageError / metaData.stageValidations;
+                if (!isHardFlagged) {
+                    metaData.stageObsClean = (metaData.stageObsClean || 0) + 1;
+                    metaData.sumAbsStageErrorClean = (metaData.sumAbsStageErrorClean || 0) + Math.abs(errorStage);
+                    metaData.avgStageErrorClean = metaData.sumAbsStageErrorClean / metaData.stageObsClean;
+                }
```
No CFS error, no estimate.

**v37.19 to v37.20 (`bfb2da9`): a failed read now blocks learning and accuracy.**
```
-            const { data: existingBin } = await client
+            const { data: existingBin, error: binReadErr } = await client
+            const binReadFailed = !!(binReadErr && binReadErr.code !== 'PGRST116');
-            if (!isHardFlagged) {
+            if (!isHardFlagged && !binReadFailed) {
...
-            if (!isHardFlagged) {
+            if (!isHardFlagged && !binReadFailed) {
```
(the second one gates `sumAbsErrorPercent` and `validValidations`; the first gates the bin write). Also stage-bin read failure handling (`stageBinWriteFailedKey`) and `metaData.binReadFailures`. `sync-learning.js` `resetGFLearning` now resets `binWriteSuccesses: 0, binWriteFailures: 0`.

**v37.20 to v37.21 (`573d8eb`): Check 3.**
```
-            if (actualCFS < 1500 && actualStage > 2.45) {
+            const ice = isIcePlausible(waterTempC, now.getTime());
+            if (actualCFS < 1500 && actualStage > 2.45 && ice.plausible) {
+const ICE_CHECK = { maxTempC: 5, coldMonths: [10, 11, 0, 1, 2] };
+        return { plausible: waterTempC <= ICE_CHECK.maxTempC, basis: 'temp' };
+    return { plausible: ICE_CHECK.coldMonths.includes(new Date(nowMs).getUTCMonth()), basis: 'month' };
```
The thresholds 1500 cfs and 2.45 ft are unchanged. Flag-only change; estimate unchanged.

**v37.21 to v39.0 (`4dc2ce6`): Check 5 and the clamp.** Quoted in section 5.
`classifyOutlier` replaces the inline z-test (hard) with a soft path: `softScore += 2; anomalyFlags.push('OUTLIER:z=...')`; `updateCorrectionBin` takes `preCount`, `preMean`, `center = binData.emaMeanError ?? preMean`, `sdPre` before the raw error enters the sums; clamp gate `isSoftFlagged && preCount >= 10 && Number.isFinite(sdPre) && sdPre > 0 && Number.isFinite(center)`, `maxDelta = 2 * sdPre`; EMA `binData.emaMeanError = GF_EMA_ALPHA * learningError + (1 - GF_EMA_ALPHA) * center;` (was `... * (binData.emaMeanError || binData.meanError)`); same pre-statistic rule for the stage bins; new `soft_outlier_event` rows. `applyGFCorrection`, `makeGFPrediction` (only a doc comment) and `src/estimation/great-falls.js` (comment marking dead code) have no changed logic.

**v39.0 to v39.1 (`932d24d`): browser data path.** `src/data/fetch.js` only (see section 4). `processData` adds `readTime` per discharge series; `fetchData` adds `consider`/`accept`, `classifyOldPayload`, early refetch timer (60000 ms). The value assigned to `data[s].q` is unchanged.

**v39.1 to v39.2 (`f760635`): logging.** `makeGFPrediction(usgsData, porHistory, waterTempC = null, correctionBins = {}, trace = null)`. Quoted changes inside it: `const travelPoRtoGF0 = travelPoRtoGF; let stop = 'max_iter'; let passes = 0;`, `if (!tryHistoric) { stop = historicPoR ? 'hist_lost' : 'no_hist'; break; }`, `if (Math.abs(newTravelTime - travelPoRtoGF) < 1.0) { stop = 'converged'; break; }`, many `if (trace) { trace.x = ... }` blocks, and `const { flowBin, correction, correctedFinalUnclipped, correctedFinal, ceilingApplied } = applyGFCorrection({` (one more field destructured). The `break` conditions and the `1.0` threshold are the same as before. Parse: `data[siteId].qTime = new Date(latest.dateTime).getTime();` added. `storeValidationPair` and `storePrediction` return status strings instead of `undefined`. `validatePendingPredictions` gains a `logCtx` argument and a `logValidationFate(...)` call per outcome; the learning and flag lines are unchanged.

**v39.2 to v39.3 (`5e1cba2`): read-only display fields.** `src/estimation/great-falls.js`:
```
+            uncappedCFS: Math.round(correctedFinalUnclipped),
+            ceilingLimitCFS: Math.round(lf.q * CEILING_RATIO),
+            lfCFS: Math.round(lf.q),
+            lfReadMs: lf.readTime ?? null
```
(the comment says "Read-only copies; never feed the estimate").

**v39.5 to v39.6 (`20ed8d8`): logging.** `data[siteId].hTail = values.slice(-16).map(...)` for EF stage in a try/catch ("log-only copy"); `bandFor` from new `shared/ci-table.js` for `tick_log.ci`; Difficult Run request in the handler after the success ping. The R8A report (`replay/R8A_CODE_DIFF.md`) quotes the same block.

**v39.6 to v39.7 (`58fd4d8`): browser startup and refresh.** New `src/data/refresh.js` with `RESUME_STALE_MIN = 10`, `RESUME_ATTEMPT_GAP_MS = 60000`; `gf-learning.js` `LEARNING_DEADLINE_MS = 10000`; `fetchData` waits for a learning load in flight: `if (gfDataReady && learningInFlight) { try { await learningInFlight; } ... }`. Code comment: "A shorter deadline would turn a slow but working answer into an uncorrected number on the card." No formula changed.

**v39.7 to v39.8 (`1c1117f`): display.** Removes status text writes (`st.textContent = "Live"` etc.), a creek `localStorage` write, and rewords one log line.

**v39.9 to v39.10 (`98e2c93`): fewer requests.** `src/estimation/nws.js`: `fetchFloodCategory` (`https://api.water.noaa.gov/nwps/v1/gauges/${nwsLid}`, 5 s) and the code that set `data[usgsId].floodCategory` removed; forecast requests unchanged.

**v39.10 to v39.11 (`cd7b0c3`): the server's source of USGS readings.**
```
+const USGS_MAIN_TIMEOUTS_MS = [5000, 4000];   // new service: attempt 1, then one retry
+const USGS_SINGLE_TIMEOUT_MS = [5000];        // temperature: one attempt
...
+    if (!key) return { source: 'old_nokey', url: oldUrl, headers: null };
+    if (process.env.USGS_SOURCE === 'old') return { source: 'old', url: oldUrl, headers: null };
+        const src = usgsRequest({ sites: Object.values(gauges), params: ['00060', '00065'], period: 'P2D', oldUrl: url });
```
The old request URL was `...&parameterCd=00060,00065&period=P2D&format=json` (same period). The adapter turns rows into the old response structure (`'-999999'` for null values, qualifier `ICE` to `Ice`, `EQUIP` to `Eqp`, approval `P`/`A`). The old-path code is unchanged. The parsers of `fetchUSGSData` are the same lines. `netlify/functions/shared/usgs-adapter.js` is new.

**v39.11 to v39.12 (`2781168`):** `shared/usgs-sets.js`: `const CACHE_POLICY = { okSeconds: 120, okGraceSeconds: 30, errorSeconds: 60, rateLimitedMinSeconds: 60, rateLimitedMaxSeconds: 300 };`, sets `main` (19 sites, 00060 and 00065, `period: 'P7D'`, `capMs: 5000`), `creeks` (`P1D`, 3500), `ef` (`P1D`, 3500), `temp` (`P1D`, 3500). `usgs-proxy.mjs` is outside the listed paths (a new function file).

**v39.12 to v39.13 (`d015ed2`): browser data fetching.** See section 4.

**v39.14 to v39.15 (`a25ad2b`) and v39.15 to v39.16 (`56f0a4c`): logging.** New archive code; I grepped the added lines for assignments to `prediction.`, calls to `applyGFCorrection`, `makeGFPrediction(`, `updateCorrectionBin(`, `CEILING_RATIO =`: none. v39.16 changes `const NWS_CALL_CAP_MS = 2000;` to a computed cap of up to 5000 ms (log write budget). The R8A report states "No commit after cd7b0c3 changed `scheduled-update.js`, `shared/model.js` or `shared/observations.js`" (written 2026-11-22; `a25ad2b` and `56f0a4c` of 24 and 26 November do change `scheduled-update.js`, and are logging only as above).

### 2.2 The release-level statement of the estimate path, before v37.0 (outside the requested range, for the reader's orientation)
- v36.0 `ab2298d` (E, L, S): correction end-applied after ensemble and cap; headline accuracy scores corrected residual (CHANGELOG v36.0).
- v36.4 `cfb0867` (E, L, S): server travel-time iteration `for (let iteration = 0; iteration < 3; iteration++)`, `if (Math.abs(newTravelTime - travelPoRtoGF) < 1.0) break;`, `const travelGFtoLF = getGFtoLFTravelTime(mult, porRiseRate);` where `mult` may be replaced by `historicMult`; `validationDue: new Date(Date.now() + travelGFtoLF * 60 * 60 * 1000)` (`netlify/functions/scheduled-update.js:1117` at HEAD). So from v36.4 the scoring due time uses the iterated multiplier (my reading of the diff `c7c8fa8..cfb0867`).

## 3. The pinned test values

### 3.1 The GOLDEN table in `test/scheduled-update.test.js`

- Location at HEAD: `const GOLDEN = [` at `test/scheduled-update.test.js:504` to `509`; the loop that asserts it is at lines 511 to 525, inside `describe('makeGFPrediction - C8 iteration + C16 coverage (v36.4)')`. The comment above it (lines 501 to 503): "No-regression golden: captured from the pre-C8 single-pass implementation (2026-06-18). On steady normal/high flow the iteration converges in 1 pass, so output MUST stay identical. If these drift, the change has become a MAJOR (output-changing) one - re-classify, don't re-bless."
- The four pinned cases (name, LF flow, PoR flow, `predictedCFS`, `predictedStage`, `travelTimeGFtoLF`, bin), all steady state:
  - `normal-6500`: 6500, 6000, 7325, 3.65, 5.553270679362408, `6000-12000`
  - `normal-11000`: 11000, 10000, 11325, 4.1, 4.057949321141065, `6000-12000`
  - `high-20000`: 20000, 18500, 19825, 4.84, 2.8410893402674526, `12000-25000`
  - `high-35000`: 35000, 33000, 34325, 5.87, 2.0349854211189125, `25000-50000`
- How it is run (lines 511 to 523): `makeGFPrediction(build(g.lfQ, g.porQ), steadyHistory(g.porQ), 15.0, {})`: correction bins are the empty object `{}`, water temperature 15.0, a constant hourly PoR history of 60 h, fixed tributary values (Monocacy 800, Goose 350, Broad Run 75, Seneca 100), no Edwards Ferry reading, time frozen at `FIXED = 1700000000000`. So each case has correction 0, no EF blend, steady flow state, and the 120% cap not binding (predicted 7325 vs 120% of LF 7800; 11325 vs 13200; 19825 vs 24000; 34325 vs 42000, my arithmetic from the table).
- When the numbers last changed, and in which release. `git log -L504,509:test/scheduled-update.test.js` returns exactly one commit: `cfb0867` (v36.4, 2026-06-18), where the table was introduced. As a second check I extracted the text from `const GOLDEN = [` to `];` at every commit in `git log -- test/scheduled-update.test.js` (18 commits, from `845af50` on 2026-02-27 to `4dc2ce6`, the last one touching the file) and hashed it: the block is absent before `cfb0867`, and its hash is identical at every later commit, up to HEAD (`c599778`). So: introduced in v36.4; expected numbers never changed since. List of changes of these numbers since introduction: none.
- What the table therefore does not exercise (from the code above): non-empty correction bins (so not the v37.0 smoothing and not the v39.0 clamp), flows under 6,000 cfs, rising or falling states, the EF ensemble, a binding cap, and the browser code path. v36.4 CHANGELOG: "Normal/high steady flow is bit-identical to v36.3 (frozen golden test), so this is a MINOR; the low-flow validated estimate does shift".

### 3.2 Other tests that pin exact estimate values

| Test | What it pins | History of its expected numbers |
|---|---|---|
| `test/characterization/gf-characterization.test.mjs` with `snapshots/baseline.json` (8 fixtures: low-steady-warm, normal-steady-warm, elevated-rising-warm, high-falling-warm, cold-water-normal, with-learning-correction, glitch-history, sparse-history; client and server outputs) | `cfs`, `stage`, flow state, bin, correction, ceiling flag for the browser and the server estimator on identical inputs (the header: "ANY future refactor that changes client or server output will fail this test") | `e64ecfb` (2026-06-04, created); `ab2298d` (v36.0, 2026-06-16, "Re-baselined characterization snapshots"). No later commit touched `baseline.json` or `divergence-report.md` (`git log --follow`; working tree clean per `git status`). So the 8 fixture outputs are the same from v36.0 to HEAD. The v36.1 commit and v39.9 commit touched only `harness.mjs` (a comment at v39.9). |
| `test/correction-interp.test.mjs` | the v37.0 interpolated correction values and client-server equality | created in v37.0 (`cf8935a`); not changed since |
| `test/update-correction-bin.test.mjs` | EMA update numbers | `e165734` (v36.1), then `4dc2ce6` (v39.0): see 3.3 |
| `test/ci-harness-crosscheck.test.mjs` | the offline CI harness against `updateCorrectionBin` | `e165734` (v36.1); `4dc2ce6` (v39.0: "the cross-check test now asserts the documented divergence for z > 3") |
| `test/anomaly-gates.test.mjs` | flag decisions | `573d8eb` (v37.21), `4dc2ce6` (v39.0) |
| `test/model.test.js` | flow state, correction fallback, ceiling helpers | `845af50` (2026-02-27), `9118c31` (v35.0), `ad56d4f` (v35.1), `f181baa` (2026-06-16, C12) |
| `test/correction-parity.test.mjs`, `test/ensemble-parity.test.mjs`, `test/travel-time-parity.test.mjs`, `test/confidence-parity.test.mjs`, `test/usgs-adapter-parity.test.mjs` | equality of client and server copies on grids of inputs, not fixed expected numbers (file headers) | created `ab2298d` (v36.0), `85b5d85` (2026-06-17, C19), `cfb0867` (v36.4), `20ed8d8` (v39.6), v39.13; `correction-parity`, `ensemble-parity`, `travel-time-parity` not changed since creation |
| `test/fixtures/outlier-replay-2026-10.json` | live bins frozen from `analysis/snapshot-2026-11-10-gf.json`, replayed through the v39.0 clamp | created `4dc2ce6` (v39.0) |

CHANGELOG v35.6 states: "(C20) Netlify production deploys are gated on `npm test` - a red suite can no longer ship." The CHANGELOG test counts: 662 to 664 (v37.10), 780 (v37.20), 798 to 842 (v39.0), 1,617 (v39.14). I did not run the suite.

### 3.3 What the v39.0 commit changed in pinned numbers (`4dc2ce6`, `test/update-correction-bin.test.mjs`)

Two assertions were rewritten, with the commit's own comments:
- absent `emaMeanError` at count >= 2: expected `emaMeanError` changed from `0.3 * 200 + 0.7 * expectedMean` with `expectedMean = 700 / 6` (post-update mean 116.67, giving 141.67) to `0.3 * 200 + 0.7 * 100` (pre-update mean 100).
- soft clamp: expected `maxDelta` changed from `2 * Math.sqrt(Math.max(0, variance))` of post-update statistics (sigma_post about 2,970 for a 10,000 cfs error) to `200` (sigma_pre = 100).
New golden numbers added (computed "with the v37.21 updateCorrectionBin before the v39.0 edit", pinning "identical for unflagged observations"): `GOLDEN_UNFLAGGED_RISING = { e: -4275, count: 23, sumError: -187, sumErrorSq: 23208885, meanError: -8.130434782608695, ema: -1440.8928987590616 }` and a four-step falling sequence.

## 4. What the browser shows versus what the server logs

### 4.1 Where the number on the screen comes from

- The Great Falls number on the card is computed in the browser: `src/ui/great-falls-ui.js:121` `computeGFEstimate()` calls `setGfEstimate(estimateGreatFalls())` (`src/estimation/great-falls.js`). The inputs are the browser's own: `data` (its own USGS fetch), `porHistory` (its localStorage plus the server's PoR history, `fetchServerPoRHistory`), `edwardsFerryData` (its own Edwards Ferry fetch), `waterTempC`, and `gfLearningData.correctionBins` (read from `/api/sync?endpoint=gf`, i.e. what the server learned) (`src/estimation/great-falls.js:17,66,506,507`).
- The card shows "..." until the learning data AND Edwards Ferry data are loaded (`src/ui/great-falls-ui.js:140-156`).
- The value the accuracy line scores is the server's: the hourly job computes its own `makeGFPrediction` from its own readings at the top of the hour, stores it as the pending prediction, and validates it against Little Falls one travel time later; the browser neither learns nor posts predictions since v36.0 (CLAUDE.md "EMA Learning": "Server-only and server-sole-writer (client `checkGFValidations()` and prediction posting both disabled - the cron is the only writer)").
- Documented places where browser and server can differ for the same river (sources given):
  - Different reading times: the server runs once an hour (job at minute :00, "Step 3: 'leave it'", `.claude/HANDOFF-2026-11-19.md`); the browser fetches on page load, on wake and every 15 minutes (`src/main.js:54` `setInterval(() => { refreshAll(); }, 900000)`; before v37.13, `setInterval(fetchData, 900000)` only).
  - Flow state input: "the PoR rise-rate input stays deliberately divergent (client robust median-of-record vs server raw last-entry)" (CLAUDE.md, v36.4 paragraph; CHANGELOG v35.5 for the browser rule). Cold start: tech-appendix line 496: the browser "falls back to NWS forecast trend direction when its PoR history is too sparse"; the server "returns `steady` ... and never consults NWS for flow state".
  - Corrections: the browser applies whatever bins its last `/api/sync?endpoint=gf` call returned. Before v37.13 (2026-07-20) that call ran only at page load; since v37.13 it also runs on the 15-minute cycle (`git show 546dc2e`, commit message: "learning payload now refreshes on the 15-min cycle (keeping last-good on failure)"). If the call fails or times out on a cold start the corrections are the empty object (`src/learning/gf-learning.js`, `emptyData = { correctionBins: {} ...}`), i.e. correction 0. Code comment (v39.7): "A shorter deadline would turn a slow but working answer into an uncorrected number on the card."
  - Confidence label: "The server label is NOT what every visitor saw: a visitor with a long-open tab can see a label one notch different" (CHANGELOG v39.6); `tick_log.conf` is the label "a FRESH page load would show".
  - Request periods: the browser main call has always used `period=P7D` (old URL in the v39.13 diff; `directSet('main')` in `src/data/usgs-source.js`); the server main call uses `period: 'P2D'` (`scheduled-update.js`, v39.11 diff).
- No browser-computed estimate is logged anywhere: tech-appendix line 582 "**Not logged:** ... client-side telemetry".

### 4.2 Releases that changed the browser's data path or timing (v39.0 to v39.16), with the stated numbers

Baseline before v39.0 (v37.10, `ef8d8b5`, 2026-06-23): the first service worker. `vite.config.js` at that commit: runtime route `urlPattern` matching `allorigins.win|corsproxy.io|waterservices.usgs.gov|api.water.noaa.gov` with `handler: 'StaleWhileRevalidate'`, cache `pp-data`, `maxEntries: 32`, `maxAgeSeconds: 21600` (6 h); plus `pp-api` (sync-learning GETs, 1 d). CHANGELOG v37.10: "In-browser verification (SW register/activate, Cache Storage, offline reload, post-deploy cache-bust, no CSP errors) is a pending manual gap."

| Release | What changed in the browser path or timing | Stated numbers and the notes' words on age of readings |
|---|---|---|
| v39.0 (`4dc2ce6`) | no browser data-path change; changes which corrections the server learns, which the browser then loads | "the estimator, weights, correction formula, `applyGFCorrection` and all client model code are untouched" |
| v39.1 (`932d24d`, 2026-11-10) | Service worker: main multi-site USGS call NetworkFirst with 8 s timeout (own cache `pp-data-main`); all other river data (proxies, creeks, Edwards Ferry, water temp, NWS) NetworkFirst 4 s (`pp-data`); both send `cache: 'no-cache'`; `pp-api` stays StaleWhileRevalidate. Page timers 10 s (main) and 5 s (others). "Last update" label now shows the age of the READINGS (older of Little Falls and Point of Rocks); one early refetch about 60 s after a fetch whose readings are 2 h or older (never from an early run); body-time rule (`value.queryInfo.note` `requestDT`): body at most 10 min old = live. | Before: "The service worker served live USGS data stale-while-revalidate, so a returning visitor got the cached response first and the page printed 'Updated just now' over readings up to 6 hours old." Also: "cache expiry does NOT bound the age of a served entry at 6 h ... an entry of any age can be served once" and "the label therefore formats multi-day ages (`2d`, `9d`)". After: bands "fresh under 120 min, amber 120 to 179, orange 180 to 359, red 360 and up"; "120 covers normal USGS lag (49 to 74 min measured) plus one 15-minute cycle plus one missed cycle; it is reasoned, not measured over 24 h". Cost: "every main request is a full download of about 2.9 MB". "Unverified, needs a real browser: that the built worker serves the cache after the 4 s and 8 s timeouts; that `no-cache` defeats the USGS `max-age` ...". The first v39.1 push failed in Netlify's build; the site stayed on v39.0 (`analysis/stale-cache-fix-plan-2026-11-10.md:291`). "a returning visitor runs the old worker for one load after deploy" and in that window the old JS "still shows `Updated just now` over cached data". |
| v39.2 to v39.6 | none (server logging; v39.3, v39.4, v39.5 display and search) | v39.5 adds `robots.txt`, `sitemap.xml`; the service worker "never answers `/robots.txt` or `/sitemap.xml` with the app shell" |
| v39.7 (`58fd4d8`, CHANGELOG 2026-11-12) | Startup: corrections load and river fetch start together; learning call has a 10 s deadline covering headers and body (`LEARNING_DEADLINE_MS = 10000`); on a refresh the data fetch waits (at most the 10 s) for a learning load already in flight. Wake refresh: on tab visible, back-forward cache restore, or network back, if readings are at least 10 min old by the server's response time (`RESUME_STALE_MIN = 10`), at most once a minute (`RESUME_ATTEMPT_GAP_MS = 60000`); a device clock up to 5 minutes slow does not count as old. Map outline files fetched on first map open. UNAVAILABLE state with Try again button when the fetches finish and no number can be shown. | "The estimate, the model files, the server, the service worker config, `period=P7D`, the NWS calls and the cache write are unchanged." |
| v39.8 (`1c1117f`) | display text only in the data path (status text writes removed) | - |
| v39.9 (`111624c`, 2026-11-14) | map and Leaflet removed (also CSP tile hosts, precache entries of the two outline files, `vite.config.js`) | river data path not changed |
| v39.10 (`98e2c93`) | `fetchNWSForecasts()` no longer requests each gauge's flood stage | "the 17 gauge-status requests per refresh (`api.water.noaa.gov/nwps/v1/gauges/{lid}`) are gone and the forecast requests are unchanged" |
| v39.11 (`cd7b0c3`, 2026-11-17) | server only: the hourly job's source (section 7). Not the browser. | - |
| v39.12 (`2781168`) | server only: new `/api/usgs`; "nothing in the app calls it yet, so the app is unchanged". Cache: `CACHE_POLICY = { okSeconds: 120, okGraceSeconds: 30, errorSeconds: 60, rateLimitedMinSeconds: 60, rateLimitedMaxSeconds: 300 }`; response headers `Netlify-CDN-Cache-Control: public, durable, max-age=120, stale-while-revalidate=30`, `Cache-Control: public, max-age=0, must-revalidate` (`netlify/functions/usgs-proxy.mjs:55,57`). | the notes' phrase: the "shared copy can be up to 150 s old" (v39.13 row) |
| v39.13 (`d015ed2`, deployed 2026-11-17 18:04 UTC per `.claude/HANDOFF-2026-11-19.md`) | Browser no longer calls the old USGS service or the two CORS relays (`PROXIES_LIST` deleted). Stage 1: `/api/usgs?set=main`, `set=creeks`, `set=ef` or `set=temp` (page timer 8 s for `main`, 7 s for the others); stage 2: USGS's new service directly without a key (`main` = two parallel calls, flow and stage, merged, "the older `timeStamp` used"; page timers 8 s and 7 s; "a 429, any error or a paged answer ends the stage and is not retried"); then localStorage copy; then UNAVAILABLE. Service worker (`config/runtime-caching.mjs`): NetworkFirst for `/api/usgs?set=main` 7 s (`pp-data-main`, `maxEntries: 2`, `maxAgeSeconds: 21600`), other `/api/usgs` sets 6 s, NWS 4 s (`pp-data`); no route for the direct calls. Function caps: `main` 5 s, others 3.5 s; the test requires "function cap + 1.5 s < service worker timeout < page timer". A `main` answer without at least one Little Falls flow reading and one Point of Rocks flow reading is a failure of the stage. | "The device-clock tolerance of the saved-copy rule is now about 7.5 minutes (the shared copy can be up to 150 s old)." "No visible wording changes. Not verified live: the keyless direct stage, the real screen, clients that already have the old version installed." |
| v39.14 to v39.16 | none in the browser data path (v39.14 caption; v39.15, v39.16 server logging) | - |

Pre-v39.13 browser requests (from the v39.13 diff): main `https://waterservices.usgs.gov/nwis/iv/?sites=...&parameterCd=00060,00065&period=P7D&format=json` with a 10 s timeout, then the proxies `https://api.allorigins.win/raw?url=` and `https://corsproxy.io/?` with 5 s each; creeks, Edwards Ferry and water temperature each `period=P1D` with a 5 s timeout. TODO A1f / handoff 2026-11-10: "Both CORS proxies looked dead on 2026-11-10 anyway".

### 4.3 What the notes say about how old a reading can be on the screen

- Before 2026-11-10 (v39.1): up to 6 hours, with the label saying "Updated just now" (quoted above); and per the correction in the same row, an entry of any age could be served once.
- From v39.1: the label shows reading age; fresh = under 120 minutes; the cache is a fallback only (NetworkFirst).
- Normal USGS lag measured: "49 to 74 min" (v39.1 row).
- v39.7: the page refreshes on wake when readings are 10 minutes or more old; the periodic refresh is every 15 minutes.
- Since v39.13: the shared server copy can be up to 150 s old; the old service ran slow from 2026-11-16 18:00 UTC ("4 to 30 s per request", `.claude/HANDOFF-2026-11-19.md`).

### 4.4 Statements of the October flood audit about the browser's stale data and the estimator (2026-11-10, `analysis/pulse-audit-2026-10/REPORT.md`)

- Item 5 (written before v39.1 shipped): "The service worker returns the cached USGS response first and refreshes in the background; the staleness label is driven by fetch time, not reading time. A returning visitor can see data up to 6 hours old labelled fresh for up to 15 minutes, and is one 15-minute cycle behind after that. Simulated effect of a 6-hour-stale view: rise error 11.4 to 19.0 percent, peak 3.9 to 14.4. The in-browser check of this behaviour has been listed as pending since June (TODO #19). How many people saw stale data is not observable."
- Item 3: "The estimator's Point of Rocks to Little Falls travel was 48 to 61 hours on the early rise, against roughly 13 hours observed, because the multiplier is taken from the lagged low flow. The iteration failed to converge on 22 of 54 rising ticks... The All Gauges tab showed 16 hours for the same trip at the same moment the estimator used 57. Magnitudes of the resulting raw error are unverified."
- Item 4: "All 8 scored predictions created 10-12T02 to 10-14T09 equal exactly 1.2 times the Little Falls reading the cron held, which was up to 70 minutes old."

## 5. The scoring and the accuracy line

### 5.1 What the headline accuracy counts today (code at HEAD)

- The line on the Learning tab is `meta.avgErrorPercent` (`src/ui/learning-ui.js:35`, status text "N validated | Avg err: X% | Last: ..."; dashboard tile `dash-gf-error` at `learning-ui.js:259`, shown to whole percent; "N valid / M total" at `learning-ui.js:257`).
- It is computed by the hourly job in `netlify/functions/scheduled-update.js` (lines 1734 to 1782 at HEAD): `metaData.sumAbsErrorPercent = (metaData.sumAbsErrorPercent || 0) + Math.abs(errorPercentCorrected);` and `metaData.avgErrorPercent = validCount > 0 ? metaData.sumAbsErrorPercent / validCount : null;` with `validCount = metaData.validValidations`. So it is a lifetime (cumulative) mean of the absolute percent error of the CORRECTED estimate against the Little Falls reading, since the last reset of `gf_metadata` (`resetAt`), not a moving window. The same fact is stated in `analysis/lf-ground-truth-bias-scoping-2026-08-28.md:66`: "`avgErrorPercent` is a lifetime MAPE of the **corrected** estimate against LF".
- What is counted: a validation adds to `sumAbsErrorPercent` and `validValidations` only when it is not hard-flagged and the bin read did not fail (`else` branch after `if (isHardFlagged) ... else if (binReadFailed)`). Soft-flagged validations are counted ("Both validated AND soft-flagged contribute to accuracy", comment at line ~1763). Hard flags at HEAD: Check 2 (stage-discharge contradiction) and Check 3 (low flow, high stage, only when ice is plausible) (CLAUDE.md "Two-Tier Anomaly Flagging").
- Validation window: a pending prediction is validated when `now >= validationDue` and the delay is at most `VALIDATION_MAX_DELAY_MS = 2.5 * 60 * 60 * 1000` (`shared/model.js:872`, since v34.0). `validationDue = now + travelGFtoLF` hours (`scheduled-update.js:1117`), so the truth is the Little Falls reading one computed GF to LF travel time after the prediction.
- One pending prediction at a time: the October audit (`analysis/pulse-audit-2026-10/REPORT.md`, section 2): "From 10-11T13 to 10-12T14, 26 hourly ticks, exactly one prediction was stored and scored." Number of validations accrued from 2026-11-09 to 2026-11-22: 439 to 461 valid (section 6).

### 5.2 Releases that changed what the headline counts, or how a validation is flagged or timed, with the release note's own words

| Release | Change | The note's own words about the effect on displayed accuracy |
|---|---|---|
| v32.3 (2026-02-21, before the range) | Accuracy excludes flagged observations | "Fix accuracy metric inflated by flagged observations. The accuracy formula (100 - avgErrorPercent) included all observations in the denominator, including ~60 ice-flagged ones with 15-30% errors... only non-flagged observations contribute to sumAbsErrorPercent and avgErrorPercent." |
| v33.0 (2026-02-21, before the range) | Two-tier flagging. Hard flags (Checks 2, 3, 5) skip learning AND accuracy; soft flags (Checks 1, 4) learned with the EMA clamped at +/-2 sigma and counted in accuracy | "Many of the ~60 flagged observations were likely legitimate estimation errors, not ice" |
| v34.0 (2026-02-26, before the range) | Validate against raw Little Falls (not LF minus a Seneca estimate); validation capped at 2.5 h after due; server-only learning | "(1) Seneca noise - was subtracting noisy 1% Seneca estimate from LF to approximate GF, adding +/-50-200 cfs noise; now validates against raw LF, correction naturally absorbs Seneca + ungauged area signal. (2) Timing jitter - was accepting validations with unbounded delay (0-48h); now capped at 2.5h after validationDue, rejecting stale validations where flow conditions changed too much." |
| v35.0 (2026-05-06) | Flow-state window 2 h to 6 h; bins and learning stats wiped | "the contaminated learning fields in `gf_metadata` (health stats preserved)" were zeroed; `resetAt` in the live metadata is `2026-05-06T23:19:57.981Z` (`analysis/snapshot-2026-11-10-gf.json`), so every headline value in section 6 counts from that date |
| v36.0 (2026-06-16) | Headline scores the corrected residual, prequentially; the EMA learns on the raw residual | "so the accuracy numbers described a model nobody saw ... the **headline** accuracy now scores the **corrected** residual, **prequentially** (the correction as it stood at prediction time)." "Correction bins carry over **without reset**" |
| v36.4 (2026-06-18) | Server travel-time iteration; the scoring due time uses the iterated multiplier (section 2.2) | "the low-flow validated estimate does shift ... and the sparse low-flow EMA bins re-learn against it" |
| v37.0 (2026-06-18) | Smoothed correction applied | "**Accuracy-series note:** because the corrected residual (and thus the published headline accuracy) changes, the accuracy series has a discontinuity at the v36 to v37 boundary - a methodology change, not a model regression." |
| v37.9 / v37.12 | Logging of hard-flagged validations; chart shows them as hollow rings | no change to the headline ("no model/learning/accuracy/estimate change") |
| v37.16 (2026-08-28) | Forecast (48 h) validation clock; NWS baselines retired; forecast accuracy reset on 2026-08-28 | "The error vanishes under steady flow (LF(t) ~ LF(t+travel)), which is why the published accuracy looked plausible; it is signed and concentrated on rising and falling limbs". "Accumulated forecast accuracy accrued under the broken comparison and needs `resetForecastAccuracy` to be interpretable". Not the nowcast headline. |
| v37.19 (2026-09-02) | Stage-error series excludes hard-flagged observations | "Moves a published number; no model, learning, correction or estimate change." "As of 2026-09-02T~01:00Z: n 315 to 297, sum 26.60 to 24.42, average 0.0822 against the published 0.0844 - a 2.70% overstatement." "Expect the displayed stage error to move as the clean series builds." |
| v37.20 (2026-09-02) | A failed CFS-bin read excludes the observation from learning and accuracy | "no change to the model, the correction formula or any displayed value under normal operation." "losing one observation is strictly cheaper than corrupting a bin or publishing an unscreened one." |
| v37.21 (2026-11-09) | Check 3 gated by ice plausibility | "Affects which validations are hard-flagged; no change to the estimate, the correction formula or any displayed value for a given set of bins." "15 validations were hard-flagged by Check 3 alone between 2026-09-16 and 2026-10-10 at 19-26 C water; their corrected errors were mostly under 10 %, and all were dropped from learning and accuracy." "**Consequence:** warm sub-1,500 cfs observations now reach Check 5 and all learned series". "**UNVERIFIED in production** until Little Falls drops below 1,500 cfs." |
| v39.0 (2026-11-09 commit, live 2026-11-10) | Check 5 no longer hard-flags; pre-observation clamp | quoted in full in 5.3 |

Not changing the headline but changing how it is shown: v37.12 (hard-flagged points drawn in the 7-day chart), v39.0 (f) ("Soft outliers become solid points on the 7-day chart and now enter its y-domain ... the 'Last Flag' panel shows hard flags only").

### 5.3 The v39.0 release note in full (`src/assets/CHANGELOG.md`, row v39.0; dashes normalised; nothing omitted)

> **Statistical outliers are learned, not dropped; the soft-flag clamp is computed from pre-observation statistics - MAJOR, server-only. This changes the learning rule itself (how every soft-flagged observation moves a bin) and what the headline accuracy counts; the estimator, weights, correction formula, `applyGFCorrection` and all client model code are untouched.** **What changed.** (1) Check 5 (statistical outlier, z > 3) no longer hard-flags. A z > 3 observation takes the existing soft path: it is learned through `updateCorrectionBin(…, isSoftFlagged = true)`, counted in the accuracy average, written to the validation history, scored on the shadow leaderboard and fed to its stage bin; hard flags now mean physical data corruption only (Checks 2 and 3). The z-score is now centred on the EMA (`emaMeanError ?? meanError`, new pure helper `classifyOutlier` in `shared/model.js`; was the lifetime mean) - the same centre the clamp uses; σ is still the lifetime σ, so z mixes an EMA centre with a σ around the lifetime mean, which inflates z when the two diverge. Strict `> 3`, gate `count ≥ 10`, and non-finite or zero σ → no flag, all unchanged. (2) `updateCorrectionBin` clamps from **pre-observation** statistics: σ_pre and the EMA centre are snapshotted before the raw error enters `sumErrorSq`, the gate is the PRE count ≥ 10 (was post-increment count ≥ 10, i.e. pre ≥ 9), σ_pre must be finite and > 0 (a zero-width clamp would freeze a bin; NaN must not reach the EMA), and the EMA recurrence runs from the pre-state centre with `??` (was `emaMeanError || meanError`: an EMA of exactly 0 is now honoured and the post-update mean is never mixed in). For a bin with a numeric non-zero EMA and no clamp the result is numerically identical (golden-tested). Lifetime sums still take the RAW error. Guaranteed bound for a clamped observation: |EMA step| ≤ α·2·σ_pre = **0.6·σ_pre**. **Why the clamp had to change.** The v37.x clamp width was 2σ of the POST-update statistics, so an extreme observation widened its own clamp: the step scaled as about 0.6·|e|/√(n+1), proportional to the error and not bounded. **The 2026-10-12 miss** (raw −4,275 cfs, `0-3000_rising`, n = 22, σ_pre = 435.6 cfs, EMA −226.3; these are the bin as snapshotted 2026-11-10, not provably its state on 2026-10-12): **had it been admitted through the pre-v39.0 post-stat clamp it would have moved the EMA by about 603 cfs (−226.3 → −829.0); in fact it was hard-flagged and never learned. Under the new rule it moves the EMA by 0.6·σ_pre = 261.3 cfs (−226.3 → −487.6).** The lifetime σ still jumps when a raw extreme enters the sums (435.6 → 1,004.5 cfs, 2.3×) - that is by construction, not fixed. **Why v39.0 and why MAJOR.** "v38" is skipped because the docs already use that label for the failed estimator gate (`analysis/v38_gate_verdict_2026-07-20.md`). MAJOR because it reverses the v33.0 decision to make statistical outliers hard flags and changes the learning rule for every soft-flagged observation, as v33.0 and v34.0 (the previous changes to learning admission) were; the level is the owner's to overrule before push. **Consequences, stated plainly.** (a) The headline accuracy will read WORSE for the same model: observations that were dropped are now counted (39 of the 54 hard flags logged since 2026-06-22 were Check 5, per the plan's live-log count). No reset. (b) Local-runoff misses now enter learning, clamped, and are bounded at 0.6·σ_pre per outlier; repeated outliers still accumulate. (c) No lock-out is possible. Replay of the ten 2026-10-16→18 `6000-12000_falling` rows (frozen n = 17 bin, σ = 173.6, EMA +401; fixture `test/fixtures/outlier-replay-2026-10.json`): all ten are z > 3 against the frozen bin, but fed sequentially only the first two stay outliers (the others drop under z = 3 as the bin moves and σ grows) and the EMA runs +401 → −556. The stale `6000-12000_falling` and `12000-25000_falling` bins unlock on their next visit; they are not hand-edited. (d) **The `EF_DISCREPANCY` soft path changes too**: pre-stat clamp and the pre-count gate (a bin holding exactly 9 observations is no longer clamped; it was). (e) **Stage bins get the same rule** (pre-stat σ and centre, pre-count ≥ 10, `sd > 0` guard, `??` centre) and now receive soft-outlier observations; the v37.19 clean stage-error series (`stageObsClean` / `avgStageErrorClean`, the displayed stage error) counts them too, so it may also read worse. (f) Soft outliers become solid points on the 7-day chart and now enter its y-domain (the domain is taken from non-hard-flagged readings); the "Last Flag" panel shows hard flags only (tooltip and How-It-Works text corrected). (g) The v37.20 bin-read-failure exclusion from learning AND accuracy is unchanged (owner default; its rationale - "Check 5 could not run" - no longer implies exclusion, filed in TODO). **New rows and strings.** `STATISTICAL_OUTLIER:z=…` appears only in rows written before v39.0 (hard, lifetime-mean centred); v39.0+ flag strings are `OUTLIER:z=…`. Each learned outlier writes an append-only `soft_outlier_event` row (own `observation_type`, never `validation_failure`) with validatedAt, predictionId, flowBin, flowState, actualCFS, predictedCFS, rawPredictedCFS, errorCFS, errorPercentRaw/Corrected, zScore, center, sdPre, learningError, clamped, emaBefore, emaAfter, binCountAfter, anomalyFlags, waterTempC, gateVersion; insert failure is non-fatal. `gf_metadata` gains `softOutlierValidations` (zeroed by the learning reset), `lastSoftOutlier`, `lastSoftOutlierReason`; `softFlaggedValidations` still counts every soft flag (EF discrepancy included), so the new counter separates them. The validation-history entry gains `outlierZ` (one decimal) for soft outliers only. `validation_failure` rows carry `gateVersion: 'v39.0'`; a hard-flagged (Check 2/3) observation that is also an outlier keeps `OUTLIER:z=…` in its flags and writes no soft counters or event row. **Provenance lag.** The offline analysis harnesses (`ci_backtest_harness.mjs`, `c45_gate.mjs`, `flow_state_floor_gate.mjs`) keep their local hard Check 5 (and pre-v37.21 Check 3) while importing the new shared `updateCorrectionBin`, so they no longer replay either version exactly (headers updated; the cross-check test now asserts the documented divergence for z > 3), and `EMPIRICAL_CI_90` (v36.1) was derived under the old gate and clamp; filed in TODO. The dead client `isGFOutlier` / `GF_OUTLIER_THRESHOLD` are marked dead. **Verification.** Tests 798 → 842 (835 at implementation, +7 from the independent post-implementation review; unit, replay fixture, integration, golden numbers; every mutation in the plan's lists caught). **Production behaviour is UNVERIFIED until a z > 3 validation occurs** (then `softOutlierValidations` ≥ 1, the bin count +1, a `soft_outlier_event` row, and no new `validation_failure` row for it). See `analysis/outlier-always-soft-plan-2026-11-09.md` (FINAL SPEC, option A1).

Where the note's words "accuracy will read worse" appear: "(a) The headline accuracy will read WORSE for the same model: observations that were dropped are now counted (39 of the 54 hard flags logged since 2026-06-22 were Check 5, per the plan's live-log count). No reset."

Supporting numbers in the plan (`analysis/anomaly-gate-rework-plan-2026-11-09.md:22-24`): "Lifetime (since v37.9 logging began, 2026-06-22): of the Check-5 hard flags, 29 of 35 had |corrected error| < 25 %, 21 < 15 % (as of 2026-10-19)." Live metadata after the release: hard flags stayed at 54 and soft flags rose from 165 to 170 between 2026-11-09 and 2026-11-22 (section 6).

## 6. A timeline of the app's measured accuracy as recorded at the time

Two different measures appear in the record. (i) The headline `avgErrorPercent` in `gf_metadata`: a lifetime mean over validated, non-hard-flagged observations of the corrected estimate against Little Falls, counted from `resetAt` = 2026-05-06T23:19:57.981Z (section 5.1). (ii) The hourly error of the number shown, computed by the earlier study from the job's own hourly log (`tick_log`) against Little Falls interpolated at the due time. The two are not the same quantity and the record does not contain both for the same dates.

### 6.1 Dated statements found (oldest first)

| Date | Number | Where it stands | What it counted |
|---|---|---|---|
| 2026-05-06 | learning stats zeroed; `resetAt` 2026-05-06T23:19:57.981Z | CHANGELOG v35.0; `analysis/snapshot-2026-11-10-gf.json` metadata | all headline figures below count from here |
| 2026-06-17 | "145 obs as of 2026-06-17; 5 cells empty, 6 more have count < 5" | `analysis/c45-bin-edge-diagnostic-2026-06-17.md:130` | correction-bin observations, not an error figure |
| 2026-08-28 | "314 validations / 6.94% mean error"; `gf_correction_bin` 28 rows | `TODO.md:110` (row 23, text written the day the forecast accuracy was reset); the figure is later called "the 6.94% comparison", "`avgErrorPercent` is a lifetime MAPE of the corrected estimate against LF" (`analysis/lf-ground-truth-bias-scoping-2026-08-28.md:66`) | the nowcast headline (lifetime corrected MAPE, valid validations) |
| 2026-08-28 | forecast (48 h) accuracy before its reset: +6h model 12.02% (n 3058) vs persistence 10.52% (n 1138); +12h 11.99% (3057) vs 13.23%; +24h 13.32% (3045) vs 18.76%; +48h 18.25% (3038) vs 21.11% | `analysis/forecast-accuracy-final-snapshot-pre-reset-2026-08-28.md` | the 48 h FORECAST under the pre-v37.16 timing; "Do not compare these to post-reset numbers" |
| 2026-09-01 | the 14 CFS correction bins sum to 307 = `validValidations` = `binWriteSuccesses`, 0 failures; the 14 `stage_*` bins sum to 295 | CHANGELOG v37.17 | counts of learned validations |
| 2026-09-02 | stage error: n 315 to 297 (clean), sum 26.60 to 24.42, average 0.0844 ft published vs 0.0822 ft clean ("a 2.70% overstatement") | CHANGELOG v37.19 | the stage-error series, not the CFS percent error |
| 2026-10-19 | of the Check-5 hard flags since 2026-06-22, "29 of 35 had [absolute] corrected error < 25 %, 21 < 15 %" (the source writes the absolute value with vertical bars) | `analysis/anomaly-gate-rework-plan-2026-11-09.md:22-24` | hard-flagged validations (dropped from the headline) |
| 2026-11-09 | 15 Check-3 flags between 2026-09-16 and 2026-10-10 at 19 to 26 C water "corrected errors were mostly under 10 %" | CHANGELOG v37.21; `analysis/anomaly-gate-rework-plan-2026-11-09.md:14` | hard-flagged validations |
| 2026-11-09 (snapshot taken 2026-11-09 19:23 local, i.e. 2026-11-10 about 00:23 UTC, before v39.0 went live) | **`avgErrorPercent` 7.278765388219517**; `totalValidations` 493; `validValidations` 439; `hardFlaggedValidations` 54; `softFlaggedValidations` 165; `lastValidation` 2026-11-09T15:00:48.922Z; `missedRuns` 656; `consecutiveRuns` 456; `avgStageErrorClean` 0.0812 ft (n 130) | `analysis/snapshot-2026-11-10-gf.json` (copy of the server `gf` endpoint; metadata block) | the live headline: lifetime corrected MAPE over 439 valid validations |
| 2026-10-08 to 2026-10-19 (audit written 2026-11-10) | "headline accuracy barely moved because 16 of 24 validations in that stretch were dropped"; corrected error 9.2 percent against raw 5.6 percent in the locked `6000-12000_falling` bin; "Median absolute error by displayed confidence: High 9.4, Medium 9.0, Low 9.0 percent"; "'Low' was showing on 50 of 72 calm pre-event ticks at a median error of 7 percent" | `analysis/pulse-audit-2026-10/REPORT.md` (first problem, and lines 113-114) | one event (the October flood), per the report's own caveat: "Every number below is an observation about this flood, not an estimate of general skill" |
| 2026-11-10 21:00 UTC to 2026-11-13 19:00 UTC | **5.75%** mean absolute error of the shown estimate, 71 hourly runs (raw error mean -6.21%); REPORT text "5.8%" | `analysis/por_revision_and_wave_2026-11-22/py_W/tables/W4_runs.csv` (phase OLD; I recomputed the mean of `abs(e_final)` over the 71 rows with a value: 5.75; raw mean -6.21); REPORT.md:25 | each hourly run of the job log, shown (corrected, capped) estimate against Little Falls at the due time |
| 2026-11-13 20:00 to 2026-11-15 06:00 UTC | 16.59%, 35 runs (raw mean +11.04%) | same table, phase TRANS (my recomputation) | same |
| 2026-11-15 07:00 to 2026-11-21 20:00 UTC | **16.04%**, 155 runs (raw mean +25.27%); the auditor: "16.04% over 155 hourly estimates ... 16.14% if the TRANS runs from 13 Nov 20:00 are included" | same table, phase NEW; `RESULTS_AUDIT.md` W-g | same |
| 2026-11-11 to 2026-11-13 and 2026-11-14 to 2026-11-21 | "2.6% mean absolute over 5 checks (11 to 13 Nov), 14.3% over 15 checks (14 to 21 Nov)"; the auditor "The job's own 15 checks gave 14.3%, so the checks slightly understated it" | `analysis/por_revision_and_wave_2026-11-22/PLAN.md:45` (first-pass claim, "reproduced"); `RESULTS_AUDIT.md` W-g | the job's own validation rows (about two a day), not all hourly estimates |
| 2026-11-22 (export 10:51 UTC) | **`avgErrorPercent` 7.4308108036142615**; `totalValidations` 515; `validValidations` 461; hard 54; soft 170; `lastValidation` 2026-11-21T23:00:56.199Z; `missedRuns` 659; `consecutiveRuns` 119; `avgStageErrorClean` 0.0786 (n 152) | `analysis/por_revision_and_wave_2026-11-22/data/raw/supabase/state_rows.json` (row `gf_metadata`; same in `data/tidy/state_other.json`) | the live headline (lifetime) |
| 2026-11-27 | the owner said the number was off on the rise of 26 and 27 November; first look: "With the app's own clock the 17 hourly runs from 7 am to 11 pm Eastern on 26 November all read 26 to 61% low"; "Average miss of the app as shown: 34% on the app's own clock" (46 runs, 25 Nov 18:01 to 27 Nov 15:01 UTC) | `analysis/clock_first_look_2026-11-27/README.md`; `TODO.md` D28 ("first look, not verified"); later study verdict "TOO LONG" (clock) | hourly runs on a rise, truth taken at the app's own clock; marked by its author as not verified |

Facts about the headline series: between the two snapshots (2026-11-09 and 2026-11-22) `avgErrorPercent` moved from 7.2788 to 7.4308, `validValidations` from 439 to 461 (22 more), `hardFlaggedValidations` stayed 54, `softFlaggedValidations` went 165 to 170, `missedRuns` 656 to 659. No other snapshot of `avgErrorPercent` or its counts between 2026-08-28 (6.94%, 314) and 2026-11-09 (7.28%, 439 valid) was found in the repository, the `.claude/` handoffs, or git history of the documents (I searched all `*.md` and `*.txt` for `avgErrorPercent`, "mean error", "average error", "N validations", "hard-flag" with a number).

D25 (`TODO.md`): "Has the error come back down after the USGS revision? ... about 2026-12-01 ... Orchestrator's expectation, to be tested: near the level before the revision (5.8%). Read-only."

The job's own validation checks of 2026-11-11 to 2026-11-21 (the 20 rows of `validation_log` in `analysis/por_revision_and_wave_2026-11-22/data/raw/supabase/validation_log.json`; corrected error `errPctCorr` in percent, my reading of the file):
- 2026-11-11 10:00 to 2026-11-13 17:00 (5 checks): -2.73, +4.71, -0.66, +4.18, -0.68 (mean absolute 2.59).
- 2026-11-14 08:00 to 2026-11-21 23:00 (15 checks): +13.17, +11.19, +23.19, +17.07, +29.47, +14.00, +6.89, +10.63, -4.58, +31.64, -0.49, +20.88, +11.00, +12.50, +8.29 (mean absolute 14.33).
- All 20 are in flow bin `0-3000`; none is hard-flagged; 5 are soft-flagged `EF_DISCREPANCY` (28%, 26%, 32%, 32%, 31% in the flag strings); none carries an `OUTLIER` flag.
- The headline between the snapshots of section 6.1: `sumAbsErrorPercent` 3195.378 to 3425.604 (+230.226) over 22 added valid validations, i.e. 10.47 per added validation (my arithmetic from the two snapshots).
- In the 2026-11-22 `gf_metadata` row the fields written by the v39.0 path (`softOutlierValidations`, `lastSoftOutlier`) are absent and `lastFlagged` is still 2026-10-29T16:00:44.774Z (reason `STATISTICAL_OUTLIER:z=3.5`, a pre-v39.0 hard flag). The v39.0 code writes those fields only when a z > 3 observation is learned (`isSoftOutlier`), so no such observation is recorded through 2026-11-22.

### 6.2 What the earlier study (`analysis/por_revision_and_wave_2026-11-22/REPORT.md`, 2026-11-23) and its `RESULTS_AUDIT.md` say

The question: "why did the error go from about 7% to about 15%?" (`REPORT.md:7`; the "about 7%" and "about 15%" are the owner's words; the record does not say which measure he saw).

Headline: "Measured on every hourly estimate, the error of the number shown in the app was **5.8% before the revision and 16.0% after it**." (`REPORT.md:25`.)

Corrections by the third auditor (`RESULTS_AUDIT.md`, closing section): "about 21% high after is 25.3% on hourly scoring"; "about 7% low before is 6.2%"; "since 14 Nov off by about 14% is 16.0% on all hourly estimates (the 14.3% is the check-based figure)". Raw estimate against Little Falls: "6% too low before, 25% too high after" (`REPORT.md`, section 3); against Little Falls plus withdrawals: "OLD 32 runs, e_raw -3.16, e_adj -24.41; TRANS 35, +11.04 / -15.85; NEW 98, +25.03 / -8.09" (R-e; "'Before' rests on one day").

Data used: the job log `tick_log` (305 rows, exported 2026-11-22 about 10:51 UTC, rows created before 2026-11-22 10:30 UTC), `validation_log` (20 rows), `state_rows.json` (97 rows), USGS records frozen with checksums (`data/MANIFEST.json`), and a replay of the production code (`replay/`, "Re-runs the production prediction code (frozen exports of three commits) on every hourly run of the job log"). The first row of the job log is 2026-11-10 21:00:56 UTC (`W4_runs.csv` seq 1). `REPORT.md` section 8: "Every result computed twice, blind, in Python and in R."

How the study ruled out the app's updates and the move to the new USGS service (exact words and data):

1. `REPORT.md:105-108`: "**The app updates:** the estimate code is byte-identical in the three versions that ran in those days. **The move to the new USGS service on 17 November:** every reading the job logged equals USGS's record before and after the switch; no break in the error larger than about 3 points could be hidden." Headline at `REPORT.md:13`: "It is not the app updates and not the move to the new USGS service."
2. The code comparison, `replay/R8A_CODE_DIFF.md`: "Commits: v39.2 = f760635 (10 Nov 15:16 EST), v39.6 = 20ed8d8 (10 Nov 17:21 EST), v39.11 = cd7b0c3 (17 Nov 11:12 EST)... Runs by version in the job log: v39.2 rows 1 to 2 (10 Nov 21:00 and 22:00), v39.6 rows 3 to 191 (to 17 Nov 16:00), v39.11 rows 192 to 305 (from 17 Nov 17:01:02, `src` = `new` on all of them). Method: function bodies were cut out by name (text from `function NAME(` to the closing brace at column 0) and compared byte for byte with `diff`/MD5; the main handler's steps 1 to 3 (fetch, store history, load history), the ice-flag block and step 5 (make the prediction) were compared the same way. 'Prediction path' = everything between the USGS request and the `makeGFPrediction` return value, plus the history store." Answer: "The model code is identical in all three versions: `makeGFPrediction`, `storePoRHistory`, `getPoRFromHistory`, `loadCorrectionBins`, the handler's history and predict steps, and all of `shared/model.js` (MD5 59ee150b... in all three, and at HEAD) are byte-identical. What changed is only how the readings arrive: v39.6 adds a log-only Edwards Ferry tail inside `fetchUSGSData`; v39.11 adds the new-service request and adapter in front of the same parsers." The auditor's note (R-g): "the code was unchanged on the prediction path (tool audit, note 14)".
3. The input equality test, `ANALYSIS_SPEC_R.md` section R8(a): "For used runs, compare each logged current reading with the current record at its logged reading time: `in_lf_q`, `in_lf_h`, `in_mono_q`, `in_goose_q`, `in_sen_q`, `in_br_q`, `in_ef_h`, `in_por_h`, and `in_por_q` for runs with `cur_label = new` only." Result (`RESULTS_AUDIT.md` R-g): "`R8_inputs` reproduces in both languages: every logged input equals the record except seq 212's Point of Rocks reading."
4. The break test, `ANALYSIS_SPEC_R.md` R8(a): "in phase NEW, `e_raw_s0` of runs before the switch against runs after it" with a day-block interval. Numbers (`py_R/metrics.csv`, R8): raw error mean before the switch 25.99% (55 runs), after 24.88% (100 runs); difference -1.12 points, interval -3.16 to +1.68. Auditor caveat (R-g): "the interval means only a break larger than about 3 points would have shown. The same split on term 1 gives -2.7 (rule A, interval -4.2 to -0.8) and -2.5 (rule C, -4.2 to -0.45). The two sides of the switch also differ in river conditions, so a smaller effect of the switch could be hidden in them. Say 'no break larger than about 3 points'".
5. Scope notes from the same documents: the window of the job log starts 2026-11-10 21:00 UTC, so the "before" side of the revision comparison is 4 UTC days of hourly runs ("The OLD phase is 4 UTC days (10 Nov has 3 runs)", `RESULTS_AUDIT.md`). The code comparison covers the server versions v39.2, v39.6 and v39.11 and the server files only (`R8A_CODE_DIFF.md`: "`netlify/functions` tree of each commit"). I searched `REPORT.md`, `RESULTS_AUDIT.md`, `PLAN.md`, `PLAN_AUDIT.md`, `TOOL_AUDIT.md`, `replay/R8A_CODE_DIFF.md`, `replay/README.md`, `replay/LOG.md`, `replay/FIDELITY_SPEC.md` for "v39.0", "v39.1", "v39.7", "v39.9", "service worker", "browser", "stale", "cached": no match. "v39.12" and "v39.13" appear only as later server-file commits (`R8A_CODE_DIFF.md:97,103`: `shared/usgs-adapter.js` gains two comment lines; `TOOL_AUDIT.md:174`; `PLAN_AUDIT.md:172`). The study did not examine what browsers displayed (`REPORT.md:169` mentions "what you saw on your phone"). The function list of `R8A_CODE_DIFF.md` does not include `updateCorrectionBin`, `validatePendingPredictions` or `sync-learning.js` (grep for those names in that file returns nothing), and no browser file is compared.
6. The study's own "what could not be answered" (`REPORT.md` section 6) includes: "Whether the daily cycle of the error changed slightly with the revision (4 days before is too few). Everything here is one revision, one low-water spell, one week after the revision."

### 6.3 Where the earlier study's measure stands against the releases (facts only)

- First job-log row: 2026-11-10 21:00:56 UTC (`W4_runs.csv` seq 1), written by v39.2. By then v39.0 (commit 2026-11-09 20:10 local, UTC-5) and v39.1 (commit 2026-11-10 13:45 local; first push failed in Netlify's build, `analysis/stale-cache-fix-plan-2026-11-10.md:291`) were already live, and the one-bin reset of `12000-25000_steady` had been done (section 7). No job-log row exists from before v39.2 (`tick_log` is introduced by v39.2).
- The "before" window of the study (71 runs, 2026-11-10 21:00 to 2026-11-13 19:00 UTC) therefore ran entirely on the v39.0 learning rule; the study's own record of server code versions (R8A) starts at v39.2.
- Headline `avgErrorPercent` values on file are 6.94% (2026-08-28), 7.28% (2026-11-09, before v39.0), 7.43% (2026-11-22).

## 7. Other dated events that sit beside the releases

All times UTC unless marked local (local = UTC-5 in November).

### 7.1 Resets and manual changes of the learning

| When | What | Who | Why | Source |
|---|---|---|---|---|
| 2026-05-06 (`resetAt` 2026-05-06T23:19:57.981Z; `resetReason` "flow_state_window_fix_v35.0") | all `gf_correction_bin` rows (CFS and `stage_*`), the pending prediction, the shadow leaderboard wiped; contaminated learning stats in `gf_metadata` zeroed (health fields kept) | the v35.0 release ("What changes in data" in the diagnostic); the executor is not named in the documents I read | "Bins were filled under the broken rule, and Supabase does not retain per-observation raw records ... Reset was the methodologically clean alternative." Production buckets had shown "3 rising / 87 steady / 3 falling" | `analysis/flow_state_window_diagnostic.md`, CHANGELOG v35.0, commit `9118c31` message, `analysis/snapshot-2026-11-10-gf.json` |
| 2026-05-28 05:02:37 (`shadowServerMigration`) | shadow-model leaderboard reset on first server-side round | v35.4 release | shadow models moved to the server | `analysis/snapshot-2026-11-10-gf.json`; README line 223 |
| 2026-08-28 16:24:23 | `resetForecastAccuracy` (PIN-gated endpoint): `gf_forecast_metadata` and `gf_forecast_pending` cleared, `audit_log` entry written. "Nowcast untouched as intended - `gf_correction_bin` still 28 rows, 314 validations / 6.94% mean error, both advisories unchanged." | "user supplied the PIN" (the owner) | forecast accuracy had accrued under the v37.16 timing defect | `TODO.md:110`; `analysis/forecast-accuracy-final-snapshot-pre-reset-2026-08-28.md` |
| 2026-09-03 21:00:36 (`legacyStageFrozenAt`) | the legacy stage-error average latched (frozen, not reset) | the first cron run after the outage (v37.19 code) | v37.19 | `analysis/snapshot-2026-11-10-gf.json`; TODO.md:314 |
| 2026-11-10 about 17:30 UTC (record captured 17:30Z; local 12:30 per commit `cc3440c` at 12:31 local) | one-bin reset: the `12000-25000_steady` flow bin and its paired `stage_12000-25000_steady` bin deleted (`gf_correction_bin` rows 30 to 28) | "Manual single-bin reset approved by the owner on 2026-11-10" | "One observation of +9,743 cfs. Blended with the hierarchical fallback it subtracted about 2,680 cfs from any steady estimate in the 12,000-25,000 band, in the unsafe (under-read) direction." Both bins were created by one validation at 2026-10-13T07:00:18Z, "a rising-limb miss labelled steady, on a row where the 120 percent ceiling bound". Flow-bin counts now sum to one less than `validValidations`, on purpose. | `analysis/bin-reset-2026-11-10-12000-25000-steady.json`; `TODO.md` A2; `.claude/HANDOFF-2026-11-10-evening.md` |
| after 2026-05-06 | no full learning reset is recorded: `resetAt` in the 2026-11-22 export is still 2026-05-06T23:19:57.981Z | - | - | `data/raw/supabase/state_rows.json` of the earlier study |

The admin `audit_log` rows (v37.8 onward) live in the database; the repository holds no export of them (see section 9).

### 7.2 Outages and failed runs of the hourly job

| When | What | Source |
|---|---|---|
| 2026-03 (before the range) | "270h outage resolved" (v34.19, 2026-03-17) | README.md:232 |
| 2026-06-18 | "the ~2h outage on 2026-06-18" masked by the silent early return (fixed in v37.2) | `analysis/cron-failping-fix-2026-06-18.md:22` |
| 2026-09-02 13:00:32 to 2026-09-03 21:00 | "the hourly cron has not run since 2026-09-02T13:00:32Z" (handoff written 2026-09-03); "RESOLVED: the cron resumed on its own by 2026-09-03T21:00Z (first post-outage write `legacyStageFrozenAt`). Root cause was never diagnosed." Ruled out: "the deploys (stopped 14:00Z, first deploy 14:59Z), USGS (both URLs 200, fast, parse ...". The counter `missedRuns` (gap-derived on the next successful run) read 656 on 2026-11-09 | `.claude/HANDOFF-2026-09-03.md:17,39,42`; `TODO.md:314` |
| 2026-11-16 18:00 to 2026-11-17 16:00 | 25 job-log rows with `err` = "Failed to fetch USGS data" (`out` = error), in 15 distinct UTC hours (2026-11-16: 18, 20, 22, 23; 2026-11-17: 00, 03, 04, 05, 07, 08, 10, 12, 14, 15, 16); several hours have 2 or 3 rows. Cause: "USGS is deliberately degrading `waterservices.usgs.gov` ahead of switching it off on 2027-02-22 (4 to 30 s per request since 2026-11-16 18:00 UTC)". On 2026-11-17 the owner reported "a slow app, an empty Creeks tab and repeated alert emails about the hourly job". | `data/raw/supabase/tick_log.json` of the earlier study (my count); `replay/LOG.md:9`; `.claude/HANDOFF-2026-11-19.md:13` |
| `missedRuns` counter | 656 (2026-11-09, still 656 on 2026-11-14 17:00 per `analysis/v39.10-gauge-list-plan-2026-11-14.REAUDIT.md:107`); 659 from the 2026-11-19 handoff through the 2026-11-27 day check ("659 missed in total (unchanged since the switch)") | handoffs 2026-11-10, 2026-11-19, 2026-11-23; `analysis/forecast-archive-limit-plan-2026-11-26.DAY_CHECK.md:60` |
| after the move | 45 consecutive runs at 2026-11-19 08:09; 154 at 2026-11-23 21:01; 251 at 2026-11-27 22:01 | handoffs; DAY_CHECK |

### 7.3 Environment settings and database settings

| When | What | Source |
|---|---|---|
| 2026-08-28 | `ADMIN_PIN` appeared in a session transcript; rotation deferred ("not now", 2026-11-10); still pending in handoffs through 2026-11-23 ("never raise ADMIN_PIN rotation unless the owner asks") | `.claude/HANDOFF-2026-09-03.md:91`, `HANDOFF-2026-11-10-morning.md:27`, `HANDOFF-2026-11-23.md:77` |
| to 2026-11-09 | `HEALTHCHECKS_PING_URL` unset: "There is still no stall alerting" | `TODO.md:314` |
| 2026-11-10 00:46:54 | `HEALTHCHECKS_PING_URL` set in Netlify (all contexts), redeployed. "UNVERIFIED: whether healthchecks.io received the ping" | `.claude/HANDOFF-2026-11-10-morning.md:14` |
| 2026-11-10 | Netlify build command ends with `SW_DIST_TEST=1 node --test test/sw-runtime-caching.test.mjs` (commit `5d36cb5`) | `.claude/HANDOFF-2026-11-10-evening.md` |
| 2026-11-10 18:01:04 | Supabase pg_cron job 2 `potomac-learning-job` (`*/15 * * * *`, calling the edge function `potomac-learner`, deployed 2026-01-14, not in the repo) paused in the session, approved by the owner ("do what you recommend"). Last run 18:00:00; 28,792 runs recorded in total. Its function wrote nine `rise_event` rows, `metadata/system`, `snapshot/current` (none read by the app at HEAD; "HEAD app code does not read 'snapshot' or 'metadata' rows"); it did not write correction bins | `analysis/orphan-writer-2026-11-10/CHANGES.md` section 1; `verdict.md` points 4 to 8 |
| 2026-11-13 15:27:42 to 15:30:54 | row-level-security policy "Allow public access" (ALL, role public, USING true, WITH CHECK true) on `potomac_observations` dropped by the owner in the Supabase SQL editor (the assistant's two attempts were declined at the confirmation step). Before: gateway log 24 h "all with role `service_role`" (1,081 requests; no `anon` request); lifetime "194 inserts ever made as `anon` (first seen 2026-01-14, the setup period)"; after: four policies remain ("Allow public reads" SELECT true; three service-role policies); 16:00 run wrote as before (`tick_log` 16:01:02.254, `err` null); verifier: "PASS WITH GAPS", "No live write attempt as `anon` was made". | `analysis/orphan-writer-2026-11-10/CHANGES.md` section 3 |
| 2026-11-13 17:02:27 to 17:52:29 | job 2 unscheduled; edge function deleted, `public.run_potomac_learning()` dropped, rows `rise_event`, `metadata`, `snapshot` (9, 1, 1) deleted, the last three steps by the owner | `analysis/orphan-writer-2026-11-10/CHANGES.md` section 4 |
| by 2026-11-17 17:01:02 (exact time of setting not recorded) | `USGS_API_KEY` added by the owner in Netlify (not marked secret; "Limit 1,000 requests an hour, shared by the hourly job (3 an hour) and `/api/usgs` (at most about 150 an hour)"). First job run with `src` = `new`: 2026-11-17 17:01:02; all 114 runs of v39.11 in the study's job log have `src` = `new`. The first v39.11 Netlify build failed because "its build environment carries the real `USGS_API_KEY` and 36 older tests took the new path" (fixed by `962e71e`) | `.claude/HANDOFF-2026-11-19.md:28,63,71`; `replay/R8A_CODE_DIFF.md` |
| not recorded | `USGS_SOURCE` (set to `old` to force the old service) and `USGS_API_KEY_APP` ("if ever set"): no document records either being set; TODO D8 "Not confirmed: does a changed Netlify variable ... need 'Trigger deploy' before the functions see it?" | `TODO.md:287`; `.claude/HANDOFF-2026-11-19.md:71` |
| not recorded | `NWS_ARCHIVE` (kill switch `off` for the v39.15 archive): no document records it being set | CHANGELOG v39.15 |
| standing rule | "Rule for later pushes: not within two minutes of the top of an hour, so a deploy never overlaps the hourly run"; "Pushing to `main` auto-deploys in about 45 s" | handoffs 2026-11-10, 2026-11-19 |

### 7.4 Data and river events

| When | What | Source |
|---|---|---|
| 2026-07-09/10; 2026-07-22 | local-runoff misses (five consecutive flagged misses, "a silent 44h hole" in the chart; a -21% hard-flagged under-read on 2026-07-22 at 07:13) | CHANGELOG v37.12, v37.15 |
| 2026-09-16 to 2026-10-10 | 15 validations hard-flagged by Check 3 at 19 to 26 C water | CHANGELOG v37.21 |
| 2026-10-08 to 2026-10-19 | the October flood: Little Falls 1,330 cfs (10-09) to a 24,300 cfs crest (2026-10-14 14:45Z), about 6,000 cfs by 10-19; the 2026-10-12 miss (raw -4,275 cfs, `0-3000_rising`, hard-flagged and never learned); 10 consecutive `6000-12000_falling` validations hard-flagged on 2026-10-16 to 18 | `analysis/pulse-audit-2026-10/REPORT.md`; CHANGELOG v39.0 |
| 2026-10-08 21:05 to 2026-11-13 18:55 | the span of the Point of Rocks readings that USGS rewrote | `REPORT.md` section 3 |
| **2026-11-13 19:41:13** | **USGS correction of Point of Rocks**: "One batch, stamped 2026-11-13 19:41:13 UTC, rewrote 10,306 readings from 8 October 21:05 to 13 November 18:55 UTC. Of the 9,251 of them that we could compare with a copy saved earlier (that copy ends on 9 November), 9,214 changed." Size grows from +11 cfs (+1%) on 9 Oct, +258 (+10%) on 25 Oct, +324 (+18%) on 31 Oct, +409 (+29%) on 9 Nov, +28 to +33% for 10 to 13 Nov. "Nothing else among the model's inputs was revised". Last job run with an old reading: 2026-11-13 19:00:56 (seq 71, stored history ends 17:55, 1,420 cfs); first with a revised reading: 20:00:56 (reading 19:35, 1,780 cfs). USGS field notes: "Debris - Moderate" on 3 Sep and 8 Oct, "Clear" on 10 Nov; hand measurement 8 Oct 1,510 cfs at 1.20 ft, 10 Nov 1,980 cfs at 1.20 ft. The record is "still provisional" | `analysis/por_revision_and_wave_2026-11-22/REPORT.md` section 3; `replay/LOG.md:10` |
| 2026-11-16 18:00 | the old USGS service becomes slow (4 to 30 s per request); switch-off date 2027-02-22 | `.claude/HANDOFF-2026-11-19.md:13` |
| 2026-11-17 | **the service move**: v39.11 server job on the new service (commit 11:12 local = 16:12 UTC; first `new` run 17:01:02 UTC); v39.12 `/api/usgs` (commit 12:35 local = 17:35 UTC); v39.13 browser (commit 12:56 local = 17:56 UTC; "deployed 2026-11-17 18:04 UTC") | commits; `.claude/HANDOFF-2026-11-19.md:5` |
| 2026-11-19 | Step 3 (job minute): "leave it" (owner). Replay: a fresher Point of Rocks reading is 0.35 points WORSE on rising water (95% interval 0.22 to 0.49; 9.03% against 8.67%; 11,587 pairs) | `.claude/HANDOFF-2026-11-19.md:34`; `analysis/replay_lag_2026-11-17/replay_lag_FINAL.md` |
| 2026-11-22 to 2026-11-23 | the earlier study run and reported; remedies D22 (withdrawals) NOT pursuing, D23 (eel-season wave) parked, D25 check due about 2026-12-01 | `TODO.md` D22, D23, D24, D25 |
| 2026-11-26 and 2026-11-27 | rise of 26 and 27 November: the owner said the number was off; first look and clock study (verdict "TOO LONG"), cap study (KEEP) | `TODO.md` D27, D28; `analysis/clock_study_2026-11-27/REPORT.md`; `analysis/cap_study_2026-11-26/REPORT.md` |

## 8. Earlier tests of "would another version have done better"

No document in `analysis/` replays two released versions of the whole app against each other on the same data. What exists are (a) replays of one production code body under counterfactual inputs or rules, (b) pre-registered gate tests of a candidate change against the production baseline, (c) one code-identity check across three versions. Results in one line each (dates are of the verdict documents):

(c) Code-identity check across versions
- `analysis/por_revision_and_wave_2026-11-22/replay/R8A_CODE_DIFF.md` (2026-11-22/23): prediction-path code of v39.2, v39.6, v39.11 compared byte for byte and replayed on every hourly job-log run (2026-11-10 to 2026-11-22); result: identical prediction path; the error break across the service switch -1.12 points (interval -3.16 to +1.68). Details in section 6.2.

(a) Replays of one code body under changed inputs or rules
- `analysis/replay_lag_2026-11-17/replay_lag_FINAL.md` (2026-11-18): production model on 15 years of hourly data with a fresher Point of Rocks reading versus one hour older; fresher is +0.35 points worse on rising water (95% interval +0.22 to +0.49; 9.03% vs 8.67%; 11,587 pairs), +0.04 overall (124,631 hours); owner decision 2026-11-19 "leave it" (job stays at minute :00).
- `analysis/pulse-audit-2026-10/` (REPORT 2026-11-10): the real server `makeGFPrediction` replayed on 313 hourly ticks of the October flood (2026-10-08 to 10-21; per-gauge reporting lags fitted to the logged predictions; for the Little Falls lag "at 10 min, 37 of 41 values reproduce exactly", `REPLAY_NOTES.md:50`) with component ablations ("Measured tributaries were the load-bearing component: dropping them raises error by 22 to 32 points on the onset and rise", REPORT lines 43-44); one event, "not an estimate of general skill". Code audited: `573d8eb` (v37.21), "the estimator is identical to the v37.20 that ran during the flood".
- CHANGELOG v39.0 (2026-11-09 plan `analysis/outlier-always-soft-plan-2026-11-09.md`, fixture `test/fixtures/outlier-replay-2026-10.json`): the 2026-10-12 miss (raw -4,275 cfs, bin `0-3000_rising`, n = 22, sigma_pre 435.6) "had it been admitted through the pre-v39.0 post-stat clamp it would have moved the EMA by about 603 cfs (-226.3 to -829.0) ... Under the new rule it moves the EMA by 0.6 sigma_pre = 261.3 cfs (-226.3 to -487.6)"; ten 2026-10-16 to 18 `6000-12000_falling` rows replayed: "fed sequentially only the first two stay outliers ... the EMA runs +401 to -556".
- `analysis/cap_study_2026-11-26/REPORT.md` (2026-11-27): ten looser cap rules against the 120% cap, 2012-2026: "Verdict: KEEP"; "None of the ten looser rules is better. Each one is worse"; caveat added later the same day: the study took its truth on the app's own Great Falls to Little Falls clock, which the clock study found 1.7 to 1.9 times the longest value the measurement allows.
- `analysis/onset_correction_2026-11-25/REPORT.md` (2026-11-25): a gradual hand-over from the steady to the rising correction on rise onsets: verdict "UNCLEAR" (6 of 8 conditions); lowers the error on rising hours below 25,000 cfs by 0.66 points in 2020 to 2026, but a half-and-half mix gives 0.56 of that; nothing built.
- `analysis/clock_build_2026-11-27/REPORT.md` (2026-11-27): scoring at the measured Great Falls to Little Falls clock versus today's clock, 15-year replay: "changes little ... About one reading in five is badly low when Little Falls is rising, under today's clock and under the measured one. The shown number moves by less than half a percent on average"; "It cannot show that the new clock is better."

(b) Pre-registered gate tests of a candidate against the production baseline
- `analysis/c45-phase1-flow-interp-plan-2026-06-18.md` and `c45_gate.mjs` (2026-06-18, 110,548 validated observations): full-width interpolation REJECT (pooled MAE +1.84%); +/-12% on all boundaries REJECT (25-50k median +5.73%); +/-12% on 3k/6k/12k only ACCEPT (pooled median -0.72%, MAE -1.12%, RMSE -0.60%); shipped as v37.0.
- `analysis/flow-state-floor-gate-findings-2026-06-18.md` (2026-06-18): continuous-taper floor for the flow-state classifier vs live baseline at v37.2: REJECT, "close 0a as low-leverage"; nothing shipped.
- `analysis/multipending-learning-findings-2026-06-19.md` (2026-06-19): learning from every hourly prediction vs one pending at a time, 126,916 hourly rows: "QUALIFIED PASS - recommend REJECT / DEFER on cost-benefit"; not built.
- `analysis/v38_gate_verdict_2026-07-20.md` (2026-07-20): divergence-gated Edwards Ferry trust (the planned "v38.0") on the same 126,916 + 812 rows: "NO parameter cell passes. v38.0 is NOT implemented" (best cell +10% event improvement vs 25% required); led to the v37.13 advisory.
- `analysis/rising-limb-travel-verdict-2026-11-11.md` (A7, 2026-11-11): three changes to the raw estimator (A: PoR-delta only on PoR; B: higher of LF and PoR for the travel lookup while PoR rises; C: both) vs the production baseline over 21 large rises: "FAIL. No arm meets every criterion"; per `.claude/HANDOFF-2026-11-12.md:18`: "Arms A and C pass the originally approved thresholds (rising-limb gain +36.6% and +36.1%) but make the DISPLAYED value worse (5.5% and 8.3%); arm B gains only 6.0%".
- `analysis/multipending-responsiveness-verdict-2026-11-12.md` (A6, 2026-11-12): production model (v39.6 server code) under "single" vs "multi" pending learning, 2012-12 to 2026-11: "FAIL"; displayed error early in rises "13.0 percent WORSE (95 percent interval 32.5 percent worse to 0.3 percent better)".
- Calibration studies of February 2026 (`analysis/horserace_v2_audit.md`, `powerlaw_refit_audit.md`, `backtest_117k_audit.md`, `travel_time_audit.md`, `verification_report.md`; dated 2026-02-18 to 02-20 in their headers): component calibrations on 117,704 hourly observations, before v35.

Not found in `analysis/` (by file names and the verdict documents listed above; not every file was opened): any study that compares the app's estimate (or error) under v37.x code against v39.x code on the same inputs; none that replays the v39.0 learning rule against the v37.21 rule over a full history (the v39.0 evidence is the two cases above plus 842 unit tests).

## 9. Not established

Problems first.

1. Which number the owner saw as "about 7%" and "about 15%". The documents record only the question ("why did the error go from about 7% to about 15%?", `TODO.md` D24; `.claude/HANDOFF-2026-11-23.md:13`). Candidates on file measure different things: the headline `avgErrorPercent` (7.28% on 2026-11-09, 7.43% on 2026-11-22, lifetime, nearly flat); the job's own checks (2.6% over 5 checks, 14.3% over 15); hourly shown-estimate error (5.75% before, 16.04% after). I did not link the owner's figures to any of them.
2. The hourly error of the app's estimate before 2026-11-10 21:00 UTC. `tick_log` begins with v39.2 (`f760635`); before it the record holds only aggregates (`gf_metadata`) and 7-day validation history (CHANGELOG v39.2: "clean validations dropped after 7 days"). The earlier study's "before" is 71 hourly runs over 4 UTC days, all after v39.0 and v39.1 were live. No dated hourly series exists in the repository for June to October 2026. The October audit replays 313 ticks of 8 to 21 October rather than reading logged estimates.
3. What browsers actually showed on any date. No client-side value is logged (tech-appendix line 582: "Not logged: ... client-side telemetry"); no document compares browser values with server values; the October audit states "How many people saw stale data is not observable"; CHANGELOG v37.10 lists in-browser verification as "a pending manual gap"; CHANGELOG v39.1 and v39.13 list browser behaviour as "Not verified live"/"Unverified, needs a real browser". Whether the service worker of v37.10 to v39.0 served stale river data to the owner's device is not established.
4. Release (deploy) times. Only commit times and a few stated times are on file (v39.13 deployed 2026-11-17 18:04 UTC; v37.21 "live, independently verified 2026-11-10T01:02Z"; v39.0 live before the v39.1 push attempt of 2026-11-10 13:45 local). The exact time v39.0 went live is not recorded in the documents I read; the owner's approval to push is recorded as pending in `.claude/HANDOFF-2026-11-10-morning.md` and the push date is not stated. Deploy times for v35 to v37.20 were not collected.
5. The origin of USGS's correction decision and its exact size after 8 October: the study's own limits apply ("How exact the revised record is day by day ... is not established"; "USGS may change it again at its next visit").
6. v39.0 in production: "UNVERIFIED until a z > 3 validation occurs". The 2026-11-22 metadata has no `softOutlierValidations` field (section 6.2), so no learned outlier is recorded through that date. Later data was not available.
7. The `audit_log` rows (admin resets since v37.8, 2026-06-21) and `gf_validation_history` are in the database; the repository holds no export, so I cannot list every admin reset beyond `TODO.md` row 23 (2026-08-28) and the bin reset of 2026-11-10. `resetAt` is unchanged at 2026-05-06T23:19:57.981Z in the last export (2026-11-22), which is the only evidence that no full reset occurred after that date.
8. Whether the tests currently pass, and whether the GOLDEN and characterization tests were green at every deploy: not run by me. Evidence on file: deploys are gated on `npm test` since v35.6; two Netlify builds (v39.1, v39.11) and the v39.9 first push failed on test or environment problems and were fixed by follow-up commits.
9. Deploy-time environment values: whether and when `USGS_SOURCE`, `USGS_API_KEY_APP` or `NWS_ARCHIVE` were ever set, the exact time `USGS_API_KEY` was added, and whether a Netlify variable change needs "Trigger deploy" (TODO D8: "Not confirmed").
10. The owner's days: which device and which screen showed the numbers he compared; the handoffs record phone checks of v39.7, v39.8, v39.10, v39.14 as reported good (e.g. `.claude/HANDOFF-2026-11-12.md:48`, "phone check done. good.") but no values.
11. The number of releases between 2026-11-22 and 2026-11-28 that could change behaviour: only v39.15 and v39.16 (logging) are on file for those days; no accuracy figure for 2026-11-22 to 2026-11-28 other than the first-look statements of 2026-11-27 (marked "first look, not verified" by their author).
12. Section 1 touch codes are my reading of the notes and diffs; the CHANGELOG and tech-appendix version notes were read in full for v39.0 to v39.16 and v37.x to v36.x rows via the CHANGELOG, but I did not read every per-version paragraph of `src/assets/tech-appendix.md` (lines 880 to 903) against the CHANGELOG rows for contradictions.
13. v35.4 is absent from `src/assets/CHANGELOG.md`; its date and description come from `README.md:223` and commit `ca86942`.
