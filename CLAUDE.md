# Potomac Pulse — Claude Instructions

## Workflow Rules
- **Always commit and push** after completing code changes unless explicitly told not to. Never defer commits.
- **Complete ALL steps in sequence.** On multi-step tasks, do not skip or defer later steps as "post-deploy" or "for later" unless the user explicitly says to stop.
- **Before deleting or reverting anything, confirm** what specifically should be changed. Do not assume intent from ambiguous references like "delete it."
- **Verify required env vars** (`ADMIN_PIN`, Supabase keys, Netlify credentials) are accessible before making API calls that depend on them.

## File Handling
When working with PowerPoint/presentation files, prefer using python-pptx via Bash
over MCP tools for reading and modifying slide content, as MCP-based PowerPoint
reading is unreliable. (Delete this section if MCP tools improve.)

## Scientific/Modeling Work
For hydrological/scientific modeling tasks, always discuss the approach and get
explicit confirmation on methodology (e.g., continuous vs categorical, interpolation
methods) BEFORE implementing. Present the design as a brief numbered plan first.

## Empirical Analysis Planning Protocol
Every empirical analysis (horse races, model comparisons, optimization studies,
backtests) MUST follow a plan-first workflow:

1. **Write a detailed plan** as a markdown document in `/analysis/` before writing
   any analysis code. The plan must specify: approaches to test, evaluation framework
   (metrics, cross-validation design, subsets), data sources, and expected outcomes.
2. **Launch an independent auditor subagent** to review the plan and make
   recommendations. The auditor should critique methodology, flag missing approaches,
   identify data concerns, and suggest evaluation framework improvements.
3. **Engage with the auditor's recommendations**: Accept good recommendations and
   incorporate them into a revised plan. Reject recommendations only with explicit
   reasoning. Document which recommendations were accepted/rejected.
4. **Only then** proceed to write and execute analysis scripts.

This prevents wasted compute on flawed designs and ensures methodological rigor
before any code is written.

## Code-Change Verification Protocol
For any task that requires writing new code or rewriting existing code:

1. **Plan first.** Before touching files, articulate: which files change, what changes, why, what tests will catch regressions, what side effects to expect.
2. **Independent auditor reviews the plan.** Spawn a fresh subagent (NOT the one that drafted the plan) and have it critique methodology, missing tests, side effects, and doc impact. Each finding marked RESOLVED / PARTIAL / NOT RESOLVED.
3. **Engage with the audit.** Accept good recommendations. Reject only with explicit reasoning. Update the plan.
4. **Then implement.** No code changes until plan + audit are complete.
5. **Re-audit after implementation.** A fresh auditor verifies each prior finding was addressed and the implementation matches the plan.

Applies to: new features, refactors, schema changes, bug fixes that touch load-bearing code (`shared/model.js`, `scheduled-update.js`, `sync-learning.js`, `great-falls.js`, anything in `src/estimation/` or `src/learning/`).

Skip for: typo or comment fixes, doc-only updates, version bumps without logic changes, test additions for existing behavior, single-line config tweaks. When in doubt, run the protocol.

## Task Decomposition for Larger Work
For tasks too big to land as a single coherent change (multi-file features, new model components, multi-step migrations):

1. **Decompose into discrete subtasks** — each with a single clear deliverable and minimal cross-dependencies.
2. **Assign each subtask to its own subagent.** Launch in parallel where dependencies allow.
3. **Orchestrator on top.** The main agent (this one) holds the plan, sequences subtask launches, integrates results, and resolves conflicts — does NOT do subtask work itself.
4. **Cross-subtask audit.** When subagents finish, an independent auditor verifies the integrated result is internally consistent (client/server alignment, doc references resolve, version refs match, no orphaned dead code).

## Analysis Verification
All statistical analyses, model fits, and data transformations MUST be verified:

1. **Blind dual-language**: Launch Python and R subagents simultaneously (new, separate, results-blind). Results must match within floating-point tolerance (<0.01).
2. **Independent auditor**: Third subagent (never one that ran the analysis) verifies cross-language agreement, methodology, data integrity, and spot-checks ≥5 observations against live USGS API.
3. **Data provenance**: Every CSV must have a generating script. No silent drops or additions.
4. **Fail-fast**: If Python/R diverge, STOP and investigate. Never average or pick one.
5. **Audit trail**: Save all outputs to `/analysis/` (`*_python.csv`, `*_R.csv`, `*_audit.md`).

## Deployment & Verification
For significant changes to web applications (new features, bug fixes, UI changes),
verify the deployment works end-to-end in the browser using Chrome MCP tools before
considering the task complete. Skip for trivial changes (typos, comments, formatting).

## Behavioral Defaults
- Before implementing non-trivial features, outline 2-3 possible approaches with
  tradeoffs. Wait for confirmation before proceeding.
- For multi-step tasks, maintain a todo list and update it as work progresses.

## Quick Follow-ups
When the user asks for a small adjustment to work just completed (e.g., "only change
I'd recommend...", "one tweak...", "also make X..."), just do it directly. Don't
enter planning mode — treat them as continuation of the previous task.

## Analysis Data Files
Analysis data, scripts, and audit reports are in `/analysis/`. Each CSV has a generating script.
⚠ Column `ef_temp_c` in `ef_lf_temp_merged.csv` is actually PoR temp (01638500), not EF. Legacy name — do not rename (would break scripts).

## Versioning Rules
Format: **vMAJOR.MINOR** (e.g., v25.0, v25.1, v25.2)

- **MAJOR** (v25 → v26): New estimation approach, model recalibration, architectural change,
  or anything that changes the core GF estimation output for the same inputs.
- **MINOR** (.0 → .1): Bug fixes, UI changes, new tabs/features, documentation updates,
  display changes — anything that doesn't alter the core estimation logic.
- **No patch level**: We don't use v25.0.1. If a minor fix is needed, bump the minor.
- Always update: version in `CLAUDE.md`, version history in Tech Appendix, `Generated by` footer, and `<meta name="app-version">` in `index.html` (plus the small version text in the page footer). The version lives there and NOT in `<title>`: a title that changes every release is a poor search result title, and the title should carry the words people search for. `test/howitworks-text.test.mjs` checks all these places agree.
- Always update `README.md` at the end of every commit to reflect the changes made.
- Keep `src/model/shared-model.js` and `netlify/functions/shared/model.js` in sync for any model logic change (also `src/model/constants.js` ↔ the server constants block, and `src/estimation/rise-rate-robust.mjs` `selectHistoricReading`/`medianCfs` ↔ their server copies in `shared/model.js`). The `travel-time-parity` / `ensemble-parity` / `correction-parity` tests enforce this. Two more copies of browser logic live on the server for the audit log only: the confidence label and advisory notch (`scheduled-update.js` ↔ `great-falls.js` / `great-falls-ui.js`) and `shared/ci-table.js` ↔ `EMPIRICAL_CI_90`; `test/confidence-parity.test.mjs` enforces both. The browser copy of the USGS adapter (`src/data/usgs-adapter.js`) and the server copy (`netlify/functions/shared/usgs-adapter.js`) share the text between the `// --- BEGIN SHARED ---` and `// --- END SHARED ---` markers, byte for byte; `test/usgs-adapter-parity.test.mjs` compares it and executes both copies. The set tables in `netlify/functions/shared/usgs-sets.js` must agree with `src/model/constants.js` (tested), and the app's direct-stage sets are built from the constants in `src/data/usgs-source.js`.

## Model Mechanisms

### Nowcast (GF Estimate)
Works upstream → downstream. Takes observed PoR discharge (~5–50h travel time to GF, flow-dependent: ~19h median, up to ~50h near the 1,000-cfs floor),
adds tributary inflows (Monocacy 7.1%, Goose Creek 3.0%, Broad Run 0.66%, Seneca 0.87%), blends in
EF power-law estimate (flow-dependent weight: near 0% at low flows, ~40% at high), applies a PoR-delta
correction for rising/falling rivers, end-applies the learned EMA bin correction at unit gain (after the
ensemble), and caps the result at 120% of observed LF (a display-only guard). v36.0: client and server
apply the correction identically via a shared helper (`applyGFCorrection`), so the displayed estimate
equals the validated one. v36.4 (C8): the server iterates the PoR→GF travel time to PoR-self-consistency
and uses the same outlier-robust historic-reading selection as the client (shared travel helpers +
`selectHistoricReading`), so both sides compute the time-shift by the same method (the PoR rise-rate input
stays deliberately divergent — client robust / server raw — see `getPoRRiseRate` in great-falls.js). v36.4 (C16): server
PoR history retained 72h (≥ max ~50.6h travel) so the low-flow lookup is covered at every flow.

**Learning**: The server validates pending predictions against actual LF. The EMA learns on the RAW
residual (uncorrected final estimate − actual) so the correction equals the raw model's bias with no
feedback loop; the headline accuracy scores the CORRECTED residual, prequentially. Signed error stored in
18 bins (6 flow ranges × 3 flow states), each an EMA (alpha=0.3). Server-only and server-sole-writer — the
client neither learns nor posts predictions (the cron is the only writer, v36.0). Validates against raw
LF; corrections naturally absorb ungauged tributary and withdrawal signal.

### Forecast (48h)
Works differently from nowcast — uses NWS predictions for the *downstream* gauge (Little Falls) rather
than pushing upstream readings forward. For each future hour: takes NWS LF forecast, offsets by
GF-to-LF travel time (~6.5h baseline, flow-adjusted), applies additive bias correction (gap between
current NWS LF forecast and actual observed LF). The code also holds a branch that blends an NWS EF
forecast (same logistic weight as nowcast), but that branch never runs: Edwards Ferry (`01644148`) is
not in `NWS_LIDS`, so no EF forecast is ever requested and the blend's weight is zero today (corrected
2026-12-10; TODO A3o, to be decided with the D26 comparison). Falls back to NWS PoR forecast if LF
unavailable, or linear extrapolation if no NWS data at all.

**Validation**: Stored as `gf_forecast_pending` → validated when water arrives at LF, i.e. at
`targetTime + GF→LF travel`, NOT at `targetTime` (v37.16 — through v37.15 the validator omitted the
travel term and scored against LF at the target hour; the gap is ~9h at 2,800 cfs and up to 16.95h at
the 1,000-cfs floor, larger than the +6h horizon itself at summer flows). The travel offset is
recomputed server-side from current LF flow each cycle; the PoR-fallback path carries no offset by
construction and is flagged `travelApplied:false` so it is NOT deferred. Stale sweep is
`FORECAST_STALE_MAX_AGE_HRS` = 90h (was a flat 72h — too tight once +48h rows ripen at ~65h at the
floor); fetch cap raised 100→300 (depth is visitor-driven — the client's 2h posting throttle is in-memory only — and rows now live one travel time longer). Rows are also processed in ripeness order, but note that sort runs AFTER the fetch, so the cap is the actual starvation guard; the sort only ensures a tick that dies part-way did the work that was due.
The only skill baseline is **persistence** (observed LF). The two NWS baselines were retired in
v37.16: on the model's own clock the bias-corrected one IS the model and the raw one is the model
minus a batch constant, so the "vs NWS" delta could never be informative. Their counters are frozen
as an audit trail. **The 48h forecast has no independent content beyond a time-shift of the
bias-corrected NWS LF forecast** (the EF blend in the code never runs, see above) — say so rather than
implying skill.
**Nothing in the forecast path feeds the estimate, the EMA bins, or the correction.**

### Key files
`src/estimation/great-falls.js` + `src/model/shared-model.js` (client) and `netlify/functions/scheduled-update.js` + `netlify/functions/shared/model.js` (server) — keep in sync for any model logic change.
Client estimation: `src/estimation/great-falls.js`. Forecast UI: `src/ui/great-falls-ui.js`.
NWS integration: `src/estimation/nws.js`. Learning UI: `src/ui/learning-ui.js`.

## Current Model Parameters (v39.17)

- **Visit counter works again (v39.17, client only; the estimate, the forecast and the screen are unchanged)**: `index.html` loads the counter script from the versioned file `https://gc.zgo.at/count.v5.js` with its matching `integrity` fingerprint, and `img-src` in `netlify.toml` lists `https://potomacpulse.goatcounter.com`. Before, the page pinned the provider's "latest" file `count.js`; that file changed on 2026-07-28, the fingerprint no longer matched, and browsers refuse a script whose fingerprint does not match, so by that evidence no visit was counted from about then (found 2026-12-10, TODO D18). **Never pin the unversioned `count.js` with a fingerprint**; `test/visit-counter.test.mjs` requires a versioned file. To move to another version, take the new file's fingerprint with `curl -s <url> | openssl dgst -sha384 -binary | openssl base64 -A`. `SERVER_VERSION` stays v39.16. Not verified at release: that visits are counted again (only the owner can see the counter).

- **Longer limit for the forecast archive requests (v39.16, server only, logging only)**: the limit on the two Weather Service requests of the v39.15 archive (`NWS_CALL_CAP_MS`) is 5 s, up from 2 s, when a full log write still fits after it. The rule: 5 s when a full log write still fits after it before the 25 s deadline; with less time, the longest wait that still leaves room for a full log write, but never less than before (2 s, or the time left below 2 s). In code, `left` is tick start plus 25 s minus now, and `cap = min(NWS_CALL_CAP_MS, max(left - NWS_WRITE_RESERVE_MS, min(NWS_CALL_CAP_LATE_MS, left)))`, with `NWS_CALL_CAP_MS` 5000, `NWS_WRITE_RESERVE_MS` = `LOG_WRITE_CAP_MS` (2000) and `NWS_CALL_CAP_LATE_MS` 2000. The new limit is never shorter than the old one. Why: in the live check of 2026-11-26 (45 runs), 16 of 90 requests ran into the 2 s limit (TODO A3s). Not changed: `LOG_WRITE_CAP_MS`, `LOG_POOL_MS`, `NWS_ARCH_POOL_MS`, `NEW_LOG_DEADLINE_MS`, `DR_CAP_MS`, `FC_LOG_SCHEMA` (1), the row's fields, the kill switch. The estimate, the bins, the learning and the scoring are unchanged. On a timeout the stored `ms` is the limit that applied (5000, or less in a late run), so a timeout is counted by `why`. A run with a hung request ends up to 3 s later than before; the success ping and the tick row are not delayed. Known cost: in a late run with between 4 and 7 s left, an `nws_fc` write that hangs is no longer counted in `log_health` (no time is left for the extra health flush); the row is lost in both versions and shows as a missing key. Not verified live yet (TODO A3s). Plan: `analysis/forecast-archive-limit-plan-2026-11-26.md` (version 2) and its audit.

- **Forecast archive (v39.15, server only, logging only)**: once an hour, after the success ping, the cron asks the Weather Service for its river forecast at Little Falls (`BRKM2`) and Point of Rocks (`PORM2`) and keeps each answer as received in one new row type, `nws_fc` (one row per tick, both gauges inside, `gauge_id` = the tick start ISO with milliseconds, equal to the `tick_log` key of the same run; 730 days; `FC_LOG_SCHEMA` 1; `LOG_SCHEMA` stays 3). Each gauge keeps every forecast point as `[validTime, stage, flow]`, the issue time, the units, a short fingerprint, the HTTP status and a `why` (`timeout`, `http_error`, `parse_error`, `shape`, `fetch_error`, `late_skip`, `internal_error`). The row also copies a few numbers from the same tick (Little Falls flow and time, Point of Rocks flow and time, the model's estimate, rounded as `tick_log` rounds them) so a forecast can be rebuilt after the `tick_log` row is gone. The request starts right after the ping and runs while the existing log writes run; it is awaited and written only after the tick row. One fixed deadline, tick start plus 25 s, bounds every new call (a call that cannot finish by then is not made; a skipped write is NOT counted in `log_health` and shows only as a missing key). The request is two plain GETs under one 2 s timer (5 s since v39.16, shorter in a late run); the body is read with a byte counter, and a body beyond about 256 KB is abandoned and that gauge is recorded with `why: shape`. No custom header, no key, no contact detail. The whole new block has its own try/catch and cannot reach the handler's catch, change the status or body, or send a `/fail` ping. New pool `arch` (4 s) in `LogBudget`; `timedLogCall`, `writeLogRow`, `flushLogHealth` and `pruneLogType` gained an optional deadline (and pool) whose default path is unchanged. The `nws_fc` prune (hour 3 UTC) runs after the tick row in the same block, so an hour-3 `tick_log` row is the same as before. **Kill switch: `NWS_ARCHIVE=off`** (the exact lower-case value `off`; anything else leaves the archive on) turns off all of it (request, write, extra health flush, prune); the job then behaves as v39.14. **Never feeds the estimate, the bins, the learning or the scoring.** `validateForecastPredictions` is not touched. The archive is the Weather Service's state at the tick, not what each visitor saw. Not verified: the 30 s limit, the Weather Service from Netlify, the first prune (November 2028). Plan: `analysis/forecast-archive-plan-2026-11-24.md` (version 2) and its audit.

- **Gauge-scale caption centred (v39.14, client only, display only)**: on the Great Falls card the caption "on the Little Falls gauge scale" is its own line, a direct child of `#gf-estimate-display` (which has `text-align:center`), placed after the two-column row of the numbers and before `#gf-trend`; "ft" alone stays under the stage number. Through v39.13 the caption was the second line of the "ft" label inside the right-hand column and pushed the cfs number to the left. Wording unchanged; `index.html` only; `test/plain-labels.test.mjs` pins the position. `SERVER_VERSION` stays v39.11.

- **USGS service move, Step 2 push B: the app reads USGS through `/api/usgs` (v39.13, client only)**: The browser no longer calls the old USGS service or the two CORS relays. Every USGS request now has two stages: stage 1 is our own function (`/api/usgs?set=main|creeks|ef|temp`, same origin; page timer 8 s for `main`, 7 s for the others), stage 2 is USGS's new service called directly without a key (`api.waterdata.usgs.gov`; `main` is two parallel calls, flow and stage, merged, the older `timeStamp` used; page timers 8 s and 7 s; a 429, any error or a paged answer ends the stage and is not retried); then the localStorage copy, then the UNAVAILABLE state, as before. New `src/data/usgs-source.js` (the helper) and `src/data/usgs-adapter.js` (browser copy of the server adapter: the text between the `// --- BEGIN SHARED ---` and `// --- END SHARED ---` markers is byte-identical in both files, enforced by `test/usgs-adapter-parity.test.mjs`). `fetchUSGS` keeps its body-time classification, `directOld`, `chainSuppressed`, early refetch and data-source rules (a stage 1 answer that is a saved copy still walks on to stage 2); the relay loop and `PROXIES_LIST` are deleted. Service worker (`config/runtime-caching.mjs`): NetworkFirst for `/api/usgs?set=main` (7 s, `pp-data-main`), the other sets 6 s and NWS 4 s (`pp-data`), no route for the direct calls; the test requires function cap + 1.5 s < service worker timeout < page timer for both groups (strict). A `main` answer without at least one Little Falls flow reading and one Point of Rocks flow reading is a failure of the stage in the app and a 502 in the function (never shared, never saved); the small sets are not guarded. `connect-src` lists `https://api.waterdata.usgs.gov` and no longer the old host or the relays. The device-clock tolerance of the saved-copy rule is now about 7.5 minutes (the shared copy can be up to 150 s old). No visible wording changes. Not verified live: the keyless direct stage, the real screen, clients that already have the old version installed. `SERVER_VERSION` stays v39.11. Plan: `analysis/usgs-step2-app-plan-2026-11-17.md`. Files: `src/data/usgs-source.js`, `src/data/usgs-adapter.js`, `src/data/fetch.js` (`fetchUSGS`, `fetchCreekData`), `src/estimation/edwards-ferry.js` (two call sites), `config/runtime-caching.mjs`, `netlify.toml` (`connect-src`).

- **USGS service move, Step 2 push A: the `/api/usgs` function (v39.12, server only)**: a new server function `/api/usgs` exists (push A of Step 2); nothing in the app calls it yet, so the app is unchanged. It serves four named sets (`main`, `creeks`, `ef`, `temp`) of USGS readings from the new service, converted to the old structure, from one shared cache, with the key in the `X-Api-Key` header only. Modern Netlify function format (`netlify/functions/usgs-proxy.mjs`, `config.path` `/api/usgs`, GET only); accepts only a raw query exactly `?set=<name>`; `main` is two upstream calls (flow, stage). Cache numbers live in one object, `CACHE_POLICY` in `netlify/functions/shared/usgs-sets.js` (provisional: 120 s + 30 s grace; the owner may change them within the tested bounds). `USGS_API_KEY_APP` is read before `USGS_API_KEY`; a malformed `USGS_API_KEY_APP` does not fall back to `USGS_API_KEY` (503 `no_key`, log token `key=malformed`). The raw address must equal `/api/usgs?set=<name>` character for character; a failing `main` call aborts its sibling. `npm test` also clears `USGS_API_KEY_APP`. `SERVER_VERSION` stays v39.11. Plan: `analysis/usgs-step2-app-plan-2026-11-17.md`.

- **USGS service move, Step 1 (v39.11, server only)**: the hourly job reads its three USGS requests (main, Point of Rocks temperature, Difficult Run) from USGS's new service when `USGS_API_KEY` is set and `USGS_SOURCE` is not `old` (header `X-Api-Key`, never in an address or a log line), and from the old service exactly as before otherwise (`old_nokey` when the key is missing). `netlify/functions/shared/usgs-adapter.js` (pure) converts the new rows into the old structure (`statistic_id` 00011 only, sorted by time, `null` to `"-999999"`, `ICE`/`EQUIP` to `Ice`/`Eqp`, `P`/`A` from `approval_status`, a paged answer, rows with no 00011 statistic or duplicate series throw: duplicate series are caught by `time_series_id` when two ids appear and by two readings at one instant, NOT when two id-less series never collide; a key that is not printable ASCII is treated as no key, with the fixed log text "USGS key malformed, using the old service"), so the parsers in `scheduled-update.js` are untouched. Main request: 5 s, one retry after 4 s on timeout, network error or 5xx, none on 429 (`new_429`), no fallback to the old service in a run. `tick_log` (`LOG_SCHEMA` 3) gains `src`, `att`, `pub` and `aux.unkQ` (logging only). **The app is unchanged in this step** (Step 2 moves it, with `/api/usgs`). `SERVER_VERSION` v39.11. Plan: `analysis/usgs-service-move-plan-2026-11-17.md`.

- **Gauge list label, tap target and fewer NWS requests (v39.10, client only, display only)**: The gauge-list column label "24h Trend" is now "Next 24h" (the explanation text is unchanged); a tap or click anywhere on the "Next 24h" or "Basin" header cell opens or closes that cell's explanation (class `col-info-cell`; the "i" button stays the keyboard control); `fetchNWSForecasts()` no longer requests each gauge's flood stage, so the 17 gauge-status requests per refresh (`api.water.noaa.gov/nwps/v1/gauges/{lid}`) are gone and the forecast requests are unchanged (`data[id].floodCategory` no longer exists; nothing read it). The estimate, the 48 h forecast, the trend arrows and percentages, model files, server, service worker config and `period=P7D` are unchanged. `getTrendText` stays in `src/data/fetch.js` (TODO C7). `SERVER_VERSION` stays v39.6. Plan: `analysis/v39.10-gauge-list-plan-2026-11-14.md`.

- **Removals and header line (v39.9, client only, display only)**: Removed: the map and the Leaflet library (the map button, the map, the two outline files, the tile hosts in the Content-Security-Policy), the Toby Woby footer sentence and its hover egg, the "11,560 sq mi" line under Little Falls, the "vs persistence" row of the forecast accuracy line, and the second About line (it now reads "Built by Gordon Shumway."). Removing the map also removes the flood-category rings on the map markers, which were the only flood-stage sign anywhere on the page. The server still scores persistence, although the row is no longer shown. Added: a "Great Falls to Little Falls" line under the Point of Rocks line in the header (the model's own Great Falls to Little Falls travel time, the same number as the inputs panel row, shown as whole hours; "--" when there is no estimate); an "i" button beside "24h Trend" and "Basin" in the gauge list that shows a one-line explanation (tap, click or keyboard; Escape or a tap elsewhere closes it); on phones the gauge list columns are 8px 1fr 82px 50px 42px 38px so the labels and icons fit; the footer name "Gordon Shumway" is now a link to the American Whitewater home page. Estimate, model files, server, runtime caching, `period=P7D` and NWS calls unchanged; the precache drops `geojson` (the two outline files). `SERVER_VERSION` stays v39.6. The now unused `fetchFloodCategory` requests and the dead `getTrendText` export are listed in TODO (C7). Plan: `analysis/v39.9-removals-plan-2026-11-14.md`.

- **Clean screen (v39.8, client only, display only)**: plain labels ("Edwards Ferry" for "EF", "Point of Rocks to Little Falls", "Flow band (12 checks)", "Display cap (120% of Little Falls)", "Measured gauge below Great Falls"; "90% CI" kept until TODO A8). One notice box `#gf-notice` replaces the cap note and the two advisory boxes: pure logic in `src/ui/estimate-notice.js` (`noticeView`, `applyNoticeView`, `NOTICE_CLOSING`), lead-in span plus text span per line, all set with `textContent`, no role or aria-live; order is cap line, Edwards Ferry line, Little Falls line, then the closing sentence, which appears only when an advisory is on and only once (the cap alone has none). The loading, no-estimate and Edwards Ferry-only renders clear the box (`clearNotice`); the main path sets it in `renderNotice(capV, divergenceShown, residualShown)`. WHEN a note shows is unchanged (`shouldShowDivergenceAdvisory`, `shouldShowResidualAdvisory`, `capView`'s cap conditions, the three `shownConfidence` lines and the `" ⚠"` suffix are byte for byte as before; `test/confidence-parity.test.mjs` executes them). Forecast cards show rounded flow only (`src/ui/forecast-format.js`: cfs to 10 below 1,000, 50 below 5,000, 100 from 5,000 cfs up; stage stays at two decimals so it cannot contradict the arrow; the Now card, the headline and the graph's Now point stay exact); `p.cfs`, `p.stage` and `p.source` are never written, because `storeForecastPredictions` posts them. One source line `#gf-forecast-source` under the cards instead of a word per card. Never-shown page elements and every write to them are removed; `test/hidden-leftovers.test.mjs` requires that every static id passed to `getElementById` in `src/` exists in `index.html` (the fake DOM in the behaviour tests creates any id on demand and cannot catch this). The creeks "Last ran" line and banner suffix are gone. Estimate, model files, server, service worker config, `period=P7D`, NWS calls and the cache write unchanged. `SERVER_VERSION` stays v39.6. Plan: `analysis/clean-screen-plan-2026-11-12.md`.

- **Startup and refresh (v39.7, client only)**: the learning call (`/api/sync?endpoint=gf`) no longer blocks startup; `refreshAll` (`src/data/refresh.js`) starts it and `fetchData` together, the learning load has a 10 s deadline that races a timer (`gf-learning.js`), concurrent callers share one request, a generation counter keeps an admin reset from being overwritten, and `learning:loaded` repaints the card. The page also refreshes on `visibilitychange`, `pageshow` and `online` when the readings are at least 10 min old by the server body time (60 s between attempts; age between -5 min and 0 is clock skew and counts as 0); an event that lands during a fetch is remembered and consumed in the `fetch:settled` hook. The two map outline files load on the first map open (one run-once promise per file). When a fetch has settled and no number can be shown, the Great Falls card says UNAVAILABLE with one reason line and a "Try again" button (`#gfRetryBtn`, hidden by `#gfRetryBtn[hidden]` in `main.css`); pure logic in `src/ui/gf-card-state.js`. A computed estimate is never replaced by this state. On a refresh `fetchData` waits (bounded by the 10 s deadline) for a learning load in flight so the card renders once. Estimate, model files, server, service worker config, `period=P7D`, NWS calls and the localStorage cache write are unchanged. `SERVER_VERSION` stays v39.6. Plan: `analysis/startup-refresh-plan-2026-11-12.md`.

- **Creek level bands (v39.4, client only, display only)**: the Creeks tab describes each creek as a multiple of its minimum runnable flow (`CREEK_RUNS.runnable`), truncated (never rounded) to one decimal, whole number from 10x: green "Running: 1.6x the 200 cfs minimum" from 1x to under 2x, amber from 2x to under 5x, red from 5x; from 2x up the card says "Potomac Pulse has no high-water level for this creek, so it cannot say whether this is too high." The cuts are conventions, not safety facts, and no per-creek high-water value exists (owner input pending, TODO A9 follow-ups). Banner and tab dot take the highest band's colour; nothing is green while a creek is at 2x or more. A reading more than 2 h old (or an invalid one) is a grey old-reading state with no Running wording (it states the old level as history: "Old reading: 3 h ago it was 1600 cfs, 8.0x the 200 cfs minimum. The current level is unknown."). The banner never says "Nothing running" while a creek is old or has no data (it says the levels are unknown); the creeks also re-render on `data:unavailable`. Trend arrows are neutral in colour. Pure logic in `src/ui/creek-level.js` (`creekLevel`, `creekCardView`, `creekBanner`, `creekTabDotClass`); `creeks-ui.js` only assigns its output. Never say "upper limit" or advise paddling. `fetch.js` and `CREEK_RUNS` are unchanged. `SERVER_VERSION` stays v39.2. Plan: `analysis/creeks-highwater-and-howitworks-plan-2026-11-10.md`.

- **Difficult Run and fresh-load label logging (v39.6, server only, logging only)**: the cron logs, after the success ping, the Difficult Run (USGS 01646000) reading in `tick_log.in.dr` (value, reading time, fetch time, duration, qualifier codes, 6 hour tail, `why`) and in `validation_log.dr`; `tick_log.conf` (the label a FRESH page load would show for the cron's readings, NOT what every visitor saw: a long-open tab can show a label one notch different), `tick_log.ci` (the 90% band as the page computes it) and `tick_log.in.efx` (raw Edwards Ferry stage tail). `LOG_SCHEMA` 2. The Difficult Run request is separate, in its own try/catch, capped at 2 s, skipped when the tick has run 20 s. The truth used for learning stays Little Falls alone. The server copies of browser logic (`confidenceLabel`, `downgradeLabel` in `scheduled-update.js`, `shared/ci-table.js`) are bound by `test/confidence-parity.test.mjs` (it executes the browser source text over all 96 inputs). Details: Tech Appendix 6.10.1.

- **Cap indicator (v39.3, client only, display only)**: when `inputs.ceilingApplied` is true the Great Falls card shows a note ("Capped: the model estimates X cfs. The cfs and ft shown are held at Y cfs, 120% of the latest Little Falls reading (Z cfs at 14:40)." plus that the real flow may be above the number shown; since v39.8 it is a line in the one notice box `#gf-notice`, and `capView` returns `line` instead of headline and detail), the inputs panel has a "Display cap (120% of Little Falls)" row (called "120% ceiling" through v39.7), and the 90% CI row is marked "(around the capped value)". Never say "upper limit": the cap limits the display, not the river. Pure logic in `src/ui/cap-indicator.js`; additive fields `uncappedCFS`, `ceilingLimitCFS`, `lfCFS`, `lfReadMs` on `inputs`. The note describes this screen's number; the server's logged value can differ. Estimate, cap and learning unchanged. `SERVER_VERSION` stays v39.2. Plan: `analysis/cap-indicator-plan-2026-11-10.md`.

- **Audit logging (v39.2, server only)**: the cron writes four append-only types to `potomac_observations`: `tick_log` (one row per run, gauge_id = start ISO ms, 180 days), `validation_log` (one row per logged fate of a pending row, 730 days; `claim_failed` leaves the row in place, so it is not terminal), `bin_snapshot` (daily, 730 days), `log_health` (failure counters, never pruned). Read with SQL only; no endpoint. Every write is non-fatal and time-bounded, the success ping goes out first, and pruning is bounded and limited to the three log types. `makeGFPrediction` takes an optional write-only `trace`. **Never feeds the estimate, the bins or the learning** (this covers `dr`, `conf`, `ci` and the Edwards Ferry tail from v39.6). The open write policy "Allow public access" was removed on 2026-11-13, so writes need the service key; rows can still be read with the anon key ("Allow public reads"), and the logs are not signed, so they are still not tamper-evident. Details: Tech Appendix 6.10.

- **Data freshness (v39.1, client only)**: live river data is NetworkFirst in the service worker (v39.13: `/api/usgs?set=main` 7 s, other river data 6 s; cache is a fallback only; config in `config/runtime-caching.mjs`). The "last update" label shows the age of the READINGS (older of Little Falls and Point of Rocks, `readTime` set in `processData`), never fetch time; logic is the pure `src/ui/data-freshness.js`. Old readings are classified by the USGS response time (`requestDT`): a body at most 10 min old is a live answer (no proxy retry, no early refetch), an older body is a saved copy. Estimation unchanged.

- **EF Power-Law**: 126×EF^2.46 (default), 160×EF^2.36 (cold water ≤10°C)
- **EF Weight (Logistic Ramp)**: `ef_weight = 0.40 / (1 + exp(-5.0 × (ln(flow) - ln(10000))))`. Near 0% at low flows, ~40% at high. EF has negative predictive skill below 6k cfs.
- **PoR-Delta Correction**: Observed PoR change ratio × wave-travel decay (cap 0.50)
- **Soft LF Ceiling**: corrected GF estimate capped at 120% of the latest Little Falls reading (typically 10 to 70 min old) — display-only guard applied AFTER the end-apply correction; the EMA learns on the unclipped raw, so the ceiling never censors learning (v36.0)
- **Empirical 90% CI (v36.1, C2)**: Per-(flowBin × flowState) q05/q95 of the **corrected** residual `r = estimate − actual`. Lookup table `EMPIRICAL_CI_90` in `src/model/constants.js`. Display-only, applied **sign-aware and asymmetric** as `[estimate − q95, estimate − q05]` (the v36.0 symmetric `±(q95−q05)/2` is gone). Re-derived by replaying the real model over 126,916 hourly obs (incl. tributaries + LF stage) in a prequential EMA backtest; high-flow bins use the wider of multi/single-pending tails. An *LF-equivalent-flow* band. See `analysis/ci_v36.1_backtest_plan.md`.
- **Tributaries**: Monocacy (7.1%), Goose Creek (3.0%), Broad Run (0.66%), Seneca (0.87%). Catoctin Creek excluded (enters above PoR gauge — would double-count).
- **Two-Tier Anomaly Flagging**: Hard flags (physical data corruption — Checks 2 and 3 only) skip learning AND accuracy. Soft flags (model disagreement: EF discrepancy, large error, and since v39.0 statistical outliers z > 3 — Check 5 never hard-flags) included in both. The soft clamp is ±2σ around the EMA with σ and centre taken from the PRE-observation bin stats and a pre-count ≥ 10 gate (`updateCorrectionBin`, stage bins likewise), so one clamped observation moves a bin by at most 0.6·σ_pre; lifetime sums still take the raw value, so lifetime σ still jumps. `classifyOutlier` (EMA-centred) decides z > 3. Learned outliers write `soft_outlier_event` rows (not `validation_failure`) and `softOutlierValidations` metadata; `STATISTICAL_OUTLIER` flag strings are pre-v39.0 only (now `OUTLIER:z=…`). Check 3 (low flow + high stage) fires only when ice is plausible — water temp ≤ 5 °C, or Nov–Mar UTC when temp is unknown (v37.21). Flags are computed per validation and gate learning/accuracy — they are NOT persisted as a gauge_id tier; the pending row is deleted on validation (stored gauge_id values: `system`, `pending`, bin keys, plus the keys of the v39.2 log types: an ISO timestamp for `tick_log` and `bin_snapshot`, `<valAt ISO>_<pending row id>` for `validation_log`, and from v39.15 the tick ISO again for `nws_fc`).
- **EMA Learning**: Server-only and server-sole-writer (client `checkGFValidations()` and prediction posting both disabled — the cron is the only writer). End-applied at unit gain so displayed == validated; learns on the RAW residual, headline scores the corrected model (v36.0). Validation capped at 2.5h after validationDue. Forecast-based learning rejected (domain mismatch).
- **Hierarchical Correction Fallback**: Bins with <5 obs blend with fallback: same-bin cross-state average → adjacent bin → 0. Linear blend: `weight = count/5`.
- **Flow-edge Correction Smoothing (v37.0, C45)**: the *applied* correction is continuous in flow across the **low/mid** boundaries (3k/6k/12k) — within ±12% flow `getGFCorrectionInterpolated` ramps (log-flow) between adjacent bins' corrections; away from a boundary it returns the exact binned value. The **25000/50000 boundaries stay as steps** (high-flow correction is real regime structure; backtest showed smoothing them degrades accuracy). Application-only — the 18-bin EMA learning is unchanged (keyed on the discrete raw-final bin), so no learn↔apply feedback. Shared helper in `shared-model.js` ↔ `shared/model.js` (parity-tested).
- **EF Divergence Advisory (v37.13, TODO #22)**: display-only honesty signal — the v38 estimator
  change FAILED its pre-registered gate (`analysis/v38_gate_verdict_2026-07-20.md`) and is NOT
  implemented; this advisory is the approved fallback. The cron computes D = bare-EF/porEst each
  cycle, keeps a 5h-median D̄ in an upserted `ef_divergence/state` row (fail-closed: ≥3 samples,
  strict EF validity incl. ≤2h reading age via the new `hTime` parse field, cold-water lockout
  with 1 °C hysteresis, Nov–Mar month proxy when temp unknown; ON D̄≥1.20 / OFF <1.15 deadband),
  and stamps `efDivergence`/`divergenceActive` on pending + validation + validation_failure rows.
  The client (server-authoritative, 2h freshness guard `EF_DIVERGENCE_STALE_MS`) downgrades
  displayed confidence one notch and shows the "why to trust it less" advisory (v39.8: one line, "Cross-check gauge disagrees: ...", in the one notice box; v37.14: stats
  sentence removed from the displayed copy at user direction; evidence stays in the plan/appendix);
  the learning payload refreshes on the 15-min cycle. v37.14 also logs each completed firing as an
  append-only `ef_divergence_episode` row (start/end, cycles, peak/mean D̄, LF range + per-cycle
  trail capped at 336) — durable duty/flow-regime documentation (validation-history stamps only
  live 7 days; full validation records live 730 days in `validation_log`, v39.2). **Never feeds the estimate, weights, or learning.**
- **LF-Residual Advisory (v37.15)**: second display-only honesty signal, sibling of the EF
  divergence advisory — driven by the model's OWN validated LF residual, the one observable
  that catches below-EF ungauged-inflow events the EF detector is structurally blind to
  (2026-07-22 miss: −21% at D̄ 1.15). Rule R2 chosen by decision-gated backtest
  (`analysis/lf-residual-advisory-plan-2026-07-23.md`; blind Python/R dual-verified):
  a validated pair errPct ≤ −15% latches, > −7.5% clears, between holds; effective active
  additionally needs the newest pair ≤ 12h old (latch SURVIVES staleness suppression).
  Backtest: banner-up predictions scored median |err| 10.6% vs 1.8% baseline (~21× big-miss
  rate, mostly true alarms); duty 4.9%; covers ~44% of ≤−25% misses; ALWAYS late (reactive —
  the first miss of every episode is unflagged). Feeds on BOTH validation paths incl.
  hard-flagged (accepted risk: corrupt-LF flags are one-sided corrupt-LOW → a positive-err
  flag can false-CLEAR a true alarm). Cron step 5c (`updateLfResidualAdvisory`, F2
  concurrent-write skip-guard), state row `lf_residual/state`, episode rows
  `lf_residual_episode` (gauge_id = startedAt, self-deduping), stamps
  `lfResidualActive`/`lfResidualLastErrPct` on pending + validation + validation_failure
  rows; client (2h guard `LF_RESIDUAL_STALE_MS`) shows a second line in the amber notice box (v39.8; before that a second banner) + one more
  confidence notch (stacking with the EF advisory intended). **Never feeds the estimate,
  weights, or learning.**
- **System-1 retired (v37.1)**: the legacy client-side per-gauge travel-time learning ("System 1": `gauge-learning.js`, `cloud-sync.js`, the `/api/sync` default `load/saveLearningData` handlers) is **gone**. It had been a dead write path since the Feb-2026 modularization but still multiplied 15 frozen `correction` factors into the **displayed** per-gauge arrival times. The GF estimate never used them (it computes its own PoR→GF travel time), so removal is display-only/MINOR; displayed gauge arrivals now equal `baseHrs × Searcy-multiplier`. The only learning system is **System 2** (server-side GF EMA bins).
