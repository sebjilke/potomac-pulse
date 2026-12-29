// Potomac Pulse - Scheduled Background Update
// Runs every hour to fetch data, store history, and validate predictions
// This allows the learning system to work even when no browsers are open

const {
    getSupabase,
    GF_FLOW_BINS, getFlowBin, estimateLFFlowFromStage,
    TRAVEL_COEF, TRAVEL_EXP, MEDIAN_TRAVEL,
    POR_HISTORY_MAX_AGE,
    EF_MODEL,
    getEFWeight, getFlowMultiplier, getFlowState,
    updateEfDivergenceState,
    updateLfResidualState,
    getPoRtoGFTravelTime, getGFtoLFTravelTime, selectHistoricReading,
    GF_EMA_ALPHA,
    getPoRRiseRateFromHistory,
    CEILING_RATIO, DECAY_CAP,
    TRIB_FALLBACK,
    estimateLFStage,
    applyGFCorrection, buildCorrectionBins, updateCorrectionBin,
    VALIDATION_MAX_DELAY_MS, isExistingPredictionReplaceable,
    isIcePlausible, classifyOutlier
} = require('./shared/model');

const {
    getObs, getObsRaw, getObsRows,
    upsertObs, insertObs, deleteObs, deleteObsById, claimObsById
} = require('./shared/observations');

// v39.11: adapter for USGS's new service (turns its rows into the old service's structure).
const usgsAdapter = require('./shared/usgs-adapter');

// v39.15: SHA-1 fingerprint of the archived forecast points (log only).
const nodeCrypto = require('crypto');

// v39.6 (A8): server copy of the 90% band table, used only by the audit log (tick_log.ci).
const { bandFor } = require('./shared/ci-table');

// v37.16: how long a pending FORECAST row may live before the stale sweep reclaims it.
// Server-only (forecast validation has no client counterpart), so it is deliberately not in the
// shared model pair. Was a flat 72h. A forecast is now scored one GF→LF travel time after its
// target, and travel peaks at 16.95h at the 1,000-cfs discharge floor — a +48h forecast then
// ripens at 64.95h, leaving the old threshold only ~7h of margin. A cron gap at low flow would
// have deleted the row before it ripened, biasing the metric exactly where travel is longest.
const FORECAST_STALE_MAX_AGE_HRS = 90;   // 72h base + 18h (> the 16.95h physical maximum)

/**
 * Validates the shape of a parsed USGS IV-service JSON response before it is used.
 * @param {Object} json - Parsed USGS response; expected to have value.timeSeries[] each with sourceInfo.siteCode, variable.variableCode, and a values array.
 * @returns {{valid: boolean, error?: string}} valid:true when the schema checks pass; otherwise valid:false with a human-readable error describing the first failure.
 */
// Validate USGS API response schema
function validateUSGSResponse(json) {
    // Check required top-level structure
    if (!json || typeof json !== 'object') {
        return { valid: false, error: 'Response is not an object' };
    }
    if (!json.value) {
        return { valid: false, error: 'Missing "value" property' };
    }
    if (!Array.isArray(json.value.timeSeries)) {
        return { valid: false, error: '"value.timeSeries" is not an array' };
    }

    // Validate each time series has required fields
    for (let i = 0; i < json.value.timeSeries.length; i++) {
        const ts = json.value.timeSeries[i];
        if (!ts.sourceInfo?.siteCode?.[0]?.value) {
            return { valid: false, error: `timeSeries[${i}] missing sourceInfo.siteCode` };
        }
        if (!ts.variable?.variableCode?.[0]?.value) {
            return { valid: false, error: `timeSeries[${i}] missing variable.variableCode` };
        }
        if (!Array.isArray(ts.values) || !ts.values[0]) {
            return { valid: false, error: `timeSeries[${i}] missing values array` };
        }
    }

    return { valid: true };
}

/**
 * Scores the production and shadow model predictions for one validation round against the actual LF CFS and returns the updated leaderboard. Pure function (no I/O).
 * @param {Object} shadowModels - Per-model predicted CFS for this round, keyed lfFeedback/onlineRegression/kalman (null entries are skipped).
 * @param {number} actualCFS - Observed Little Falls discharge (cfs); must be > 0 or the function returns null.
 * @param {number} productionErrorPercent - Pre-computed signed error percent of the production (raw) model for this round.
 * @param {Object|null} existingLeaderboard - Prior leaderboard ({models: {production, lfFeedback, onlineRegression, kalman} each with count/sumAbsErrorPercent/meanAbsErrorPercent/lastValidation/currentStreak/bestStreak, totalRounds, lastWinner, lastValidationTime}); a default structure is created when null.
 * @returns {Object|null} The mutated/created leaderboard object, or null when inputs are missing/invalid.
 */
// Score shadow model predictions against actual CFS
// Pure function: takes inputs, returns updated leaderboard (or null)
function scoreShadowPredictions(shadowModels, actualCFS, productionErrorPercent, existingLeaderboard) {
    if (!shadowModels || !actualCFS || actualCFS <= 0) return null;

    // Initialize default leaderboard structure
    const lb = existingLeaderboard || {
        models: {
            production: { count: 0, sumAbsErrorPercent: 0, meanAbsErrorPercent: null, lastValidation: null, currentStreak: 0, bestStreak: 0 },
            lfFeedback: { count: 0, sumAbsErrorPercent: 0, meanAbsErrorPercent: null, lastValidation: null, currentStreak: 0, bestStreak: 0 },
            onlineRegression: { count: 0, sumAbsErrorPercent: 0, meanAbsErrorPercent: null, lastValidation: null, currentStreak: 0, bestStreak: 0 },
            kalman: { count: 0, sumAbsErrorPercent: 0, meanAbsErrorPercent: null, lastValidation: null, currentStreak: 0, bestStreak: 0 }
        },
        totalRounds: 0,
        lastWinner: null,
        lastValidationTime: null
    };

    const now = new Date().toISOString();
    const modelNames = ['production', 'lfFeedback', 'onlineRegression', 'kalman'];

    // Compute error for each model
    const errors = {};
    // Production uses pre-computed errorPercent
    errors.production = Math.abs(productionErrorPercent);
    lb.models.production.count += 1;
    lb.models.production.sumAbsErrorPercent += errors.production;
    lb.models.production.meanAbsErrorPercent = lb.models.production.sumAbsErrorPercent / lb.models.production.count;
    lb.models.production.lastValidation = now;

    // Shadow models
    for (const name of ['lfFeedback', 'onlineRegression', 'kalman']) {
        const predicted = shadowModels[name];
        if (predicted == null) continue;  // Skip if shadow had no prediction

        const errPct = Math.abs(((predicted - actualCFS) / actualCFS) * 100);
        errors[name] = errPct;
        lb.models[name].count += 1;
        lb.models[name].sumAbsErrorPercent += errPct;
        lb.models[name].meanAbsErrorPercent = lb.models[name].sumAbsErrorPercent / lb.models[name].count;
        lb.models[name].lastValidation = now;
    }

    // Determine round winner (lowest error among scored models)
    let winner = null;
    let lowestError = Infinity;
    for (const name of modelNames) {
        if (errors[name] !== undefined && errors[name] < lowestError) {
            lowestError = errors[name];
            winner = name;
        }
    }

    // Update streaks
    for (const name of modelNames) {
        if (errors[name] === undefined) continue;
        if (name === winner) {
            lb.models[name].currentStreak += 1;
            lb.models[name].bestStreak = Math.max(lb.models[name].bestStreak, lb.models[name].currentStreak);
        } else {
            lb.models[name].currentStreak = 0;
        }
    }

    lb.totalRounds += 1;
    lb.lastWinner = winner;
    lb.lastValidationTime = now;

    return lb;
}

/**
 * Wraps fetch with an AbortController-based timeout.
 * @param {string} url - The URL to fetch.
 * @param {number} [timeoutMs=5000] - Timeout in milliseconds before the request is aborted.
 * @returns {Promise<Response>} Resolves with the fetch Response; rejects with a timeout Error on abort or rethrows other fetch errors.
 */
// Fetch with timeout wrapper
async function fetchWithTimeout(url, timeoutMs = 5000, headers = null) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

    try {
        const response = await fetch(url, headers ? { signal: controller.signal, headers } : { signal: controller.signal });
        clearTimeout(timeoutId);
        return response;
    } catch (error) {
        clearTimeout(timeoutId);
        if (error.name === 'AbortError') {
            throw new Error(`Request timed out after ${timeoutMs}ms`);
        }
        throw error;
    }
}

// ─────────────────────────────────────────────────────────────────────────────────────────────
// v39.11: where the river readings come from. Server only; the app is unchanged in this step.
// With USGS_API_KEY set (and USGS_SOURCE not 'old') the three USGS requests go to USGS's new service
// (api.waterdata.usgs.gov) with the key in the X-Api-Key header, and the answer is converted by the
// adapter into the old service's structure, so every parser below reads it unchanged. Without the key,
// or with USGS_SOURCE=old, the old service is called exactly as before. There is no fallback to the old
// service inside a run. The key is never put in an address and never logged.
// Plan: analysis/usgs-service-move-plan-2026-11-17.md
// ─────────────────────────────────────────────────────────────────────────────────────────────
const USGS_MAIN_TIMEOUTS_MS = [5000, 4000];   // new service: attempt 1, then one retry
const USGS_SINGLE_TIMEOUT_MS = [5000];        // temperature: one attempt

// Pure. Decides the source for one request. Returns {source, url, headers}.
function usgsRequest({ sites, params, period, oldUrl }) {
    const key = process.env.USGS_API_KEY;
    if (!key) return { source: 'old_nokey', url: oldUrl, headers: null };
    if (!/^[\x21-\x7e]+$/.test(key)) {
        // A key with a space, newline or control character is unusable as a header value, and the
        // runtime would put the value into its error message. Never log the value.
        console.warn('USGS key malformed, using the old service');
        return { source: 'old_nokey', url: oldUrl, headers: null };
    }
    if (process.env.USGS_SOURCE === 'old') return { source: 'old', url: oldUrl, headers: null };
    return {
        source: 'new',
        url: usgsAdapter.buildContinuousUrl({ sites, params, period }),
        headers: { 'X-Api-Key': key }
    };
}

// One GET plus the body read under ONE timer (the real fetch is aborted; the race also covers test stubs).
// Resolves {ok:true, json} | {ok:false, status} | {ok:false, parse:true}; rejects on network error or timeout.
async function fetchJsonCapped(url, timeoutMs, headers) {
    const controller = new AbortController();
    let timer;
    const work = (async () => {
        const response = await fetch(url, { signal: controller.signal, headers });
        if (!response.ok) return { ok: false, status: response.status };
        let json;
        try { json = await response.json(); } catch (e) { return { ok: false, parse: true, error: e }; }
        return { ok: true, json };
    })();
    work.catch(() => {});   // a late rejection after the timer won must not be unhandled
    const timeout = new Promise((_, reject) => {
        timer = setTimeout(() => {
            try { controller.abort(); } catch (_) { /* nothing to abort */ }
            reject(new Error(`Request timed out after ${timeoutMs}ms`));
        }, timeoutMs);
    });
    try {
        return await Promise.race([work, timeout]);
    } finally {
        clearTimeout(timer);
    }
}

/**
 * New-service request converted to the old structure. Retries only on timeout, network error or 5xx,
 * once per extra entry of `timeouts`. HTTP 429 is never retried (meta.src = 'new_429'). A paged,
 * malformed or unparsable answer fails without retry. Never throws.
 * @param {{url: string, headers: Object}} req - from usgsRequest (source 'new').
 * @param {number[]} timeouts - per-attempt time caps in ms.
 * @param {Object|null} meta - optional log-only out-parameter: {src, att, pub, unkQ}.
 * @returns {Promise<Object|null>} old-structure JSON, or null on failure.
 */
// Message text with the key (if it ever appears) removed. Defensive: the key is also format-checked.
function redactKey(msg) {
    let m = String(msg == null ? '' : msg);
    const k = process.env.USGS_API_KEY;
    if (k) m = m.split(k).join('[redacted]');
    return m;
}

async function fetchNewIvJson(req, timeouts, meta = null) {
    for (let i = 0; i < timeouts.length; i++) {
        const last = i === timeouts.length - 1;
        if (meta) meta.att = i + 1;
        let r;
        try {
            r = await fetchJsonCapped(req.url, timeouts[i], req.headers);
        } catch (e) {
            console.warn(`USGS new service: attempt ${i + 1} failed: ${redactKey(e && e.message)}`);
            if (last) return null;
            continue;
        }
        if (!r.ok) {
            if (r.parse) { console.error('USGS new service: JSON parse error:', redactKey(r.error && r.error.message)); return null; }
            if (r.status === 429) {
                if (meta) meta.src = 'new_429';
                console.error('USGS new service: HTTP 429 (rate limited), not retrying');
                return null;
            }
            console.warn(`USGS new service: attempt ${i + 1} got HTTP ${r.status}`);
            if (r.status >= 500 && !last) continue;
            return null;
        }
        try {
            const report = {};
            const json = usgsAdapter.toLegacyIv(r.json, report);
            if (meta) {
                meta.unkQ = report.unknownQualifiers || [];
                try { meta.pub = usgsAdapter.newestPublishTimes(r.json); } catch (_) { /* log only */ }
            }
            if (report.unknownQualifiers && report.unknownQualifiers.length) {
                console.warn('USGS new service: unknown qualifier codes passed through:', report.unknownQualifiers.join(','));
            }
            return json;
        } catch (e) {
            console.error('USGS new service: response rejected:', redactKey(e && e.message));
            return null;
        }
    }
    return null;
}

/**
 * Fetches the latest Point of Rocks water temperature (USGS param 00010) for cold-water EF model selection.
 * @param {{t?: number}|null} [out=null] - v39.2 (A3): optional out-parameter; `out.t` is set to the reading's time (epoch ms) when a valid reading is returned. The return value is unchanged.
 * @returns {Promise<number|null>} Latest water temperature in Celsius when within the sane range [-5, 40]; otherwise null (also null on fetch/parse failure or missing data).
 */
// Fetch water temperature from Point of Rocks for EF model cold adjustment
async function fetchWaterTemp(out = null) {
    const url = 'https://waterservices.usgs.gov/nwis/iv/?sites=01638500&parameterCd=00010&period=P1D&format=json';
    try {
        let json;
        const src = usgsRequest({ sites: ['01638500'], params: ['00010'], period: 'P1D', oldUrl: url });
        if (src.source === 'new') {
            json = await fetchNewIvJson(src, USGS_SINGLE_TIMEOUT_MS);
            if (!json) return null;
        } else {
            const response = await fetchWithTimeout(url, 5000);
            if (!response.ok) return null;
            json = await response.json();
        }
        const values = json?.value?.timeSeries?.[0]?.values?.[0]?.value;
        if (!values?.length) return null;

        const latest = values[values.length - 1];
        const tempC = parseFloat(latest.value);

        if (tempC >= -5 && tempC <= 40) {
            // v39.2 (A3): optional out-parameter carries the reading time for the audit log. The
            // return value is unchanged; with out = null nothing here runs.
            if (out) {
                const tMs = new Date(latest.dateTime).getTime();
                if (Number.isFinite(tMs)) out.t = tMs;
            }
            console.log(`🌡️ Water temp: ${tempC.toFixed(1)}°C — using ${tempC <= EF_MODEL.coldMaxTemp ? 'COLD' : 'default'} EF model`);
            return tempC;
        }
        return null;
    } catch (e) {
        console.warn('Water temp fetch failed:', e.message);
        return null;
    }
}

/**
 * Fetches and parses current USGS discharge (00060) and stage (00065) for all model gauges (PoR, LF, Monocacy, Goose, Broad Run, Seneca, EF) over a 2-day window.
 * @returns {Promise<{gauges: Object, data: Object}|null>} gauges maps logical names to site IDs; data is keyed by site ID with {q, h, iceAffected, history}, where history (PoR only) is an array of {timestamp, cfs}. Returns null on fetch/parse/validation failure.
 */
// Fetch current USGS data
async function fetchUSGSData(meta = null) {
    const gauges = {
        por: '01638500',      // Point of Rocks
        lf: '01646500',       // Little Falls
        monocacy: '01643000', // Monocacy
        goose: '01644000',    // Goose Creek
        broadRun: '01644280', // Broad Run (v31.0)
        seneca: '01645000',   // Seneca Creek
        ef: '01644148'        // Edwards Ferry (stage only)
    };

    const sites = Object.values(gauges).join(',');
    const url = `https://waterservices.usgs.gov/nwis/iv/?sites=${sites}&parameterCd=00060,00065&period=P2D&format=json`;

    try {
        // v39.11: `meta` is a log-only out-parameter ({src, att, pub, unkQ}); nothing reads it but the log builder.
        let json;
        const src = usgsRequest({ sites: Object.values(gauges), params: ['00060', '00065'], period: 'P2D', oldUrl: url });
        if (meta) meta.src = src.source;
        if (src.source === 'new') {
            json = await fetchNewIvJson(src, USGS_MAIN_TIMEOUTS_MS, meta);
            if (!json) return null;
        } else {
            const response = await fetchWithTimeout(url, 10000); // 10 second timeout
            if (!response.ok) {
                console.error('USGS fetch failed:', response.status, response.statusText);
                return null;
            }

            // Parse JSON with explicit error handling
            try {
                json = await response.json();
            } catch (parseError) {
                console.error('USGS JSON parse error:', parseError.message);
                return null;
            }
        }

        // Validate response schema
        const validation = validateUSGSResponse(json);
        if (!validation.valid) {
            console.error('USGS response validation failed:', validation.error);
            return null;
        }

        const data = {};

        for (const ts of json.value?.timeSeries || []) {
            const siteId = ts.sourceInfo.siteCode[0].value;
            const param = ts.variable.variableCode[0].value;
            const values = ts.values[0]?.value || [];

            if (!data[siteId]) data[siteId] = { history: [] };

            if (values.length > 0) {
                // Current value
                const latest = values[values.length - 1];
                const val = parseFloat(latest.value);
                const qualifiers = latest.qualifiers?.map(q => q.qualifierCode) || [];
                const isIce = val <= -999999 || qualifiers.includes('Ice');

                if (isIce && param === '00060') {
                    data[siteId].iceAffected = true;
                    console.log(`🧊 ${siteId}: Ice-affected (discharge)`);
                }

                if (val > 0 && val < 9999999) {
                    if (param === '00060') {
                        data[siteId].q = val;
                        // v39.2 (A3): discharge-reading time (epoch ms), the twin of hTime, so the
                        // audit log can state how old every input was. Additive; nothing reads it
                        // except the log builders.
                        data[siteId].qTime = new Date(latest.dateTime).getTime();
                    }
                    if (param === '00065') {
                        data[siteId].h = val;
                        // v37.13: stage-reading age feeds the EF divergence advisory's strict
                        // validity — a gauge frozen inside the P2D fetch window is otherwise
                        // present-but-stale with no way to know (plan §1/F7).
                        data[siteId].hTime = new Date(latest.dateTime).getTime();
                    }
                }

                // v39.6 (A5/A8): raw copy of the last 16 Edwards Ferry stage readings for the audit log
                // ONLY. Plain numbers, in its OWN try/catch, assigned last, so a failure leaves the
                // field absent and can never reach the estimate. Nothing derived is computed here
                // (the 1 h trend is computed in buildTickRecord). makeGFPrediction never reads it.
                if (siteId === gauges.ef && param === '00065') {
                    try {
                        data[siteId].hTail = values.slice(-16).map(v => ({ t: new Date(v.dateTime).getTime(), v: parseFloat(v.value) }));
                    } catch (_) { /* log-only copy; never affects the estimate */ }
                }

                // Full history for PoR (for time-shifting)
                if (siteId === gauges.por && param === '00060') {
                    data[siteId].history = values.map(v => ({
                        timestamp: new Date(v.dateTime).getTime(),
                        cfs: parseFloat(v.value)
                    })).filter(v => v.cfs > 0 && v.cfs < 500000);
                }
            }
        }

        return { gauges, data };
    } catch (e) {
        console.error('USGS fetch error:', e);
        return null;
    }
}

/**
 * Merges new Point of Rocks readings into the stored rolling history, dedups by timestamp, trims to the retention window (POR_HISTORY_MAX_AGE), and upserts.
 * @param {Object} client - Supabase client.
 * @param {Array<{timestamp: number, cfs: number}>} history - New PoR readings to merge.
 * @returns {Promise<boolean>} true on success or no-op (no history / no new readings); false if the upsert fails.
 */
// Store PoR history to Supabase
async function storePoRHistory(client, history) {
    if (!history?.length) return true;

    // Get existing timestamps to avoid duplicates
    const existing = await getObs(client, 'por_history', 'system');

    const existingTimestamps = new Set(
        (existing?.readings || []).map(r => r.timestamp)
    );

    // Merge new readings
    const newReadings = history.filter(r => !existingTimestamps.has(r.timestamp));
    if (newReadings.length === 0) {
        console.log('No new PoR readings to store');
        return true;
    }

    const allReadings = [...(existing?.readings || []), ...newReadings]
        .sort((a, b) => a.timestamp - b.timestamp);

    // Keep only the retention window (72h ≥ max PoR→GF travel ~50.6h, so the
    // time-shift lookup is covered at every flow — C16, v36.4).
    const cutoff = Date.now() - POR_HISTORY_MAX_AGE;
    const trimmedReadings = allReadings.filter(r => r.timestamp > cutoff);

    const { error: porHistErr } = await upsertObs(client, 'por_history', 'system', {
        readings: trimmedReadings,
        lastUpdate: new Date().toISOString()
    });

    if (porHistErr) {
        console.error('❌ PoR history upsert FAILED:', porHistErr.message, porHistErr.code, porHistErr.details);
        return false;
    }

    console.log(`Stored ${newReadings.length} new PoR readings, total: ${trimmedReadings.length}`);
    return true;
}

/**
 * Appends the latest GF prediction to the rolling 24h server-side history (single row of {timestamp, cfs, stage} readings) so the graph stays continuous with no browser open. Skips if the last entry is <30min old.
 * @param {Object} client - Supabase client.
 * @param {Object} prediction - Prediction object; uses predictedCFS and predictedStage (no-op when predictedCFS is falsy).
 * @returns {Promise<void>}
 */
// Store GF estimate in rolling 24h server-side history
// Ensures continuous history for graph display even when no browser is open
// Pattern: single row with array of {timestamp, cfs, stage} readings
async function storeGFHistory(client, prediction) {
    if (!prediction?.predictedCFS) return;

    const now = Date.now();
    const newEntry = {
        timestamp: now,
        cfs: prediction.predictedCFS,
        stage: prediction.predictedStage
    };

    // Load existing history
    const existing = await getObs(client, 'gf_history', 'system');

    const existingReadings = existing?.readings || [];

    // Dedup guard: skip if last entry is within 30 minutes (prevents duplicates on retries)
    if (existingReadings.length > 0) {
        const lastEntry = existingReadings[existingReadings.length - 1];
        if (now - lastEntry.timestamp < 30 * 60 * 1000) {
            console.log(`📈 GF history: skipped — last entry is ${((now - lastEntry.timestamp) / 60000).toFixed(0)}min old`);
            return;
        }
    }

    // Add new entry, trim to last 24h
    const allReadings = [...existingReadings, newEntry];
    const cutoff = now - (24 * 60 * 60 * 1000);
    const trimmedReadings = allReadings.filter(r => r.timestamp > cutoff);

    const { error: gfHistErr } = await upsertObs(client, 'gf_history', 'system', {
        readings: trimmedReadings,
        lastUpdate: new Date().toISOString()
    });

    if (gfHistErr) {
        console.error('❌ GF history upsert FAILED:', gfHistErr.message, gfHistErr.code, gfHistErr.details);
        return;
    }

    console.log(`📈 GF history: stored ${prediction.predictedCFS} cfs, ${trimmedReadings.length} entries in 24h window`);
}

/**
 * Appends a predicted-vs-actual validation pair to the rolling 7-day server-side validation history. Skips if the last entry is <30min old.
 * @param {Object} client - Supabase client.
 * @param {number} predictedCFS - Predicted (corrected/displayed) GF discharge in cfs (rounded before storage).
 * @param {number} actualCFS - Observed Little Falls discharge in cfs (rounded before storage).
 * @param {number} errorPercent - Signed error percent (rounded to 0.1) for this pair.
 * @param {string} flowBin - Flow-range bin label for the prediction.
 * @param {string} flowState - Flow state ('rising'/'falling'/'steady') for the prediction.
 * @param {{efDivergence?: (number|null), divergenceActive?: (boolean|null), lfResidualActive?: (boolean|null), lfResidualLastErrPct?: (number|null)}} [divergence={}] - Prediction-time advisory states (v37.13 EF divergence, v37.15 LF residual; null-safe for legacy rows).
 * @param {number|null} [outlierZ=null] - v39.0: z-score of a soft statistical outlier; stamped as `outlierZ` (one decimal) only when finite.
 * @returns {Promise<'written'|'deduped'|'error'>} v39.2 (A3): what happened, for the audit log only (`deduped` = the 30-min guard skipped it, `error` = the upsert failed). Callers outside the log ignore it.
 */
async function storeValidationPair(client, predictedCFS, actualCFS, errorPercent, flowBin, flowState, divergence = {}, outlierZ = null) {
    const now = Date.now();
    const newEntry = {
        timestamp: now,
        predictedCFS: Math.round(predictedCFS),
        actualCFS: Math.round(actualCFS),
        errorPercent: Math.round(errorPercent * 10) / 10,
        flowBin,
        flowState,
        // v37.13: prediction-time EF divergence advisory state (null for legacy pending rows)
        efDivergence: divergence.efDivergence ?? null,
        divergenceActive: divergence.divergenceActive ?? null,
        // v37.15: prediction-time LF-residual advisory state (null for legacy pending rows)
        lfResidualActive: divergence.lfResidualActive ?? null,
        lfResidualLastErrPct: divergence.lfResidualLastErrPct ?? null
    };
    // v39.0: z-score of a soft statistical outlier (one decimal); absent on every other entry.
    if (Number.isFinite(outlierZ)) newEntry.outlierZ = Math.round(outlierZ * 10) / 10;

    const existing = await getObs(client, 'gf_validation_history', 'system');

    const existingReadings = existing?.readings || [];

    if (existingReadings.length > 0) {
        const lastEntry = existingReadings[existingReadings.length - 1];
        if (now - lastEntry.timestamp < 30 * 60 * 1000) {
            console.log(`📊 Validation history: skipped — last entry is ${((now - lastEntry.timestamp) / 60000).toFixed(0)}min old`);
            return 'deduped';
        }
    }

    const allReadings = [...existingReadings, newEntry];
    const cutoff = now - (7 * 24 * 60 * 60 * 1000);
    const trimmedReadings = allReadings.filter(r => r.timestamp > cutoff);

    const { error: valHistErr } = await upsertObs(client, 'gf_validation_history', 'system', {
        readings: trimmedReadings,
        lastUpdate: new Date().toISOString()
    });

    if (valHistErr) {
        console.error('❌ Validation history upsert FAILED:', valHistErr.message, valHistErr.code, valHistErr.details);
        return 'error';
    }

    console.log(`📊 Validation history: stored ${Math.round(predictedCFS)} vs ${Math.round(actualCFS)} cfs (${errorPercent.toFixed(1)}%), ${trimmedReadings.length} entries in 7d window`);
    return 'written';
}

/**
 * Selects the Point of Rocks reading closest to `hoursAgo` ago using the shared outlier-robust selection (selectHistoricReading), matching the client's time-shift lookup.
 * @param {Array<{timestamp: number, cfs: number}>} history - PoR reading history.
 * @param {number} hoursAgo - How many hours back to look up.
 * @returns {{cfs: number, actualHoursAgo: number}|null} The selected reading's cfs plus the actual age (hours) of the matched entry, or null if no history or no match within the selection window.
 */
// Get PoR reading from X hours ago. Uses the same outlier-robust selection as the
// client (selectHistoricReading, shared/model.js) so the server's time-shift lookup
// matches the displayed one on identical input (C8, v36.4). The 1h null-within-window
// guard now comes solely from selectHistoricReading's internal matchMs default (1h).
function getPoRFromHistory(history, hoursAgo) {
    if (!history?.length) return null;

    const targetTime = Date.now() - (hoursAgo * 60 * 60 * 1000);
    const closest = selectHistoricReading(history, targetTime);
    if (!closest) return null;

    // Build the {cfs, actualHoursAgo} shape explicitly from the selected ENTRY — do not
    // return the entry itself, or actualHoursAgo would be undefined and silently zero out
    // the PoR-delta staleness decay downstream.
    return {
        cfs: closest.cfs,
        actualHoursAgo: (Date.now() - closest.timestamp) / (60 * 60 * 1000)
    };
}

// estimateLFFlowFromStage and estimateLFStage imported from ./shared/model
// getFlowState imported from shared/model.js

// --- Server-side shadow model state management ---

/**
 * Loads persisted shadow-model state from Supabase, merging onto defaults so missing/new fields are populated. Fail-safe: returns defaults on read error.
 * @param {Object} client - Supabase client.
 * @returns {Promise<Object>} Shadow state with lfFeedback ({correctionFactor, lastPredictedLF, lastPredictionTime, alpha}), onlineRegression ({weights, learningRate, nFeatures, trainCount}), and kalman ({x, P, Q_base, initialized}).
 */
async function loadShadowModelState(client) {
    const defaults = {
        lfFeedback: { correctionFactor: 0, lastPredictedLF: null, lastPredictionTime: null, alpha: 0.4 },
        onlineRegression: { weights: null, learningRate: 0.001, nFeatures: 9, trainCount: 0 },
        kalman: { x: null, P: null, Q_base: 0.0001, initialized: false }
    };
    try {
        const stored = await getObs(client, 'shadow_model_state', 'system');
        if (stored) {
            if (stored.lfFeedback) Object.assign(defaults.lfFeedback, stored.lfFeedback);
            if (stored.onlineRegression) Object.assign(defaults.onlineRegression, stored.onlineRegression);
            if (stored.kalman) Object.assign(defaults.kalman, stored.kalman);
            return defaults;
        }
    } catch (e) {
        console.warn('Shadow state load failed (non-fatal):', e.message);
    }
    return defaults;
}

/**
 * Persists shadow-model state to Supabase, stamping state.lastUpdated. Fail-safe: swallows errors (non-fatal warning).
 * @param {Object} client - Supabase client.
 * @param {Object} state - Shadow-model state object (lfFeedback/onlineRegression/kalman) to persist.
 * @returns {Promise<void>}
 */
async function saveShadowModelState(client, state) {
    try {
        state.lastUpdated = new Date().toISOString();
        await upsertObs(client, 'shadow_model_state', 'system', state);
    } catch (e) {
        console.warn('Shadow state save failed (non-fatal):', e.message);
    }
}

/**
 * Shadow model 1: corrects the production CFS by a fast EMA (alpha) of the recent GF→LF discrepancy, learning only when the prior prediction is 4–12h old. Mutates `state`.
 * @param {number} productionCFS - Current production (raw) GF estimate in cfs; null/<=0 returns null.
 * @param {number} lfActualCFS - Observed Little Falls discharge in cfs; falsy returns null.
 * @param {Object} state - LF-feedback state ({correctionFactor, lastPredictedLF, lastPredictionTime, alpha}); mutated in place.
 * @returns {{cfs: number, stage: number}|null} Corrected LF-scale prediction (cfs + estimated stage), or null when inputs are missing or the corrected value is <= 0.
 */
// --- Server Shadow Model 1: LF Feedback ---
// Tracks recent GF→LF discrepancy with fast EMA (α=0.4).
// Ported from src/estimation/shadow-models.js lines 18-57
function shadowLFFeedback(productionCFS, lfActualCFS, state) {
    if (!productionCFS || productionCFS <= 0 || !lfActualCFS) return null;

    if (state.lastPredictedLF !== null && state.lastPredictionTime !== null) {
        const hoursSincePrediction = (Date.now() - state.lastPredictionTime) / 3600000;
        if (hoursSincePrediction >= 4 && hoursSincePrediction <= 12) {
            const discrepancy = (lfActualCFS - state.lastPredictedLF) / state.lastPredictedLF;
            const clampedDisc = Math.max(-0.30, Math.min(0.30, discrepancy));
            state.correctionFactor = state.alpha * clampedDisc + (1 - state.alpha) * state.correctionFactor;
            state.lastPredictedLF = null;
            state.lastPredictionTime = null;
        }
    }

    const correctedCFS = Math.round(productionCFS * (1 + state.correctionFactor));

    if (state.lastPredictedLF === null) {
        state.lastPredictedLF = correctedCFS;
        state.lastPredictionTime = Date.now();
    }

    if (correctedCFS <= 0) return null;
    return { cfs: correctedCFS, stage: estimateLFStage(correctedCFS) };
}

/**
 * Shadow model 2: predicts LF discharge from a 9-feature linear model trained online by SGD toward the observed LF. Mutates `state` (weights/trainCount).
 * @param {number} productionCFS - Current production (raw) GF estimate in cfs; null/<=0 returns null. Also feeds the recent-error feature.
 * @param {Object} inputs - Feature inputs: porCFS (required), porROC, efEstimateCFS, tribSumCFS, lfActualCFS (required), hourFraction.
 * @param {Object} state - Online-regression state ({weights, learningRate, nFeatures, trainCount}); weights are lazily initialized and updated in place.
 * @returns {{cfs: number, stage: number}|null} Predicted LF-scale value (cfs + estimated stage), or null when required inputs are missing or the result is <= 0.
 */
// --- Server Shadow Model 2: Online Regression ---
// Multi-feature weighted regression with online SGD.
// Ported from src/estimation/shadow-models.js lines 63-142
function shadowOnlineRegression(productionCFS, inputs, state) {
    if (!productionCFS || productionCFS <= 0 || !inputs.lfActualCFS) return null;
    if (!inputs.porCFS) return null;

    if (!state.weights) {
        state.weights = new Array(state.nFeatures).fill(0);
        state.weights[0] = 0;      // bias
        state.weights[1] = 1.0;    // PoR CFS (dominant feature)
        state.weights[2] = 0;      // PoR rate of change
        state.weights[3] = 0;      // EF estimate
        state.weights[4] = 0;      // tributary sum
        state.weights[5] = 0;      // LF actual
        state.weights[6] = 0;      // sin(hour)
        state.weights[7] = 0;      // cos(hour)
        state.weights[8] = 0;      // recent error signal
    }

    const porROC = inputs.porROC ? inputs.porROC / 10 : 0;
    const efCFS = (inputs.efEstimateCFS || 0) / 10000;
    const tribSum = (inputs.tribSumCFS || 0) / 1000;
    const lfCFS = inputs.lfActualCFS / 10000;
    const hour = inputs.hourFraction;
    const sinHr = Math.sin(2 * Math.PI * hour / 24);
    const cosHr = Math.cos(2 * Math.PI * hour / 24);
    const recentError = (productionCFS - inputs.lfActualCFS) / Math.max(1, inputs.lfActualCFS);

    const features = [
        1,                          // bias
        inputs.porCFS / 10000,      // PoR (normalized)
        porROC,                     // PoR rate of change
        efCFS,                      // EF estimate
        tribSum,                    // tributary sum
        lfCFS,                      // LF actual
        sinHr,                      // sin(hour)
        cosHr,                      // cos(hour)
        recentError                 // recent error signal
    ];

    let prediction = 0;
    for (let i = 0; i < state.nFeatures; i++) {
        prediction += state.weights[i] * features[i];
    }
    prediction *= 10000;

    const target = inputs.lfActualCFS / 10000;
    const predNorm = prediction / 10000;
    const error = target - predNorm;

    if (Math.abs(error) > 0.001) {
        const lr = state.learningRate / (1 + state.trainCount * 0.0001);
        for (let i = 0; i < state.nFeatures; i++) {
            state.weights[i] += lr * error * features[i];
        }
        state.trainCount++;
    }

    const resultCFS = Math.round(Math.max(0, prediction));
    if (resultCFS <= 0) return null;
    return { cfs: resultCFS, stage: estimateLFStage(resultCFS) };
}

/**
 * Shadow model 3: a sequential Kalman filter that predicts forward from production CFS then assimilates LF actual (R=2%), time-shifted PoR/0.835 (R=5%), and the EF estimate (R=10%). Mutates `state` (x, P).
 * @param {number} productionCFS - Current production (raw) GF estimate in cfs; null/<=0 returns null. Used to seed/predict the state.
 * @param {Object} inputs - Observation inputs: lfActualCFS (required), porCFS (optional), efEstimateCFS (optional), isRising (boolean, inflates process noise).
 * @param {Object} state - Kalman state ({x, P, Q_base, initialized}); lazily initialized and updated in place.
 * @returns {{cfs: number, stage: number}|null} Filtered LF-scale estimate (cfs + estimated stage), or null when inputs are missing or the result is <= 0.
 */
// --- Server Shadow Model 3: Kalman Filter ---
// Sequential Kalman: assimilate LF (R=2%), PoR/0.835 (R=5%), EF (R=10%).
// Ported from src/estimation/shadow-models.js lines 148-219
function shadowKalman(productionCFS, inputs, state) {
    if (!productionCFS || productionCFS <= 0 || !inputs.lfActualCFS) return null;

    if (!state.initialized) {
        state.x = productionCFS;
        state.P = (productionCFS * 0.10) ** 2;
        state.initialized = true;
    }

    const x_prior = state.x;
    const innovation = productionCFS - x_prior;
    const x_predict = x_prior + 0.7 * innovation;

    const Q_mult = inputs.isRising ? 4.0 : 1.0;
    const Q = state.Q_base * (x_predict ** 2) * Q_mult;
    let P_predict = state.P + Q;

    let x_updated = x_predict;
    let P_updated = P_predict;

    // Observation 1: LF actual (R = 2%)
    const lfCFS = inputs.lfActualCFS;
    const R_lf = (lfCFS * 0.02) ** 2;
    let K = P_updated / (P_updated + R_lf);
    x_updated = x_updated + K * (lfCFS - x_updated);
    P_updated = (1 - K) * P_updated;

    // Observation 2: PoR time-shifted (R = 5%)
    if (inputs.porCFS) {
        const porEstimate = inputs.porCFS / 0.835;
        const R_por = (porEstimate * 0.05) ** 2;
        K = P_updated / (P_updated + R_por);
        x_updated = x_updated + K * (porEstimate - x_updated);
        P_updated = (1 - K) * P_updated;
    }

    // Observation 3: EF power-law estimate (R = 10%)
    if (inputs.efEstimateCFS && inputs.efEstimateCFS > 0) {
        const R_ef = (inputs.efEstimateCFS * 0.10) ** 2;
        K = P_updated / (P_updated + R_ef);
        x_updated = x_updated + K * (inputs.efEstimateCFS - x_updated);
        P_updated = (1 - K) * P_updated;
    }

    state.x = x_updated;
    state.P = P_updated;

    const resultCFS = Math.round(Math.max(0, x_updated));
    if (resultCFS <= 0) return null;
    return { cfs: resultCFS, stage: estimateLFStage(resultCFS) };
}

/**
 * Runs all three shadow models against the current inputs, each guarded so one failure can't break the others, and returns their predicted CFS. Mutates the per-model state inside shadowState.
 * @param {number} productionCFS - Production (raw) GF estimate in cfs used as each model's operating point.
 * @param {{data: Object, gauges: Object}} usgsData - Parsed USGS data/gauge map; source of LF/PoR/tributary discharge.
 * @param {Object} prediction - Current prediction object; uses efEstimateCFS.
 * @param {Object|null} porRiseRate - PoR rise-rate descriptor ({ratePerHour, flowState}) used for ROC and rising flag.
 * @param {Object} shadowState - Combined shadow state ({lfFeedback, onlineRegression, kalman}); mutated in place.
 * @returns {{lfFeedback: number|null, onlineRegression: number|null, kalman: number|null}} Each model's predicted CFS, or null where the model declined/failed.
 */
// --- Server shadow model orchestrator ---
function runServerShadowModels(productionCFS, usgsData, prediction, porRiseRate, shadowState) {
    const { data, gauges } = usgsData;
    const results = { lfFeedback: null, onlineRegression: null, kalman: null };

    const lfActualCFS = data[gauges.lf]?.q;
    const porCFS = data[gauges.por]?.q;
    const monocacyCFS = data[gauges.monocacy]?.q || 0;
    const gooseCFS = data[gauges.goose]?.q || 0;
    const broadRunCFS = data[gauges.broadRun]?.q || 0;
    const senecaCFS = data[gauges.seneca]?.q || 0;
    const tribSumCFS = monocacyCFS + gooseCFS + broadRunCFS + senecaCFS;

    const efEstimateCFS = prediction.efEstimateCFS || 0;
    const porROC = porRiseRate?.ratePerHour || 0;
    const isRising = porRiseRate?.flowState === 'rising';
    const hourFraction = new Date().getHours() + new Date().getMinutes() / 60;

    try {
        const r = shadowLFFeedback(productionCFS, lfActualCFS, shadowState.lfFeedback);
        results.lfFeedback = r?.cfs || null;
    } catch (e) { console.warn('🏇 LF Feedback failed:', e.message); }

    try {
        const r = shadowOnlineRegression(productionCFS,
            { porCFS, porROC, efEstimateCFS, tribSumCFS, lfActualCFS, hourFraction },
            shadowState.onlineRegression);
        results.onlineRegression = r?.cfs || null;
    } catch (e) { console.warn('🏇 Online Regression failed:', e.message); }

    try {
        const r = shadowKalman(productionCFS,
            { lfActualCFS, porCFS, efEstimateCFS, isRising },
            shadowState.kalman);
        results.kalman = r?.cfs || null;
    } catch (e) { console.warn('🏇 Kalman failed:', e.message); }

    return results;
}

/**
 * Loads the 18 EMA correction bins (gf_correction_bin rows) and assembles them via buildCorrectionBins for the prediction path. Fail-safe: returns {} (correction 0 / RAW model) on read error.
 * @param {Object} client - Supabase client.
 * @returns {Promise<Object>} Correction-bin map keyed by bin, or {} when the read fails.
 */
// Load the 18 EMA correction bins for the prediction path. Fail-safe: on read error
// return {} so the model predicts RAW (correction 0) rather than crashing, and WARN
// loudly so a silent raw-model regression is visible in the cron logs.
async function loadCorrectionBins(client) {
    const { data: rows, error } = await getObsRows(client, 'gf_correction_bin', { columns: 'gauge_id, data' });
    if (error) {
        console.warn(`⚠️ Failed to load correction bins — predicting RAW (correction=0): ${error.message}`);
        return {};
    }
    return buildCorrectionBins(rows);
}

/**
 * Computes the Great Falls nowcast: time-shifts PoR to GF (iterated to self-consistency), adds tributary inflows, applies the PoR-delta staleness correction, blends the flow-weighted EF power-law estimate, end-applies the learned EMA bin correction, and caps at 120% of LF (display-only).
 * @param {{data: Object, gauges: Object}} usgsData - Parsed USGS data/gauge map; requires LF and PoR discharge (returns null if either missing).
 * @param {Array<{timestamp: number, cfs: number}>} porHistory - PoR reading history for time-shifting and rise-rate.
 * @param {number|null} [waterTempC=null] - Water temperature in Celsius for cold-water EF model selection (<= coldMaxTemp uses the cold coefficients).
 * @param {Object} [correctionBins={}] - The 18 EMA correction bins; the learned correction is END-APPLIED (v36.0) via applyGFCorrection.
 * @param {Object|null} [trace=null] - v39.2 (A3): optional WRITE-ONLY out-parameter for the audit log. Filled with primitives copied from locals that already exist; never read by this function, and the return value is identical with or without it. Fields: monoFlow gooseFlow brFlow senFlow fbMono fbGoose fbBr fbSen rate rst t0 t it stop mult nohist gf2lf histTs histCfs histAgo preCfs preShifted pct decay ratio deltaOn porEst efDisc efSkip rawUnc corr unc ceilLim ceilBound.
 * @returns {Object|null} Prediction record with predictedCFS/predictedStage (corrected, displayed), rawFinalCFS/rawFinalStage (uncorrected learning target), correctionApplied, flowBin, flowState, travelTimeGFtoLF, validationDue, EF fields (efStage/efEstimateCFS/efModelType/efWeight), waterTempC, useTimeShifted, useEfEnsemble, ceilingApplied, and lfCFS. Returns null when LF or PoR data is missing.
 */
// Make GF prediction
// waterTempC: water temperature in Celsius for cold-water EF model adjustment
// correctionBins: the 18 EMA bins; the learned correction is END-APPLIED (v36.0) — see applyGFCorrection
function makeGFPrediction(usgsData, porHistory, waterTempC = null, correctionBins = {}, trace = null) {
    const { data, gauges } = usgsData;

    const lf = data[gauges.lf];
    const por = data[gauges.por];
    const monocacy = data[gauges.monocacy];
    const goose = data[gauges.goose];
    const broadRun = data[gauges.broadRun];
    const seneca = data[gauges.seneca];
    const ef = data[gauges.ef];

    if (!lf?.q || !por?.q) {
        console.log('Missing LF or PoR data');
        return null;
    }

    // Travel times, iterated to PoR-self-consistency — mirrors the client
    // great-falls.js:340-360 loop so the server's time-shift matches the displayed one
    // (C8, v36.4). Converges in 1 pass at normal/high flow (historic≈current), so output
    // is unchanged there; it only shifts the lookup at low flow where the curve is steep.
    const porRiseRate = getPoRRiseRateFromHistory(porHistory);
    let mult = getFlowMultiplier(lf.q);   // scalar (server returns a number); lf.q guaranteed by the !lf?.q guard above
    let travelPoRtoGF = getPoRtoGFTravelTime(mult, porRiseRate);
    let historicPoR = null;
    // v39.2 (A3): audit-only locals. `stop` says which exit ended the loop, `passes` how many bodies
    // ran, `travelPoRtoGF0` the first travel time. None is read by model code.
    const travelPoRtoGF0 = travelPoRtoGF;
    let stop = 'max_iter';
    let passes = 0;
    for (let iteration = 0; iteration < 3; iteration++) {
        passes = iteration + 1;
        const tryHistoric = getPoRFromHistory(porHistory, travelPoRtoGF);
        if (!tryHistoric) { stop = historicPoR ? 'hist_lost' : 'no_hist'; break; }
        historicPoR = tryHistoric;
        const historicMult = getFlowMultiplier(historicPoR.cfs);   // bare scalar — NO .mult (server getFlowMultiplier returns a number)
        const newTravelTime = getPoRtoGFTravelTime(historicMult, porRiseRate);
        if (Math.abs(newTravelTime - travelPoRtoGF) < 1.0) { stop = 'converged'; break; }  // converged: keep current historicPoR / travel / mult
        travelPoRtoGF = newTravelTime;
        mult = historicMult;
    }
    const travelGFtoLF = getGFtoLFTravelTime(mult, porRiseRate);
    if (trace) {
        trace.rate = porRiseRate ? porRiseRate.ratePerHour : null;
        trace.rst = porRiseRate ? porRiseRate.flowState : null;
        trace.t0 = travelPoRtoGF0;
        trace.t = travelPoRtoGF;
        trace.it = passes;
        trace.stop = stop;
        trace.mult = mult;
        trace.nohist = historicPoR === null;
        trace.gf2lf = travelGFtoLF;
        // The selected reading's time. getPoRFromHistory returns age, not the timestamp; reading
        // times are minute-aligned, so rounding to the minute recovers it exactly.
        trace.histTs = historicPoR ? Math.round((Date.now() - historicPoR.actualHoursAgo * 3600000) / 60000) * 60000 : null;
        trace.histCfs = historicPoR ? historicPoR.cfs : null;
        trace.histAgo = historicPoR ? historicPoR.actualHoursAgo : null;
    }

    // Tributary contributions (real-time gauge data, with drainage-area fallbacks)
    const monocacyFlow = monocacy?.q || (lf.q * TRIB_FALLBACK.monocacy);
    const gooseFlow = goose?.q || (lf.q * TRIB_FALLBACK.goose);
    const broadRunFlow = broadRun?.q || (lf.q * TRIB_FALLBACK.broadRun);
    const senecaFlow = seneca?.q || (lf.q * TRIB_FALLBACK.seneca);
    if (trace) {
        trace.monoFlow = monocacyFlow; trace.gooseFlow = gooseFlow;
        trace.brFlow = broadRunFlow; trace.senFlow = senecaFlow;
        trace.fbMono = !monocacy?.q; trace.fbGoose = !goose?.q;
        trace.fbBr = !broadRun?.q; trace.fbSen = !seneca?.q;
    }

    let porEstimateCFS;
    let useTimeShifted = false;

    if (historicPoR) {
        porEstimateCFS = historicPoR.cfs + monocacyFlow + gooseFlow + broadRunFlow + senecaFlow;
        useTimeShifted = true;
        if (trace) { trace.preCfs = porEstimateCFS; trace.preShifted = true; }

        // PoR-delta staleness correction: if PoR has changed significantly
        // since the time-shifted reading, scale the estimate proportionally.
        // Uses decay factor to account for wave travel (not all change has reached GF yet).
        const porChangeRatio = por.q / historicPoR.cfs;
        const porChangePct = (porChangeRatio - 1) * 100;
        if (trace) { trace.pct = porChangePct; trace.deltaOn = Math.abs(porChangePct) > 5; }

        if (Math.abs(porChangePct) > 5) {
            const fractionElapsed = Math.min(1.0, (historicPoR.actualHoursAgo || 0) / Math.max(1, travelPoRtoGF));
            const decayFactor = Math.min(DECAY_CAP, Math.sqrt(fractionElapsed));  // v28.0: lowered from 0.75
            const appliedRatio = 1 + (porChangeRatio - 1) * decayFactor;
            const rawEstimate = porEstimateCFS;
            if (trace) { trace.decay = decayFactor; trace.ratio = appliedRatio; }
            porEstimateCFS = Math.round(porEstimateCFS * appliedRatio);
            console.log(`📊 PoR-delta correction: ${porChangePct > 0 ? '+' : ''}${porChangePct.toFixed(1)}%. ` +
                `Decay: ${(decayFactor*100).toFixed(0)}%. Estimate: ${rawEstimate} → ${porEstimateCFS} cfs`);
        }
    } else {
        porEstimateCFS = por.q + monocacyFlow + gooseFlow + broadRunFlow + senecaFlow;
        if (trace) { trace.preCfs = porEstimateCFS; trace.preShifted = false; }
    }
    if (trace) trace.porEst = porEstimateCFS;

    // Edwards Ferry power-law estimate with cold-water adjustment
    // Cold water (≤10°C): 160 × EF^2.36
    // Default (>10°C or unknown): 126 × EF^2.46
    let efEstimateCFS = null;
    let useEfEnsemble = false;
    let efModelType = 'default';
    const efStage = ef?.h || null;

    if (efStage && efStage >= EF_MODEL.minStage && efStage <= EF_MODEL.maxStage) {
        // Select coefficients based on water temperature
        const useCold = waterTempC !== null && waterTempC <= EF_MODEL.coldMaxTemp;
        const coef = useCold ? EF_MODEL.coldCoef : EF_MODEL.coef;
        const exp = useCold ? EF_MODEL.coldExp : EF_MODEL.exp;
        efModelType = useCold ? 'cold' : (waterTempC !== null ? 'default' : 'default-no-temp');

        efEstimateCFS = coef * Math.pow(efStage, exp);
        if (efEstimateCFS > 500 && efEstimateCFS < 500000) {
            useEfEnsemble = true;
        }
    }

    // Weighted ensemble with flow-dependent EF weight
    const flowState = getFlowState(porHistory, por.q);
    const timeShiftedHoursAgo = historicPoR ? historicPoR.actualHoursAgo : null;

    let estimatedCFS;
    let efWeightUsed = null;
    if (useEfEnsemble) {
        efWeightUsed = getEFWeight(porEstimateCFS);
        const porWeight = 1 - efWeightUsed;

        // Discrepancy guard: >50% difference likely means ice/backwater/malfunction
        const discrepancy = Math.abs(efEstimateCFS - porEstimateCFS) / porEstimateCFS;
        if (trace) { trace.efDisc = discrepancy; trace.efSkip = discrepancy > 0.50; }
        if (discrepancy > 0.50) {
            console.log(`⚠️ Skipping EF: ${Math.round(discrepancy*100)}% discrepancy`);
            estimatedCFS = porEstimateCFS;
            useEfEnsemble = false;
            efWeightUsed = null;
        } else {
            estimatedCFS = porWeight * porEstimateCFS + efWeightUsed * efEstimateCFS;
            console.log(`🔀 Ensemble: ${(porWeight*100).toFixed(0)}% PoR (${Math.round(porEstimateCFS)}) + ${(efWeightUsed*100).toFixed(0)}% EF (${Math.round(efEstimateCFS)}) = ${Math.round(estimatedCFS)} cfs`);
        }
    } else {
        estimatedCFS = porEstimateCFS;
    }

    // v36.0: END-APPLY the learned EMA correction AFTER the ensemble (unit gain), with a
    // display-only 120%-LF ceiling guard on the CORRECTED output. `estimatedCFS` here is the
    // raw final — post-ensemble, PRE-ceiling. This UNCLIPPED raw final is the learning target
    // (the ceiling never censors it), and the correction bin is taken off it, so the bin the
    // correction is APPLIED from is the same bin the EMA LEARNS into.
    const rawFinalUnclipped = estimatedCFS;
    const { flowBin, correction, correctedFinalUnclipped, correctedFinal, ceilingApplied } = applyGFCorrection({
        rawFinalUnclipped, lfCFS: lf.q, correctionBins, flowState
    });
    if (trace) {
        trace.rawUnc = rawFinalUnclipped;
        trace.corr = correction;
        trace.unc = correctedFinalUnclipped;
        trace.ceilLim = lf.q * CEILING_RATIO;
        trace.ceilBound = ceilingApplied;
    }
    if (correction !== 0) {
        console.log(`🎯 EMA correction (${flowBin}/${flowState}): raw ${Math.round(rawFinalUnclipped)} − ${Math.round(correction)} = ${Math.round(correctedFinal)} cfs${ceilingApplied ? ' (ceiling)' : ''}`);
    } else if (ceilingApplied) {
        console.log(`🔒 LF ceiling: ${Math.round(rawFinalUnclipped)} → ${Math.round(correctedFinal)} cfs (120% of LF ${Math.round(lf.q)})`);
    }

    return {
        timestamp: new Date().toISOString(),
        predictedCFS: Math.round(correctedFinal),                                   // displayed + headline (corrected)
        predictedStage: Math.round(estimateLFStage(correctedFinal) * 100) / 100,    // displayed stage
        rawFinalCFS: Math.round(rawFinalUnclipped),                                 // EMA learning target (raw, unclipped)
        rawFinalStage: Math.round(estimateLFStage(rawFinalUnclipped) * 100) / 100,  // stage-error learning target
        correctionApplied: Math.round(correction),                                  // signed EMA correction applied
        porCFS: Math.round(por.q),
        porEstimateCFS: Math.round(porEstimateCFS),  // PoR-only estimate before blending
        historicPorCFS: historicPoR ? Math.round(historicPoR.cfs) : null,
        monocacyCFS: Math.round(monocacyFlow),
        gooseCFS: Math.round(gooseFlow),
        flowBin,
        flowState,
        travelTimeGFtoLF: travelGFtoLF,
        validationDue: new Date(Date.now() + travelGFtoLF * 60 * 60 * 1000).toISOString(),
        efStage,
        efEstimateCFS: efEstimateCFS ? Math.round(efEstimateCFS) : null,
        efModelType,                         // 'cold', 'default', or 'default-no-temp'
        efWeight: efWeightUsed,              // Flow-dependent logistic weight (0 below 1000 cfs, ramps to W_MAX=0.40)
        waterTempC,                          // Water temperature used for model selection
        useTimeShifted,
        useEfEnsemble,
        ceilingApplied,
        lfCFS: Math.round(lf.q)
    };
}

/**
 * Validates due pending GF predictions against actual LF: cleans stale/unparseable rows, claims each row idempotently (delete-before-learn), runs two-tier anomaly detection (hard = Checks 2/3; soft = EF discrepancy, large error and, since v39.0, statistical outliers), and on non-hard-flagged obs updates the EMA flow bin, stage bin, EF correlation, metadata accuracy, validation history, and shadow leaderboard. Learns on the RAW residual; headline scores the CORRECTED residual.
 * @param {Object} client - Supabase client.
 * @param {{data: Object, gauges: Object}} usgsData - Parsed USGS data/gauge map; requires LF discharge within [500, 500000] cfs or validation is skipped.
 * @param {number|null|undefined} waterTempC - Current water temperature (Celsius) for cold-water EF model selection in the EF cross-check.
 * @param {{budget: LogBudget, defer?: boolean, queue?: Array}|null} [logCtx=null] - v39.2 (A3): when set, one `validation_log` row is recorded per terminal fate of a pending row (non-fatal, time-bounded, never read by learning); with `defer` the rows are queued and written after the success ping. Null (the default) records nothing.
 * @returns {Promise<{validated: number, cleaned: number}>} Counts of predictions validated and stale/invalid rows cleaned (returns 0 when there is no LF data, LF is out of range, or there are no pending rows).
 */
// Check and validate pending predictions
// waterTempC: current water temperature (°C) for cold-water EF model selection in anomaly check
async function validatePendingPredictions(client, usgsData, waterTempC, logCtx = null) {
    const { data, gauges } = usgsData;
    const lf = data[gauges.lf];
    const seneca = data[gauges.seneca];
    const ef = data[gauges.ef];  // Edwards Ferry - needed for ice detection cross-check

    if (!lf?.q) {
        console.log('No LF data for validation');
        return 0;
    }

    // Sanity check
    if (lf.q < 500 || lf.q > 500000) {
        console.log(`LF reading ${lf.q} outside valid range, skipping validation`);
        return 0;
    }

    // Get pending predictions
    const { data: pending, error } = await client
        .from('potomac_observations')
        .select('id, data, created_at')
        .eq('observation_type', 'gf_prediction')
        .eq('gauge_id', 'pending')
        .order('created_at', { ascending: true });

    if (error || !pending?.length) {
        console.log('No pending predictions to validate');
        return 0;
    }

    console.log(`Found ${pending.length} pending predictions to check`);

    const now = new Date();
    const staleThreshold = 48 * 60 * 60 * 1000; // 48 hours
    let validated = 0;
    let cleaned = 0;
    // v37.15: validated pairs feed the LF-residual advisory (handler step 5c). BOTH paths
    // report (regular + hard-flagged) — the advisory's motivating misses were hard-flagged.
    const pairs = [];

    for (const pred of pending) {
        const validationDue = new Date(pred.data.validationDue);
        const createdAt = new Date(pred.created_at);
        const ageMs = now - createdAt;

        // Clean up stale predictions FIRST — older than 48h, or with an unparseable
        // created_at (NaN age) that could otherwise never age out. This must run
        // before the validationDue check below so a row with a bad due date can't
        // occupy the single pending slot forever (C12 deadlock).
        // Note: UPDATE to 'expired' hits the unique constraint, so we delete.
        if (isNaN(ageMs) || ageMs > staleThreshold) {
            const ageLabel = isNaN(ageMs) ? 'unparseable created_at' : `${Math.round(ageMs/3600000)}h old`;
            console.log(`🧹 Cleaning stale prediction (${ageLabel})`);
            const { error: staleErr } = await client.from('potomac_observations')
                .delete()
                .eq('id', pred.id);
            if (staleErr) {
                console.error(`❌ Stale cleanup FAILED for ${pred.id}:`, staleErr.message, staleErr.code, staleErr.details);
            }
            await logValidationFate(client, logCtx, 'stale_deleted', pred, Date.now(), () => ({
                ageH: isNaN(ageMs) ? null : ageMs / 3600000, delFailed: !!staleErr
            }));
            cleaned++;
            continue;
        }

        // A prediction whose validationDue can't be parsed can never validate —
        // delete it now rather than skip it forever (C12 deadlock).
        if (isNaN(validationDue.getTime())) {
            console.log(`🧹 Cleaning prediction with invalid validationDue: ${pred.id}`);
            const { error: badDueErr } = await client.from('potomac_observations')
                .delete()
                .eq('id', pred.id);
            if (badDueErr) {
                console.error(`❌ Invalid-date cleanup FAILED for ${pred.id}:`, badDueErr.message, badDueErr.code, badDueErr.details);
            }
            await logValidationFate(client, logCtx, 'bad_due_deleted', pred, Date.now(), () => ({
                ageH: ageMs / 3600000, delFailed: !!badDueErr
            }));
            cleaned++;
            continue;
        }

        // v34.0: Reject validations >2.5h after due time
        // With 1h cron, normal delay is 0-1h; beyond that, flow conditions have changed too much
        // Predictions that miss the window remain pending until 48h stale cleanup expires them
        const validationDelayMs = now - validationDue;
        if (now >= validationDue && validationDelayMs <= VALIDATION_MAX_DELAY_MS) {
            const delayMinutes = Math.round(validationDelayMs / 60000);
            console.log(`⏱️ Validation delay: ${delayMinutes}min after due time`);

            // v34.0: Validate against raw LF discharge (not LF - Seneca estimate)
            // Eliminates ±50-200 cfs noise from 1% Seneca approximation
            // Correction naturally absorbs Seneca error + ungauged area signal
            // Also makes anomaly checks more consistent (EF model and stage-discharge
            // both predict LF-scale flow, so comparing to actual LF is more correct)
            const actualCFS = lf.q;

            // v36.0: split the RAW residual (what the EMA learns — correction-independent, no
            // feedback loop) from the CORRECTED residual (the headline — what the user is shown).
            // Legacy pending rows written before v36.0 have no rawFinalCFS/rawFinalStage; the ??
            // fallback treats their (corrected) predictedCFS as the raw value (no NaN).
            const rawCFS = pred.data.rawFinalCFS ?? pred.data.predictedCFS;
            const correctedCFS = pred.data.predictedCFS;

            const errorCFS = rawCFS - actualCFS;                               // LEARNING target (raw)
            const errorPercentRaw = (errorCFS / actualCFS) * 100;             // shadow leaderboard (raw)
            const errorPercentCorrected = ((correctedCFS - actualCFS) / actualCFS) * 100;  // HEADLINE (corrected)
            const flowBin = pred.data.flowBin;
            const flowState = pred.data.flowState || 'steady';

            // Stage error for rating-curve learning — on the RAW stage (same raw basis as errorCFS)
            const predictedStage = pred.data.rawFinalStage ?? pred.data.predictedStage;
            const actualStage = lf.h;  // LF gauge stage at validation time
            // v37.18 (TODO #29): finiteness checks, not truthiness — a legitimate 0.00 ft reading is a
            // real measurement, not a missing one. Unreachable at Little Falls (stage never approaches
            // 0) but it was the wrong predicate, and the v37.17 stageSkipped counter would have
            // silently absorbed it as "no stage pair". `Number.isFinite` rather than `!= null` is
            // DEFENCE IN DEPTH, not a claim about a live NaN path — two successive reviews found the
            // reachability argument wrong in both directions, so it is retired rather than restated:
            // `lf.h` is assigned only inside `if (val > 0 && val < 9999999)`, and `rawFinalStage`
            // round-trips through Supabase jsonb where NaN serialises to null. Neither operand can
            // deliver NaN here today. The stricter predicate costs nothing and keeps a NaN out of
            // `sumAbsStageErrorClean`, which is a cumulative sum and could not be repaired in place.
            const errorStage = (Number.isFinite(predictedStage) && Number.isFinite(actualStage))
                ? Math.round((predictedStage - actualStage) * 100) / 100
                : null;

            // Log stage error for rating curve analysis
            if (errorStage !== null) {
                console.log(`📊 Stage validation: predicted=${predictedStage}ft, actual=${actualStage}ft, error=${errorStage > 0 ? '+' : ''}${errorStage}ft @ ${Math.round(actualCFS)}cfs (${flowBin}, ${flowState})`);
            }

            // ============================================
            // TWO-TIER ANOMALY DETECTION (v33.0)
            // Hard flags: physical data corruption → skip learning AND accuracy
            // Soft flags: model disagreement → INCLUDE in learning (with EMA clamp) AND accuracy
            // v39.0: statistical outliers (Check 5) are soft too — hard = Checks 2 and 3 only
            // USGS ice flags are separate (upstream) — anomaly detection only runs on clean data
            // ============================================
            let hardScore = 0;
            let softScore = 0;
            const anomalyFlags = [];
            // Note: actualStage already declared above for stage error calculation

            // Check 1: EF cross-check → SOFT (model disagreement, not data corruption)
            // Use same cold/warm model selection as production to avoid false flags in winter
            const currentEfStage = ef?.h;
            let efEstimateNow = null;
            if (currentEfStage && currentEfStage >= EF_MODEL.minStage && currentEfStage <= EF_MODEL.maxStage) {
                const useColdEF = waterTempC !== null && waterTempC !== undefined && waterTempC <= EF_MODEL.coldMaxTemp;
                const efCoef = useColdEF ? EF_MODEL.coldCoef : EF_MODEL.coef;
                const efExp  = useColdEF ? EF_MODEL.coldExp  : EF_MODEL.exp;
                efEstimateNow = efCoef * Math.pow(currentEfStage, efExp);
                if (useColdEF) console.log(`🌡️ EF cross-check using cold-water model (${waterTempC.toFixed(1)}°C)`);
            }
            if (efEstimateNow && actualCFS) {
                const efDiscrepancy = (efEstimateNow - actualCFS) / actualCFS;
                if (efDiscrepancy > 0.25) {
                    softScore += 2;
                    anomalyFlags.push(`EF_DISCREPANCY:${(efDiscrepancy * 100).toFixed(0)}%,EF_est=${Math.round(efEstimateNow)},LF=${Math.round(actualCFS)}`);
                }
            }

            // Check 2: Stage-discharge inconsistency → HARD (LF data corrupted)
            if (actualStage && actualCFS) {
                const expectedFlowFromStage = estimateLFFlowFromStage(actualStage);
                if (expectedFlowFromStage > 0) {
                    const stageDiscrepancy = (expectedFlowFromStage - actualCFS) / actualCFS;
                    if (stageDiscrepancy > 0.35) {
                        hardScore += 2;
                        anomalyFlags.push(`STAGE_DISCHARGE:expected=${Math.round(expectedFlowFromStage)},actual=${Math.round(actualCFS)},disc=${(stageDiscrepancy*100).toFixed(0)}%`);
                    }
                }
            }

            // Check 3: Low flow + high stage → HARD (classic ice signature — only when ice is
            // physically plausible (v37.21)). Thresholds unchanged; see isIcePlausible.
            const ice = isIcePlausible(waterTempC, now.getTime());
            if (actualCFS < 1500 && actualStage > 2.45 && ice.plausible) {
                hardScore += 2;
                const tempTag = ice.basis === 'temp' ? `T=${waterTempC.toFixed(1)}C` : 'T=unknown(month)';
                anomalyFlags.push(`LOW_FLOW_HIGH_STAGE:${Math.round(actualCFS)}cfs@${actualStage}ft,${tempTag}`);
            }

            // Check 4: Large prediction error → SOFT (model error, not data corruption)
            // Uses the RAW error — this gates the raw learning path (clamp/skip).
            if (Math.abs(errorPercentRaw) > 50) {
                softScore += 1;
                anomalyFlags.push(`LARGE_ERROR:${errorPercentRaw.toFixed(0)}%`);
            }

            // Idempotency claim (C12): delete this prediction row BEFORE persisting any
            // learning, and proceed only if we actually removed it. If 0 rows come back,
            // a concurrent run already claimed it — skip to avoid double-counting the same
            // observation into the EMA. A crash after the claim but before the bin write
            // loses one observation (noise), far better than a double-counted EMA (bias).
            const { data: claimed, error: claimErr } = await client.from('potomac_observations')
                .delete()
                .eq('id', pred.id)
                .select('id');
            if (claimErr) {
                console.error(`❌ Prediction CLAIM failed for ${pred.id}:`, claimErr.message, claimErr.code, claimErr.details);
                await logValidationFate(client, logCtx, 'claim_failed', pred, Date.now(), () => ({
                    delayMin: delayMinutes, claimErr: logMsg(claimErr.message || claimErr.code || '', 120)
                }));
                continue;
            }
            if (!claimed || claimed.length === 0) {
                console.log(`↩️ Prediction ${pred.id} already claimed by another run — skipping`);
                await logValidationFate(client, logCtx, 'claim_lost', pred, Date.now(), () => ({ delayMin: delayMinutes }));
                continue;
            }

            // v39.2 (A3, FM-1): write-only marker. If anything below throws, the handler's catch queues a
            // 'claimed_then_threw' fate for this row. Never read by learning.
            if (logCtx) logCtx.inflight = { pred, delayMin: delayMinutes };

            // Update correction bin
            const binKey = `${flowBin}_${flowState}`;
            // v37.20 (TODO #30): the error was discarded here, and `.single()` also errors with
            // PGRST116 when the row simply does not exist yet — so a transient read failure was
            // indistinguishable from "new bin". That was not one bug but three, compounding:
            //   1. `binData.count` falls back to 0, so **Check 5 below is skipped entirely**
            //      (it needs count >= 10) — the statistical-outlier check cannot run.
            //   2. `updateCorrectionBin`'s +/-2 sigma soft clamp also needs a pre-count >= 10, so the
            //      unvetted observation enters learning unclamped.
            //   3. The upsert then writes `count: 1` over a bin holding n=71, destroying the
            //      learned correction — while `binWriteSuccesses` INCREMENTS, because the write
            //      itself succeeded. Nothing anywhere recorded it.
            // Unlike the stage bins this one feeds the ESTIMATE: the next estimate in that bin
            // applies a correction derived from one observation, blended at weight 1/5 toward the
            // hierarchical fallback, so the visible jump is hundreds of cfs.
            // A read failure therefore means the observation could not be VETTED or CLAMPED, not merely
            // that a write is unavailable — so it is excluded from learning AND from accuracy, the same
            // principle v32.3 and v37.19 applied to observations that fail screening. Losing one
            // observation is strictly cheaper than corrupting a bin or publishing an unscreened one.
            // (v39.0: Check 5 no longer drops observations, so "Check 5 could not run" alone would not
            // imply exclusion from accuracy; the exclusion is kept as an owner default — see TODO.)
            const { data: existingBin, error: binReadErr } = await client
                .from('potomac_observations')
                .select('data')
                .eq('observation_type', 'gf_correction_bin')
                .eq('gauge_id', binKey)
                .single();
            const binReadFailed = !!(binReadErr && binReadErr.code !== 'PGRST116');
            if (binReadFailed) {
                console.error(`❌ Bin READ failed for ${binKey}:`, binReadErr.message, binReadErr.code,
                    '— skipping learning AND accuracy for this validation (observation could not be vetted)');
            }

            const binData = existingBin?.data || {
                count: 0, sumError: 0, sumErrorSq: 0, meanError: 0, emaMeanError: 0
            };

            // Check 5: Statistical outlier → SOFT (v39.0; was HARD from v33.0 to v37.x). A z > 3
            // observation is learned through updateCorrectionBin's pre-observation ±2σ clamp and counted
            // in accuracy; hard flags now mean physical data corruption only (Checks 2 and 3). Called on
            // the bin BEFORE updateCorrectionBin mutates it, with the same centre/σ definitions.
            // GF_EMA_ALPHA imported from shared/model.js (= 0.3); used below for EMA updates
            const { zScore, isOutlier } = classifyOutlier(binData, errorCFS);
            if (isOutlier) {
                softScore += 2;
                // 'OUTLIER:' is deliberately neutral; 'STATISTICAL_OUTLIER:' in historical rows means
                // hard, lifetime-mean-centred, pre-v39.0.
                anomalyFlags.push(`OUTLIER:z=${zScore.toFixed(1)}`);
            }

            // v33.0: Two-tier flag determination
            const isHardFlagged = hardScore >= 2;
            const isSoftFlagged = !isHardFlagged && softScore >= 2;
            const skipLearning = isHardFlagged;  // Only hard flags skip learning

            if (isHardFlagged) {
                console.log(`🧊 HARD FLAG (score=${hardScore}): ${anomalyFlags.join(', ')}`);
                console.log(`   LF reading: ${Math.round(actualCFS)} cfs — skipping learning + accuracy`);

                // v37.9 (#18): persist the dropped validation for post-hoc analysis. Hard-flagged
                // obs are excluded from BOTH learning and accuracy and otherwise vanish (only an
                // aggregate count + the single last reason survive in gf_metadata). Append-only
                // `validation_failure` row, unique gauge_id (`${Date.now()}_${pred.id}` — pred.id
                // makes it collision-safe even for two flags in the same ms). NON-FATAL: a logging
                // failure must never abort validation/accounting for this or any later pending row
                // (the row is already claim-deleted above; `validated++` and the metadata upsert
                // below still run). Mirrors the shadow-scoring try/catch.
                try {
                    const { error: failErr } = await insertObs(
                        client, 'validation_failure', `${Date.now()}_${pred.id}`,
                        {
                            predictionId: pred.id,
                            predictionCreatedAt: pred.created_at,
                            validatedAt: new Date().toISOString(),
                            predictedCFS: correctedCFS,      // headline (corrected) estimate
                            rawPredictedCFS: rawCFS,         // raw estimate (learning basis)
                            actualCFS,                       // the suspect LF reading that triggered the flag
                            errorCFS,                        // raw − actual
                            errorPercentCorrected,
                            errorPercentRaw,
                            predictedStage,
                            actualStage,
                            errorStage,
                            flowBin,
                            flowState,
                            hardScore,
                            anomalyFlags,                    // reason strings (e.g. LOW_FLOW_HIGH_STAGE:…)
                            // v37.13: prediction-time advisory state — both 2026 divergence misses
                            // were hard-flagged, so this row is where the correlation lives.
                            efDivergence: pred.data.efDivergence ?? null,
                            divergenceActive: pred.data.divergenceActive ?? null,
                            // v37.15: LF-residual advisory state at prediction time.
                            lfResidualActive: pred.data.lfResidualActive ?? null,
                            lfResidualLastErrPct: pred.data.lfResidualLastErrPct ?? null,
                            // v37.21: Check 3 gate provenance (rows before/after are not comparable).
                            waterTempC: Number.isFinite(waterTempC) ? waterTempC : null,
                            // Provenance on EVERY hard-flag row (Check 2 / Check 3 rows; pre-v39.0 also Check 5
                            // rows) — iceBasis does NOT mean Check 3 fired; read anomalyFlags for that.
                            iceBasis: ice.basis,
                            gateVersion: 'v39.0',
                        }
                    );
                    if (failErr) console.error(`❌ validation_failure log FAILED for ${pred.id}:`, failErr.message);
                } catch (logErr) {
                    console.error(`❌ validation_failure log threw (non-fatal) for ${pred.id}:`, logErr?.message || logErr);
                }
            } else if (isSoftFlagged) {
                console.log(`⚠️ SOFT FLAG (score=${softScore}): ${anomalyFlags.join(', ')}`);
                console.log(`   LF reading: ${Math.round(actualCFS)} cfs — included in learning (EMA clamped) + accuracy`);
            }

            // v39.0: a soft-flagged statistical outlier that is actually learned (not hard-flagged, bin
            // read succeeded — a failed read leaves binData empty so isOutlier is already false).
            const isSoftOutlier = isOutlier && !isHardFlagged && !binReadFailed;
            let softOutlierUpdate = null;   // updateCorrectionBin telemetry for the event row

            // Track bin write outcome for health counters (set inside learning block)
            let binWriteFailed = false;
            // v39.2 (A3): audit-log captures. Written by the learning block below, read only by the
            // validation_log row at the end of the iteration. They copy plain numbers and never feed
            // back into learning.
            const binCap = { before: null, after: null };
            const stageCap = { key: null, before: null, after: null };
            let lbCap = null;
            let pairStatus = null;
            // v37.19 (review fix): a failed stage_* upsert used to be console.error'd and nothing else —
            // it incremented no counter, so the "stageObsClean == sum of stage bins" invariant could
            // silently break and the diagnostics panel would never show it. Holding the failing key
            // here does two jobs: it suppresses the clean-series increment (keeping the equality true
            // BY CONSTRUCTION rather than by assertion) and it routes the fault into the same
            // binWriteFailures/lastBinError the CFS bin uses.
            let stageBinWriteFailedKey = null;

            // Update learning: hard flags skip entirely, soft flags use EMA clamping.
            // v37.20: a failed bin read also skips — see the read-error note above. This suppresses
            // the stage bin and the v37.19 clean series too, which is the coherent outcome: an
            // observation that could not be screened does not belong in any learned series.
            if (!isHardFlagged && !binReadFailed) {
                // v36.1: EMA bin update extracted to shared/model.js `updateCorrectionBin` so the
                // cron and the offline CI backtest harness (analysis/) learn through identical code
                // (no drift). v39.0: the soft clamp and the EMA recurrence now use PRE-observation
                // statistics (see updateCorrectionBin); accumulation is unchanged. Hard-flagged obs
                // are filtered above and never reach here.
                binCap.before = binStatsOf(binData);   // A3: copied BEFORE the in-place mutation
                const binUpdate = updateCorrectionBin(binData, errorCFS, isSoftFlagged);
                const { learningError, clamped, maxDelta } = binUpdate;
                if (isSoftOutlier) softOutlierUpdate = binUpdate;
                if (clamped) {
                    console.log(`   EMA clamped: ${Math.round(errorCFS)} → ${Math.round(learningError)} cfs (±2σ_pre = ±${Math.round(maxDelta)})`);
                }

                const { error: binErr } = await client.from('potomac_observations').upsert({
                    observation_type: 'gf_correction_bin',
                    gauge_id: binKey,
                    data: binData
                }, { onConflict: 'observation_type,gauge_id' });
                if (binErr) {
                    console.error(`❌ Bin upsert FAILED for ${binKey}:`, binErr.message, binErr.code, binErr.details);
                    binWriteFailed = true;
                }
                binCap.after = binWriteFailed ? null : { ...binData };   // A3: the bin as written

                // Also update stage error statistics for rating curve analysis
                if (errorStage !== null) {
                    const stageBinKey = `stage_${flowBin}_${flowState}`;
                    // A discarded read error here is not harmless: `.single()` also errors with
                    // PGRST116 when the row simply doesn't exist yet, so ignoring the error makes a
                    // transient read failure indistinguishable from "new bin" — and the `|| {count: 0}`
                    // fallback below would then overwrite a bin of n=69 with n=1, destroying it
                    // silently. Only PGRST116 means "no row"; anything else aborts the write.
                    const { data: existingStageBin, error: stageReadErr } = await client
                        .from('potomac_observations')
                        .select('data')
                        .eq('observation_type', 'gf_correction_bin')
                        .eq('gauge_id', stageBinKey)
                        .single();
                    if (stageReadErr && stageReadErr.code !== 'PGRST116') {
                        console.error(`❌ Stage bin READ failed for ${stageBinKey}:`, stageReadErr.message, stageReadErr.code);
                        stageBinWriteFailedKey = stageBinKey;
                    }

                    const stageBinData = existingStageBin?.data || {
                        count: 0, sumError: 0, sumErrorSq: 0, meanError: 0, emaMeanError: 0
                    };

                    // v39.0: pre-observation snapshot for the clamp and the EMA recurrence (see below).
                    const stagePre = {
                        count: stageBinData.count,
                        center: stageBinData.emaMeanError ?? stageBinData.meanError,
                        sd: stageBinData.count > 0
                            ? Math.sqrt(Math.max(0, (stageBinData.sumErrorSq / stageBinData.count) - (stageBinData.meanError * stageBinData.meanError)))
                            : null
                    };

                    stageCap.key = stageBinKey;                     // A3
                    stageCap.before = binStatsOf(stageBinData);     // A3: before the increment below

                    stageBinData.count += 1;
                    stageBinData.sumError += errorStage;
                    stageBinData.sumErrorSq += errorStage * errorStage;
                    stageBinData.meanError = stageBinData.sumError / stageBinData.count;

                    // EMA with soft-flag clamp (mirrors the flow-bin rule in updateCorrectionBin).
                    // v39.0: σ and the centre come from the PRE-observation stats, the gate is the PRE
                    // count >= 10, σ_pre must be finite and > 0, and the EMA recurrence runs from the
                    // pre-state centre with `??` (an EMA of exactly 0 is honoured). The lifetime sums
                    // above already took the raw value, so the pre-stats are captured before them.
                    let stageLearningError = errorStage;
                    if (isSoftFlagged && stagePre.count >= 10 && Number.isFinite(stagePre.sd) && stagePre.sd > 0 && Number.isFinite(stagePre.center)) {
                        const stageMaxDelta = 2 * stagePre.sd;
                        stageLearningError = Math.max(stagePre.center - stageMaxDelta,
                                             Math.min(stagePre.center + stageMaxDelta, errorStage));
                        if (stageLearningError !== errorStage) {
                            console.log(`   Stage EMA clamped: ${errorStage.toFixed(3)} → ${stageLearningError.toFixed(3)} ft (±2σ_pre = ±${stageMaxDelta.toFixed(3)})`);
                        }
                    }

                    // Documented deviation from FINAL SPEC section 1.4 (defensive; not reachable with bins as
                    // stored today): a non-finite pre-state centre seeds the EMA with the learning error
                    // instead of producing NaN.
                    if (stagePre.count === 0 || !Number.isFinite(stagePre.center)) {
                        stageBinData.emaMeanError = stageLearningError;
                    } else {
                        stageBinData.emaMeanError = GF_EMA_ALPHA * stageLearningError + (1 - GF_EMA_ALPHA) * stagePre.center;
                    }

                    const stageVariance = (stageBinData.sumErrorSq / stageBinData.count) - (stageBinData.meanError * stageBinData.meanError);
                    stageBinData.stdDev = Math.round(Math.sqrt(Math.max(0, stageVariance)) * 1000) / 1000;

                    const { error: stageBinErr } = stageBinWriteFailedKey ? { error: null } : await client.from('potomac_observations').upsert({
                        observation_type: 'gf_correction_bin',
                        gauge_id: stageBinKey,
                        data: stageBinData
                    }, { onConflict: 'observation_type,gauge_id' });
                    if (stageBinErr) {
                        console.error(`❌ Stage bin upsert FAILED for ${stageBinKey}:`, stageBinErr.message, stageBinErr.code, stageBinErr.details);
                        stageBinWriteFailedKey = stageBinKey;
                    }
                    stageCap.after = stageBinWriteFailedKey ? null : { ...stageBinData };   // A3: the stage bin as written

                    console.log(`📈 Stage bin ${stageBinKey}: n=${stageBinData.count}, mean=${stageBinData.meanError.toFixed(3)}ft, stdDev=${stageBinData.stdDev}ft`);
                }
            }

            // v39.0: append-only `soft_outlier_event` row for every learned statistical outlier, so the
            // production behaviour of the always-soft rule can be inspected (the bin only keeps the
            // clamped EMA). Its OWN observation_type — never `validation_failure`, whose row count equals
            // hardFlaggedValidations and which the client draws as a hollow ring. NON-FATAL, like the
            // failure log: the prediction row is already claimed and the metadata below must still run.
            if (softOutlierUpdate) {
                try {
                    const { error: evErr } = await insertObs(
                        client, 'soft_outlier_event', `${Date.now()}_${pred.id}`,
                        {
                            validatedAt: new Date().toISOString(),
                            predictionId: pred.id,
                            flowBin,
                            flowState,
                            actualCFS,
                            predictedCFS: correctedCFS,
                            rawPredictedCFS: rawCFS,
                            errorCFS,
                            errorPercentRaw,
                            errorPercentCorrected,
                            zScore,
                            center: softOutlierUpdate.center,
                            sdPre: softOutlierUpdate.sdPre,
                            learningError: softOutlierUpdate.learningError,
                            clamped: softOutlierUpdate.clamped,
                            emaBefore: softOutlierUpdate.emaBefore,
                            emaAfter: softOutlierUpdate.emaAfter,
                            binCountAfter: binData.count,
                            binWriteFailed,
                            anomalyFlags,
                            waterTempC: Number.isFinite(waterTempC) ? waterTempC : null,
                            gateVersion: 'v39.0',
                        }
                    );
                    if (evErr) console.error(`❌ soft_outlier_event log FAILED for ${pred.id}:`, evErr.message);
                } catch (evLogErr) {
                    console.error(`❌ soft_outlier_event log threw (non-fatal) for ${pred.id}:`, evLogErr?.message || evLogErr);
                }
            }

            // Update EF correlation if we have EF stage
            const efStage = pred.data.efStage;
            if (efStage && actualCFS) {
                const { data: efCorr } = await client
                    .from('potomac_observations')
                    .select('data')
                    .eq('observation_type', 'ef_gf_correlation')
                    .eq('gauge_id', 'system')
                    .single();

                const corrData = efCorr?.data || {
                    points: [],
                    count: 0,
                    sumStage: 0,
                    sumCFS: 0,
                    sumStageCFS: 0,
                    sumStageSq: 0
                };

                corrData.points.push({ stage: efStage, cfs: actualCFS, timestamp: new Date().toISOString() });
                if (corrData.points.length > 200) {
                    // Re-anchor all cumulative sums to the trimmed 200-point window so regression
                    // reflects current conditions, not an ever-growing historical average.
                    corrData.points = corrData.points.slice(-200);
                    corrData.count    = corrData.points.length;
                    corrData.sumStage = corrData.points.reduce((s, p) => s + p.stage, 0);
                    corrData.sumCFS   = corrData.points.reduce((s, p) => s + p.cfs, 0);
                    corrData.sumStageCFS = corrData.points.reduce((s, p) => s + p.stage * p.cfs, 0);
                    corrData.sumStageSq  = corrData.points.reduce((s, p) => s + p.stage * p.stage, 0);
                    corrData.sumCFSSq    = corrData.points.reduce((s, p) => s + p.cfs * p.cfs, 0);
                    console.log('📈 EF correlation: re-anchored sums to last 200 observations');
                } else {
                    corrData.count += 1;
                    corrData.sumStage += efStage;
                    corrData.sumCFS += actualCFS;
                    corrData.sumStageCFS += efStage * actualCFS;
                    corrData.sumStageSq += efStage * efStage;
                }

                // Linear regression with R² calculation
                if (corrData.count >= 5) {
                    const n = corrData.count;
                    const meanStage = corrData.sumStage / n;
                    const meanCFS = corrData.sumCFS / n;

                    // Slope and intercept
                    const denominator = n * corrData.sumStageSq - corrData.sumStage * corrData.sumStage;
                    const slope = (n * corrData.sumStageCFS - corrData.sumStage * corrData.sumCFS) / denominator;
                    const intercept = (corrData.sumCFS - slope * corrData.sumStage) / n;
                    corrData.slope = slope;
                    corrData.intercept = intercept;

                    // R² calculation (coefficient of determination)
                    // sumCFSSq initialized excluding the just-pushed current obs (slice(0,-1))
                    // to avoid double-counting — it is added separately on the next line.
                    if (!corrData.sumCFSSq) {
                        corrData.sumCFSSq = corrData.points
                            .slice(0, -1)  // exclude current obs (already pushed above)
                            .reduce((sum, p) => sum + p.cfs * p.cfs, 0);
                    }
                    corrData.sumCFSSq += actualCFS * actualCFS;

                    // R² = 1 - (SS_res / SS_tot)
                    // For simple linear regression: R² = r² where r is Pearson correlation
                    const ssTotal = corrData.sumCFSSq - (corrData.sumCFS * corrData.sumCFS) / n;
                    const ssReg = slope * slope * (corrData.sumStageSq - (corrData.sumStage * corrData.sumStage) / n);
                    corrData.rSquared = ssTotal > 0 ? Math.round((ssReg / ssTotal) * 1000) / 1000 : 0;
                }

                const { error: efCorrErr } = await client.from('potomac_observations').upsert({
                    observation_type: 'ef_gf_correlation',
                    gauge_id: 'system',
                    data: corrData
                }, { onConflict: 'observation_type,gauge_id' });
                if (efCorrErr) {
                    console.error(`❌ EF correlation upsert FAILED:`, efCorrErr.message, efCorrErr.code, efCorrErr.details);
                }

                console.log(`🔗 EF correlation: n=${corrData.count}, slope=${corrData.slope?.toFixed(0)}, R²=${corrData.rSquared || 'N/A'}`);
            }

            // (The prediction row was already claimed/deleted above, before learning —
            // see the idempotency claim. No second delete needed.)

            // Update metadata
            const { data: meta } = await client
                .from('potomac_observations')
                .select('data')
                .eq('observation_type', 'gf_metadata')
                .eq('gauge_id', 'system')
                .single();

            const metaData = meta?.data || { totalValidations: 0, totalPredictions: 0, sumAbsErrorPercent: 0 };

            // v33.0 one-time migration: reset accuracy counters for two-tier system
            if (metaData.hardFlaggedValidations === undefined) {
                console.log(`🔄 v33.0 migration: initializing two-tier flagging counters`);
                metaData.hardFlaggedValidations = metaData.flaggedValidations || 0;
                metaData.softFlaggedValidations = 0;
                metaData.validValidations = 0;
                metaData.sumAbsErrorPercent = 0;
                metaData.avgErrorPercent = null;
            }

            metaData.totalValidations += 1;
            metaData.lastValidation = new Date().toISOString();

            // v33.0: Two-tier anomaly tracking
            if (isHardFlagged) {
                metaData.hardFlaggedValidations = (metaData.hardFlaggedValidations || 0) + 1;
                metaData.flaggedValidations = (metaData.flaggedValidations || 0) + 1;  // backward compat
                metaData.lastFlagged = new Date().toISOString();
                metaData.lastFlaggedReason = anomalyFlags.join(', ');
            } else if (binReadFailed) {
                // v37.20: NOT an anomaly — the model may well have been right. The observation could not
                // be vetted or clamped (v39.0: Check 5 is now soft, so its absence alone no longer implies
                // exclusion — this exclusion is an owner default, see TODO), so admitting it to a published
                // average would repeat the v32.3 / v37.19 defect of averaging over unscreened observations. Counted separately
                // so a read-outage is never mistaken for a run of model failures.
                metaData.binReadFailures = (metaData.binReadFailures || 0) + 1;
                metaData.lastBinError = `${binKey}: read failed (learning + accuracy skipped)`;
                metaData.lastBinErrorAt = new Date().toISOString();
            } else {
                // Both validated AND soft-flagged contribute to accuracy
                if (isSoftFlagged) {
                    metaData.softFlaggedValidations = (metaData.softFlaggedValidations || 0) + 1;
                }
                // v39.0: separates statistical outliers from EF_DISCREPANCY inside softFlaggedValidations
                if (isSoftOutlier) {
                    metaData.softOutlierValidations = (metaData.softOutlierValidations || 0) + 1;
                    metaData.lastSoftOutlier = new Date().toISOString();
                    metaData.lastSoftOutlierReason = anomalyFlags.join(', ');
                }
                metaData.validValidations = (metaData.validValidations || 0) + 1;
                // Headline accuracy scores the CORRECTED model (what the user sees), prequentially.
                metaData.sumAbsErrorPercent = (metaData.sumAbsErrorPercent || 0) + Math.abs(errorPercentCorrected);
            }

            // Compute accuracy from valid (non-hard-flagged) observations only
            const validCount = metaData.validValidations || 0;
            metaData.avgErrorPercent = validCount > 0 ? metaData.sumAbsErrorPercent / validCount : null;

            // Track stage error in metadata
            //
            // v37.19 (TODO #27): `sumAbsStageError`/`avgStageError` used to accumulate HERE, outside
            // the `!isHardFlagged` gate — while the stage_* bin write sits inside it. So the headline
            // stage error averaged over the hard-flagged (physically implausible) observations that
            // the learner itself rejects: live at the time of the fix, n=313 in the metadata vs 295
            // in the bins, i.e. 18 outliers inflating a published number. This is the same defect
            // v32.3 fixed for `avgErrorPercent`; it was simply never applied to the stage series.
            //
            // The legacy fields are FROZEN, not reset and not deleted — `sumAbsStageError` is a
            // cumulative sum, not an EMA, so the contamination never washes out in place. Freezing
            // rather than zeroing follows the v37.16 precedent for the retired NWS counters: the
            // number stays available as an audit trail and nothing silently rewrites history.
            //
            // CORRECTION (adversarial review, 2026-09-02): the first draft of this comment claimed the
            // clean history was UNRECOVERABLE because the bins store signed `sumError`, not sum|error|.
            // That was false. `validation_failure` rows are append-only with no retention and each
            // carries `errorStage` (v37.9), so the contaminated history CAN be repaired exactly:
            //   clean_n   = stageValidations - hardFlaggedValidations = 313 - 18 = 295
            //   clean_sum = sumAbsStageError - SUM|errorStage over those rows| = 26.21 - 2.18 = 24.03
            //   clean_avg = 0.0815 ft   (vs the published 0.0837 — a 2.8% overstatement)
            // 295 independently equals the measured sum of the stage_* bins, which corroborates it.
            // The clean series still starts at n=0 here: backfilling means WRITING to production
            // metadata, which is the user's call and is deliberately not done silently in a cron path.
            // One-shot latch, BEFORE stageValidations is incremented. The legacy average is frozen at
            // sum/N for the N observations it actually averaged; `stageValidations` keeps incrementing
            // (correctly — it is a count, and v37.17's live diagnostics derive from it), so pairing the
            // frozen average with the live counter in the UI would advertise a denominator that never
            // produced it. Capture both halves once, together.
            if (metaData.legacyStageObs === undefined && metaData.avgStageError != null) {
                metaData.legacyStageAvg = metaData.avgStageError;
                metaData.legacyStageObs = metaData.stageValidations || 0;
                metaData.legacyStageFrozenAt = new Date().toISOString();
            }

            if (errorStage !== null) {
                // Unchanged semantics: every validation that HAD a usable stage pair, hard-flagged or
                // not. Still written because it is correct as a count (only the average was polluted)
                // and because the v37.17 diagnostics derive the null-stage total from it.
                metaData.stageValidations = (metaData.stageValidations || 0) + 1;

                if (!isHardFlagged && !binReadFailed && !stageBinWriteFailedKey) {
                    // Clean series — gated identically to the stage_* bin write above, and additionally
                    // suppressed when that write failed, so `stageObsClean` equals the sum of the stage
                    // bins BY CONSTRUCTION rather than by assertion. `!binReadFailed` is part of that:
                    // the stage bin write is nested inside the learning block, which v37.20 skips on a
                    // CFS bin read failure, but this counter lives out here in the metadata block — so
                    // without it the counter would advance for a bin write that never happened. Caught
                    // by the v37.20 tests, which is precisely what the invariant is for. If the two ever do diverge the
                    // cause is upstream of both (this metadata upsert failing, or a throw between the
                    // two writes) — NOT a failing bin write, which is now accounted for here.
                    metaData.stageObsClean = (metaData.stageObsClean || 0) + 1;
                    metaData.sumAbsStageErrorClean = (metaData.sumAbsStageErrorClean || 0) + Math.abs(errorStage);
                    metaData.avgStageErrorClean = metaData.sumAbsStageErrorClean / metaData.stageObsClean;
                }
            } else if (!isHardFlagged) {
                // v37.17: a NON-hard-flagged validation with no usable stage pair still updates the CFS
                // correction bin but never reaches the stage_* bin write, which is gated on
                // `errorStage !== null` INSIDE the `!isHardFlagged` block above. That gap was silent:
                // `binWriteFailures` stays 0 because a missing stage is not a write failure, so the
                // stage_* series drifts behind the CFS series with nothing counting the difference.
                //
                // The `!isHardFlagged` guard here is load-bearing. Validations partition four ways:
                //   c1  clean + stage      -> CFS bin AND stage bin written   (stage bins sum to this)
                //   c2  clean + no stage   -> CFS bin only                    <- THIS counter
                //   c3  hard-flag + stage  -> neither bin written, but stageValidations++ (pre-existing)
                //   c4  hard-flag+no stage -> neither bin written
                // Without the guard this would count c2+c4 and no longer mean "learned CFS but not
                // stage". c4 is 0 live today, but a degraded LF gauge (actualStage = lf.h) is exactly
                // the condition that also trips the hard flags (Checks 2/3; the statistical outlier was
                // hard until v39.0), so it is not impossible.
                //
                // NOT backfilled: `totalValidations - stageValidations` = c2+c4, a different (also
                // well-defined) quantity that the UI shows alongside. Both counters live in the same
                // metadata object and are dropped together by the reset actions, so the derived figure
                // is scoped to "since the last metadata reset", not all-time.
                metaData.stageSkipped = (metaData.stageSkipped || 0) + 1;
            }

            // Bin write health counters (visible via API without checking logs).
            // v37.20: `!binReadFailed` keeps the v37.17 reconciliation identity
            // `sum(bin counts) == binWriteSuccesses` exact — a skipped write must not be credited.
            if (!isHardFlagged && !binReadFailed) {
                metaData.binWriteSuccesses = (metaData.binWriteSuccesses || 0) + (binWriteFailed ? 0 : 1);
                metaData.binWriteFailures = (metaData.binWriteFailures || 0) + (binWriteFailed ? 1 : 0);
                // NB `binWriteSuccesses + binWriteFailures` is a count of BIN WRITES, not validations:
                // one validation writes a CFS bin and a stage bin, so a run where the CFS write lands
                // and the stage write fails increments both. `lastBinError` is written CFS-first then
                // stage, so the chronologically later write wins the field named "last".
                if (binWriteFailed) {
                    metaData.lastBinError = `${binKey}: upsert failed`;
                    metaData.lastBinErrorAt = new Date().toISOString();
                }
                if (stageBinWriteFailedKey) {
                    metaData.binWriteFailures = (metaData.binWriteFailures || 0) + 1;
                    metaData.lastBinError = `${stageBinWriteFailedKey}: write failed`;
                    metaData.lastBinErrorAt = new Date().toISOString();
                }
            }

            // Monthly summary (log on 1st of month, or every 100 validations)
            const isFirstOfMonth = new Date().getDate() === 1;
            const isMilestone = metaData.totalValidations % 100 === 0;
            if ((isFirstOfMonth || isMilestone) && metaData.totalValidations > 0) {
                console.log('📅 === MONTHLY/MILESTONE SUMMARY ===');
                console.log(`   Total validations: ${metaData.totalValidations}`);
                console.log(`   Avg CFS error: ${metaData.avgErrorPercent?.toFixed(1)}%`);
                console.log(`   Stage validations: ${metaData.stageValidations || 0} (clean ${metaData.stageObsClean || 0})`);
                console.log(`   Avg stage error: ${metaData.avgStageErrorClean?.toFixed(3) || 'N/A'}ft (clean series, v37.19)`);
                console.log('=====================================');
            }

            const { error: metaErr } = await client.from('potomac_observations').upsert({
                observation_type: 'gf_metadata',
                gauge_id: 'system',
                data: metaData
            }, { onConflict: 'observation_type,gauge_id' });
            if (metaErr) {
                console.error(`❌ Metadata upsert FAILED:`, metaErr.message, metaErr.code, metaErr.details);
            }

            if (!isHardFlagged) {
                // Validation pair records the CORRECTED (displayed) estimate vs actual.
                pairStatus = await storeValidationPair(client, correctedCFS, actualCFS, errorPercentCorrected, flowBin, flowState,
                    {
                        efDivergence: pred.data.efDivergence ?? null,
                        divergenceActive: pred.data.divergenceActive ?? null,
                        lfResidualActive: pred.data.lfResidualActive ?? null,
                        lfResidualLastErrPct: pred.data.lfResidualLastErrPct ?? null
                    }, isSoftOutlier ? zScore : null);
            }

            // Score shadow model predictions (non-blocking — failure must not break validation)
            if (!isHardFlagged && pred.data.shadowModels) {
                try {
                    const { data: existingLB } = await client
                        .from('potomac_observations')
                        .select('data')
                        .eq('observation_type', 'shadow_leaderboard')
                        .eq('gauge_id', 'system')
                        .single();

                    // One-time migration: reset leaderboard for server-side shadow transition
                    let lb = existingLB?.data || null;
                    if (lb && !metaData.shadowServerMigration) {
                        console.log('🏇 Resetting shadow leaderboard for server-side transition');
                        lb = null;
                    }

                    // Shadows are RAW-model variants — score the production row on the RAW error so
                    // the leaderboard comparison stays apples-to-apples (the EMA correction is an
                    // orthogonal post-hoc layer, not part of the horse race).
                    const updatedLB = scoreShadowPredictions(
                        pred.data.shadowModels,
                        actualCFS,
                        errorPercentRaw,
                        lb
                    );

                    if (updatedLB) {
                        if (!metaData.shadowServerMigration) {
                            metaData.shadowServerMigration = new Date().toISOString();
                            // Re-persist metadata (already upserted above, but migration flag is new)
                            await client.from('potomac_observations').upsert({
                                observation_type: 'gf_metadata', gauge_id: 'system', data: metaData
                            }, { onConflict: 'observation_type,gauge_id' });
                        }
                        const { error: lbErr } = await client.from('potomac_observations').upsert({
                            observation_type: 'shadow_leaderboard',
                            gauge_id: 'system',
                            data: updatedLB
                        }, { onConflict: 'observation_type,gauge_id' });
                        if (lbErr) {
                            console.error(`❌ Shadow leaderboard upsert FAILED:`, lbErr.message, lbErr.code, lbErr.details);
                        } else if (logCtx) {
                            try { lbCap = JSON.parse(JSON.stringify(updatedLB)); } catch (_) { lbCap = null; }   // A3: copy; scoreShadowPredictions mutates in place
                        }
                        console.log(`🏇 Shadow leaderboard updated: round ${updatedLB.totalRounds}, winner=${updatedLB.lastWinner}`);
                    }
                } catch (shadowErr) {
                    console.error('Shadow scoring failed (non-fatal):', shadowErr.message);
                }
            }

            console.log(`✅ Validated prediction: corrected=${correctedCFS} (raw=${rawCFS}), actual=${Math.round(actualCFS)}, error=${errorPercentCorrected.toFixed(1)}% (raw ${errorPercentRaw.toFixed(1)}%)`);
            // v39.2 (A3): the validation_log row for this claimed fate. After every learning write, so
            // binAfter / pairStored / lb are known; non-fatal and time-bounded; learning is already done.
            await logValidationFate(client, logCtx,
                isHardFlagged ? 'hard_flagged' : (binReadFailed ? 'bin_read_failed' : 'validated'),
                pred, Date.now(), () => ({
                    delayMin: delayMinutes, actualCFS, lfAtPred: pred.data.lfCFS, corrApplied: pred.data.correctionApplied,
                    errRawCFS: errorCFS, errPctRaw: errorPercentRaw, errPctCorr: errorPercentCorrected,
                    actualT: lf.qTime, actualStageT: lf.hTime,
                    rawStage: predictedStage, predStage: pred.data.predictedStage, actualStage, errStage: errorStage,
                    bin: flowBin, st: flowState,
                    hard: isHardFlagged, soft: isSoftFlagged, hardScore, softScore, flags: anomalyFlags,
                    z: isOutlier ? zScore : null,
                    learned: !isHardFlagged && !binReadFailed, binReadFailed, binWriteFailed, stageBinWriteFailedKey,
                    accuracyCounted: !isHardFlagged && !binReadFailed,
                    binBefore: binCap.before, binAfter: binCap.after,
                    stage: { key: stageCap.key, before: stageCap.before, after: stageCap.after },
                    lb: lbCap,
                    ceilBound: pred.data.ceilingApplied ?? null,
                    efDiv: pred.data.efDivergence ?? null, divActive: pred.data.divergenceActive ?? null,
                    lfResActive: pred.data.lfResidualActive ?? null, lfResErr: pred.data.lfResidualLastErrPct ?? null,
                    tC: waterTempC,
                    pairStored: isHardFlagged ? null : pairStatus
                }));
            if (logCtx) logCtx.inflight = null;   // A3: the fate row above covers this pending row
            pairs.push({ at: Date.now(), errPct: errorPercentCorrected, hardFlagged: isHardFlagged });
            validated++;
        }
    }

    if (cleaned > 0) {
        console.log(`🧹 Cleaned ${cleaned} stale predictions`);
    }

    return { validated, cleaned, pairs };
}

/**
 * Stores a new pending GF prediction, but only if no existing pending row is still within its validation window (replaces a missed-window/invalid-date row first, per isExistingPredictionReplaceable). Increments totalPredictions on success.
 * @param {Object} client - Supabase client.
 * @param {Object} prediction - Prediction record (as returned by makeGFPrediction) to insert under gauge_id 'pending'.
 * @param {{budget: LogBudget}|null} [logCtx=null] - v39.2 (A3): when set, replacing a missed-window row writes a `validation_log` row (`replaced_missed_window`). Null writes nothing.
 * @returns {Promise<'stored'|'skipped_in_window'|'replaced'|'insert_failed'>} v39.2 (A3): the slot outcome, for the audit log only. Existing callers ignore it.
 */
// Store new prediction
async function storePrediction(client, prediction, logCtx = null) {
    // Check if there's an existing pending prediction still within its validation window.
    // If so, skip storing a new one — overwriting it would prevent it from ever being validated.
    // NOTE: this read is intentionally NOT swapped to getObs(). The original branches on
    // ROW existence (`if (existing)`), then passes the PAYLOAD (`existing.data`) to
    // isExistingPredictionReplaceable. getObs() collapses both into the payload, which would
    // skip the replace-and-reinsert path for a (pathological) pending row whose `data` column
    // is null — a behavior change. Kept raw to preserve row-vs-payload distinction exactly.
    const { data: existing } = await client.from('potomac_observations')
        .select('data')
        .eq('observation_type', 'gf_prediction')
        .eq('gauge_id', 'pending')
        .single();
    let replacedExisting = false;

    if (existing) {
        // Replace the existing pending row only if it has missed its validation window,
        // or has a missing/unparseable due date that could never validate (C12 — an
        // Invalid Date is truthy, so the old guard left bad-date rows un-replaceable).
        if (!isExistingPredictionReplaceable(existing.data, Date.now())) {
            console.log(`⏳ Skipping new prediction — existing pending still in window (due: ${existing.data?.validationDue})`);
            return 'skipped_in_window';
        }

        console.log(`🗑️ Removing missed-window/invalid prediction (due: ${existing.data?.validationDue})`);
        await deleteObs(client, 'gf_prediction', { gaugeId: 'pending' });
        replacedExisting = true;
    }

    const { error: insertErr } = await insertObs(client, 'gf_prediction', 'pending', prediction);

    // v39.2 (A3): the replaced row left the slot without ever being scored. Record it AFTER the new
    // insert attempt so the log write cannot widen the window in which the slot is empty.
    if (replacedExisting) {
        await logValidationFate(client, logCtx, 'replaced_missed_window',
            { id: null, created_at: null, data: existing.data || {} }, Date.now(), () => ({}));
    }

    if (insertErr) {
        console.error(`❌ Prediction INSERT FAILED:`, insertErr.message, insertErr.code, insertErr.details);
        return 'insert_failed'; // Don't increment metadata for a prediction that wasn't stored
    }

    // Increment prediction count (health tracking moved to updateRunHealth)
    const metaData = await getObs(client, 'gf_metadata', 'system') || { totalValidations: 0, totalPredictions: 0 };
    metaData.totalPredictions += 1;

    const { error: predMetaErr } = await upsertObs(client, 'gf_metadata', 'system', metaData);
    if (predMetaErr) {
        console.error(`❌ Prediction metadata upsert FAILED:`, predMetaErr.message, predMetaErr.code, predMetaErr.details);
    }

    console.log(`Stored prediction: ${prediction.predictedCFS} cfs, validation due: ${prediction.validationDue}`);
    return replacedExisting ? 'replaced' : 'stored';
}

/**
 * Pure: given hours since the last run and prior counters, computes updated run-health counters under the hourly cron cadence (the current run is not a miss, hence cycles − 1).
 * @param {number} gapHours - Hours elapsed since the last recorded run.
 * @param {Object} [prev={}] - Prior counters ({missedRuns, consecutiveRuns}).
 * @returns {{missedRuns: number, consecutiveRuns: number, missedThisGap: number}} Updated total missed runs, consecutive-run streak (reset to 1 when a gap > 1 cycle), and misses attributed to this gap.
 */
// Update function execution health — fires every run regardless of prediction outcome.
// Pure: given hours since the last run and the prior counters, return updated run-health
// counters. The cron cadence is hourly (netlify.toml: "0 */1 * * *"), so round(gapHours)
// approximates the number of hourly cycles elapsed; the current run itself is not a miss,
// hence the −1. round() (vs floor()) tolerates scheduler jitter symmetrically and avoids
// undercounting on large fractional gaps. Extracted + exported (_test) so the arithmetic is
// unit-tested without DB/network.
function computeRunHealth(gapHours, prev = {}) {
    const cycles = Math.round(gapHours);
    const missedThisGap = Math.max(0, cycles - 1);
    return {
        missedRuns: (prev.missedRuns || 0) + missedThisGap,
        consecutiveRuns: cycles <= 1 ? (prev.consecutiveRuns || 0) + 1 : 1,
        missedThisGap,
    };
}

/**
 * Updates persisted run-health metadata every run (independent of prediction outcome): computes the gap since lastPrediction, applies computeRunHealth, and upserts missedRuns/consecutiveRuns/lastPrediction.
 * @param {Object} client - Supabase client.
 * @returns {Promise<void>}
 */
// Separated from storePrediction so skipped-prediction runs are still tracked correctly.
async function updateRunHealth(client) {
    const metaData = await getObs(client, 'gf_metadata', 'system') || { totalValidations: 0, totalPredictions: 0 };
    const now = new Date();
    const lastRun = metaData.lastPrediction ? new Date(metaData.lastPrediction) : null;
    const gapHours = lastRun ? (now - lastRun) / (60 * 60 * 1000) : 0;

    // Update run-health counters under the hourly cadence (see computeRunHealth).
    const health = computeRunHealth(gapHours, metaData);
    if (health.missedThisGap > 0) {
        console.log(`⚠️ Gap detected: ${gapHours.toFixed(1)}h since last run (~${health.missedThisGap} missed cycles)`);
    }
    metaData.missedRuns = health.missedRuns;
    metaData.consecutiveRuns = health.consecutiveRuns;
    metaData.lastPrediction = now.toISOString();

    const { error } = await upsertObs(client, 'gf_metadata', 'system', metaData);
    if (error) {
        console.error(`❌ Health metadata upsert FAILED:`, error.message, error.code, error.details);
    }

    console.log(`📊 Health: ${metaData.consecutiveRuns} consecutive runs, ${metaData.missedRuns || 0} total missed`);
}

/**
 * Validates due pending 48h forecast predictions against actual LF. A row is due at `targetTime + GF→LF travel` when it carries the travel offset (`travelApplied`, the NWS-LF path) and at `targetTime` when it does not (the PoR/extrapolation fallbacks) — v37.16; before that every row was scored at `targetTime`, ignoring the travel term. Rows are processed in ripeness order; a row with an unparseable `targetTime` is deleted rather than scored; rows older than `FORECAST_STALE_MAX_AGE_HRS` (90h) are swept. For each due row it updates per-horizon forecast metadata scoring the model plus the persistence baseline (the two NWS baselines were retired in v37.16 — on the model's own clock they are the model plus a constant; their existing counters remain untouched as an audit trail), claims each due row first (v39.25: deletes it with `claimObsById` and scores it only if that delete removed it); a failed claim, metadata read or metadata upsert is not counted.
 * @param {Object} client - Supabase client.
 * @param {{data: Object, gauges: Object}} usgsData - Parsed USGS data/gauge map; requires LF discharge within [500, 500000] cfs to validate a row.
 * @returns {Promise<{validated: number, cleaned: number}>} Counts of forecast predictions validated and stale rows cleaned.
 */
// Validate pending 48h forecast predictions
async function validateForecastPredictions(client, usgsData) {
    const { data, gauges } = usgsData;
    const lf = data[gauges.lf];
    const now = new Date();
    let validated = 0;
    let cleaned = 0;

    if (!lf?.q) {
        console.log('No LF data for forecast validation');
        return { validated: 0, cleaned: 0 };
    }

    // v37.16: GF→LF travel for the validation clock. A forecast for wall-clock T predicts flow at
    // GREAT FALLS at T; that water reaches Little Falls only at T + travel, so it must be scored
    // against LF then — the behavior CLAUDE.md and tech-appendix §8.6 already document. Recomputed
    // here from current LF flow rather than persisting the client's value: that keeps the public
    // unauthenticated write path free of a numeric field an attacker could use to defer or deny
    // validation, and needs no migration for rows already in flight. The tradeoff, stated honestly:
    // the value was BUILT with the client's travel (from the GF estimate at creation) and is SCORED
    // with the server's (from LF flow at validation). Under near-stationary flow those agree well
    // inside the cron's own hourly quantization, but across a flood recession over a +48h row's
    // life they can differ by hours. Validation-time flow is the more physical choice for the
    // parcel actually arriving, so the direction is right — but it is an approximation, not an
    // identity. NB the server's getFlowMultiplier returns a BARE SCALAR (no .mult) — see shared/model.js.
    const forecastTravelHrs = getGFtoLFTravelTime(getFlowMultiplier(lf.q));

    // Get pending forecast predictions. Cap raised 100 → 300: the 2h client-side posting throttle
    // lives in memory only (src/state/store.js), so it resets on every page load and depth scales
    // with visitor count rather than a fixed cadence — and deferring validation by one travel time
    // lengthens every row's life.
    const { data: pending, error } = await getObsRows(client, 'gf_forecast_pending', {
        columns: 'id, gauge_id, data, created_at',
        orderBy: 'created_at',
        ascending: true,
        limit: 300
    });

    if (error) {
        console.error('Error loading pending forecasts:', error);
        return { validated: 0, cleaned: 0 };
    }

    if (!pending || pending.length === 0) {
        return { validated: 0, cleaned: 0 };
    }

    console.log(`📈 Found ${pending.length} pending forecast predictions`);

    // Process in ripeness order rather than insertion order. Be precise about what this does and
    // does not buy: the sort runs AFTER the fetch, so it cannot change WHICH rows arrive — the
    // starvation guard is the cap raise above, not this. The loop below has no break and no
    // per-tick budget, so every fetched row is examined regardless of order. What the sort buys is
    // resilience if this function throws or times out part-way (it is wrapped non-fatally by the
    // caller): the rows already processed are then the ones that were actually due, not an
    // arbitrary prefix by age. Sorted here rather than in the query so it does not depend on
    // JSON-path ordering in the DB layer, where a malformed clause would error the whole read and
    // silently halt all forecast validation.
    // Unparseable targetTime sorts last and is cleaned by the validity guard in the loop.
    const byRipeness = [...pending].sort((a, b) => {
        const ta = Date.parse(a.data?.targetTime);
        const tb = Date.parse(b.data?.targetTime);
        return (isNaN(ta) ? Infinity : ta) - (isNaN(tb) ? Infinity : tb);
    });

    for (const pred of byRipeness) {
        const targetTime = new Date(pred.data.targetTime);
        const horizonNum = pred.data.horizon;  // e.g., 6, 12, 24, 48
        const horizonKey = `+${horizonNum}h`;  // e.g., '+6h' for metadata lookup
        const createdAt = new Date(pred.created_at);

        // An unparseable targetTime makes every downstream comparison NaN — and `now < NaN` is
        // false, so such a row would validate immediately against whatever LF happens to be.
        // It can never validate meaningfully, so clean it now rather than let it score garbage,
        // mirroring the nowcast's invalid-validationDue handling (C12). The write path already
        // rejects these (C13a), so this only reaches corrupt or legacy rows.
        if (isNaN(targetTime.getTime())) {
            console.log(`🧹 Cleaning forecast prediction with invalid targetTime: ${pred.id}`);
            const { error: badTimeDelErr } = await deleteObsById(client, pred.id);
            if (badTimeDelErr) {
                console.error('❌ Invalid-targetTime forecast delete FAILED:', badTimeDelErr.message, badTimeDelErr.code, badTimeDelErr.details);
            } else {
                cleaned++;
            }
            continue;
        }

        // Ripeness. Rows whose value carries the GF→LF offset (the NWS-LF path) are scored one
        // travel time after targetTime; rows from the PoR/extrapolation fallbacks carry no offset
        // and must NOT be deferred — deferring them would newly mis-score a path that was never
        // wrong. Absent flag ⇒ false ⇒ pre-v37.16 behavior for legacy rows.
        const travelOffsetHrs = pred.data.travelApplied === true ? forecastTravelHrs : 0;
        const dueTime = new Date(targetTime.getTime() + travelOffsetHrs * 60 * 60 * 1000);

        // Check if the water has arrived at LF (allow 15 min buffer for processing)
        if (now < new Date(dueTime.getTime() + 15 * 60 * 1000)) {
            continue; // Not ready for validation yet
        }

        // Check if prediction is stale. Threshold covers the deferred window: a +48h forecast at
        // the 1,000-cfs floor ripens at 48 + 16.95 = 64.95h, so the old flat 72h left ~7h of
        // margin — a cron gap at low flow would have deleted low-flow rows before they ripened,
        // biasing the metric exactly where travel is longest.
        const ageHours = (now - createdAt) / (1000 * 60 * 60);
        if (ageHours > FORECAST_STALE_MAX_AGE_HRS) {
            const { error: staleDelErr } = await deleteObsById(client, pred.id);
            if (staleDelErr) {
                console.error('❌ Stale forecast delete FAILED:', staleDelErr.message, staleDelErr.code, staleDelErr.details);
            } else {
                cleaned++;
            }
            continue;
        }

        // Validate: compare predicted vs actual
        const predictedCFS = pred.data.predictedCFS;
        const actualCFS = lf.q;

        // Skip validation if actual CFS is unrealistic
        if (actualCFS < 500 || actualCFS > 500000) {
            console.warn(`⚠️ Skipping forecast validation: LF reading ${actualCFS} cfs is outside valid range`);
            continue;
        }

        const errorCFS = predictedCFS - actualCFS;
        const errorPercent = Math.abs(errorCFS / actualCFS) * 100;

        // v39.25 (TODO 26, A3q): claim the row BEFORE any scoring write, the C12 pattern of the nowcast.
        // Through v39.24 the running totals were written first and the row deleted after, so a failed delete
        // let the next tick count the same forecast again (A3q), and two overlapping runs could both count it
        // (26). Now only the run whose delete actually removed the row scores it. A claim error leaves the row
        // for the next tick; zero rows back means another run has it. If scoring fails after the claim, that
        // one observation is lost, never counted twice.
        const { data: claimed, error: claimErr } = await claimObsById(client, pred.id);
        if (claimErr) {
            console.error(`❌ Forecast CLAIM failed for ${pred.id}:`, claimErr.message, claimErr.code, claimErr.details);
            continue;
        }
        if (!claimed || claimed.length === 0) {
            console.log(`↩️ Forecast ${pred.id} already claimed by another run — skipping`);
            continue;
        }

        console.log(`📈 Validating ${horizonKey} forecast: predicted=${predictedCFS} cfs, actual=${actualCFS} cfs, error=${errorPercent.toFixed(1)}%`);

        // Update metadata for this horizon. v39.25: a read ERROR must not reset the running totals (getObs
        // turns any error into null, and the old `|| { validations: 0 }` then upserted zeros over the horizon's
        // history; the same defect v37.20 fixed for the nowcast bins). No row yet (PGRST116) starts the horizon.
        const { data: metaRow, error: metaReadErr } = await getObsRaw(client, 'gf_forecast_metadata', horizonKey);
        if (metaReadErr && metaReadErr.code !== 'PGRST116') {
            console.error(`❌ Forecast metadata READ failed for ${horizonKey} (row ${pred.id} claimed, not counted):`, metaReadErr.message, metaReadErr.code);
            continue;
        }
        const metaData = metaRow?.data || { validations: 0, sumAbsErrorPercent: 0 };
        metaData.validations += 1;
        metaData.sumAbsErrorPercent = (metaData.sumAbsErrorPercent || 0) + errorPercent;
        metaData.avgErrorPercent = metaData.sumAbsErrorPercent / metaData.validations;
        metaData.lastValidation = now.toISOString();
        metaData.lastErrorPercent = errorPercent;

        // v37.16: the two NWS baselines are no longer scored. Once the model is validated on the GF
        // clock, a same-clock NWS baseline is the model by construction — nwsLfBiasCorrected is the
        // identical integer, nwsLfRaw is the model minus the batch-constant lfBiasOffset — so the
        // "vs NWS" delta could not be made informative by any clock alignment. Existing
        // nwsRaw*/nwsCorrected* counters are left untouched in the metadata rows as an audit trail;
        // they simply stop accruing and are no longer rendered.

        // Score persistence baseline (assume flow stays the same). This is the only baseline that
        // survives clock alignment: observed LF is an external reference, not a model output.
        if (pred.data.persistenceCFS) {
            const persistError = Math.abs((pred.data.persistenceCFS - actualCFS) / actualCFS) * 100;
            metaData.persistenceValidations = (metaData.persistenceValidations || 0) + 1;
            metaData.persistenceSumAbsErrorPercent = (metaData.persistenceSumAbsErrorPercent || 0) + persistError;
            metaData.persistenceAvgErrorPercent = metaData.persistenceSumAbsErrorPercent / metaData.persistenceValidations;
        }

        const { error: fcastMetaErr } = await upsertObs(client, 'gf_forecast_metadata', horizonKey, metaData);

        if (fcastMetaErr) {
            console.error(`❌ Forecast metadata upsert FAILED (row ${pred.id} claimed, not counted):`, fcastMetaErr.message, fcastMetaErr.code, fcastMetaErr.details);
            continue;
        }
        // (The row was already claimed, i.e. deleted, above; no second delete.)
        validated++;
    }

    return { validated, cleaned };
}

// Expose internals for testing
/**
 * Handler step 5c (v37.15): advances and persists the LF-residual advisory state — the
 * model's own validated-scorecard honesty signal (plan: analysis/lf-residual-advisory-plan-
 * 2026-07-23.md §1). Runs every cycle so the state decays; NEVER throws (display-only
 * plumbing must not break the learning cron). On the active→inactive transition, emits the
 * completed firing as an append-only `lf_residual_episode` row (gauge_id = episode.startedAt,
 * F9: a concurrent duplicate insert collides with the unique key and self-dedups).
 * @param {Object} client - Supabase client.
 * @param {Object} cycle - Cycle inputs.
 * @param {number} cycle.runStartMs - Handler start time, for the F2 concurrent-write skip-guard.
 * @param {Array<{at: number, errPct: number, hardFlagged?: boolean}>} cycle.pairs - This cycle's validated pairs (empty when validation was skipped or matured nothing).
 * @param {number|null} cycle.lfCFS - Observed LF discharge (cfs) for episode documentation.
 * @returns {Promise<Object|null>} The persisted state, or null when skipped/failed (callers must tolerate null — the prediction stamp is simply omitted).
 */
async function updateLfResidualAdvisory(client, { runStartMs, pairs, lfCFS }) {
    try {
        const prevResidual = await getObs(client, 'lf_residual', 'state');
        // F2 skip-guard: if we validated nothing this cycle and another (overlapping) run
        // wrote the state after we started, our no-pair update adds nothing but a
        // timestamp — writing it could clobber a just-latched state with a stale read.
        const prevWriteMs = Date.parse(prevResidual?.updatedAt || '') || 0;
        if (pairs.length === 0 && prevWriteMs > runStartMs) {
            console.log('⏭️ LF-residual state skipped (fresher concurrent write, no pairs this cycle)');
            return null;
        }
        const state = updateLfResidualState(prevResidual, { nowMs: Date.now(), pairs, lfCFS });
        // Write failures — resolved {error} OR rejection — must not lose the computed state:
        // the prediction stamp and episode emission still proceed (5b-parity: divergenceState
        // is assigned before its upsert, so a 5b write failure keeps the stamp too).
        const { error: resErr } = await upsertObs(client, 'lf_residual', 'state', state)
            .catch(e => ({ error: e }));
        if (resErr) console.warn('⚠️ LF-residual state write failed (non-fatal):', resErr.message);
        else if (state.active) console.log(`⚠️ LF-residual ADVISORY active: last err ${state.lastErrPct}%`);

        // Deactivation -> append-only episode row (duty/flow-regime documentation).
        if (prevResidual?.active && !state.active && prevResidual.episode) {
            const ep = prevResidual.episode;
            const { error: epErr } = await insertObs(client, 'lf_residual_episode', `${ep.startedAt}`, {
                ...ep,
                endedAt: state.updatedAt,
                meanErrPct: ep.pairCount > 0 ? Math.round((ep.sumErrPct / ep.pairCount) * 10) / 10 : null
            }).catch(e => ({ error: e }));
            if (epErr) console.warn('⚠️ LF-residual episode log failed (non-fatal):', epErr.message);
            else console.log(`📒 LF-residual episode logged: ${ep.cycles} cycles, ${ep.pairCount} pairs, worst ${ep.worstErrPct}%, LF ${ep.minLF}–${ep.maxLF}`);
        }
        return state;
    } catch (e) {
        console.warn('⚠️ LF-residual state update threw (non-fatal):', e?.message || e);
        return null;
    }
}

// ═══════════════════════════════════════════════════════════════════════════════════════════════
// v39.2 (A3): AUDIT LOGGING. Four append-only observation types in the existing table:
//   tick_log        one row per cron run (including no-prediction and thrown runs)
//   validation_log  one row per terminal fate of a pending prediction row
//   bin_snapshot    a daily snapshot of every correction bin plus the shadow leaderboard
//   log_health      one upserted counter row, written only when a log write fails
// Everything here is OBSERVATION ONLY. It reads values the estimate and the learning already
// computed, it runs after the writes it describes, every write is wrapped and time-bounded, and
// nothing it returns is read by estimation or learning. See analysis/prediction-logging-plan-2026-11-10.md.
// ═══════════════════════════════════════════════════════════════════════════════════════════════

// Hand-maintained. The `commit` field on every row is the safety net if this goes stale.
const SERVER_VERSION = 'v39.25';
const LOG_SCHEMA = 3;
const OBS_TABLE = 'potomac_observations';
// Retention in days, by type. Only these four types are ever pruned. log_health is never pruned.
// v39.15: nws_fc (the archived Weather Service forecast) is the fourth. Its prune runs in its own block
// after the tick row (see the handler), NOT in runLogHousekeeping, so an hour-3 tick row stays as before.
const LOG_RETENTION_DAYS = Object.freeze({ tick_log: 180, validation_log: 730, bin_snapshot: 730, nws_fc: 730 });
const LOG_POOL_MS = 3000;          // time budget per pool (general, tick)
const LOG_WRITE_CAP_MS = 2000;     // longest one log call may hold the run
const PRUNE_BATCH = 100;           // ids per delete (about 4 KB of URL)
const PRUNE_FLOOR_DAYS = 30;       // a prune can never reach back less than this
const SNAPSHOT_HOURS_UTC = [3, 4, 5];
const LOG_FAIL_LIST_MAX = 10;
// v39.15: the forecast archive. One absolute deadline for every new call: tick start + 25 s.
const FC_LOG_SCHEMA = 1;
const NEW_LOG_DEADLINE_MS = 25000;
const NWS_CALL_CAP_MS = 5000;      // one timer over both requests and both body reads
const NWS_WRITE_RESERVE_MS = LOG_WRITE_CAP_MS; // v39.16: room kept for one full log write after the Weather Service wait
const NWS_CALL_CAP_LATE_MS = 2000; // v39.16: the old limit, still used when the run is late
const NWS_BODY_MAX = 262144;       // bytes; a normal answer is about 2 KB
const NWS_ARCH_POOL_MS = 4000;     // time budget of the `arch` pool (the nws_fc write and the extra health flush; the nws_fc prune uses the `general` pool)
const NWS_PTS_MAX = 200;           // points stored per gauge (a normal answer has 12)
const NWS_BASE_URL = 'https://api.water.noaa.gov/nwps/v1/gauges/';
// The two series the 48 h forecast on the page really uses. Must equal the matching NWS_LIDS entries (tested).
const NWS_ARCHIVE_GAUGES = Object.freeze({ '01646500': 'BRKM2', '01638500': 'PORM2' });

// Rounds to `d` decimals; null for anything that is not a finite number.
function logNum(x, d = 1) {
    if (typeof x !== 'number' || !Number.isFinite(x)) return null;
    const f = Math.pow(10, d);
    return Math.round(x * f) / f;
}
// Epoch ms (integer) or null.
function logEpoch(x) {
    return (typeof x === 'number' && Number.isFinite(x)) ? Math.round(x) : null;
}
function logStr(x, max = 200) {
    return x == null ? null : String(x).slice(0, max);
}
function logCommit() {
    return process.env.COMMIT_REF || null;
}
// FM-6: error text with any URL (which may carry a key in its query string) replaced before storing.
function logMsg(x, max = 100) {
    return x == null ? null : logStr(String(x).replace(/https?:\/\/\S+/g, '<url>'), max);
}
function logClone(x) {
    return x == null ? null : JSON.parse(JSON.stringify(x));
}
// {n, ema, sd} from a bin's stored stats; plain numbers only. Safe on a mutable bin (copies out).
function binStatsOf(b) {
    if (!b || typeof b !== 'object') return null;
    const n = b.count;
    let sd = null;
    if (n > 0) {
        const v = (b.sumErrorSq / n) - (b.meanError * b.meanError);
        sd = Number.isFinite(v) ? Math.sqrt(Math.max(0, v)) : null;
    }
    return { n: logNum(n, 0), ema: logNum(b.emaMeanError ?? null, 3), sd: logNum(sd, 3) };
}

/**
 * Time actually SPENT inside log calls, in two pools. `general` serves validation_log, bin_snapshot,
 * prune and log_health. `tick` is reserved for the tick_log insert, so a hung validation write
 * cannot stop the tick row from being attempted. Also collects this run's failures.
 */
class LogBudget {
    constructor(generalMs = LOG_POOL_MS, tickMs = LOG_POOL_MS, archMs = NWS_ARCH_POOL_MS) {
        this.left = { general: generalMs, tick: tickMs, arch: archMs };
        this.fails = [];           // {type, reason, predTs?} for every log call that did not land this run
        this.pending = { errors: 0, timeouts: 0, skipped: 0, byType: {}, lastError: null };
    }
    remaining(pool) { return this.left[pool] ?? 0; }
    spend(pool, ms) { if (pool in this.left) this.left[pool] -= Math.max(0, ms || 0); }
    noteFailure(type, reason, extra = {}) {
        if (extra && extra.msg != null) extra = { ...extra, msg: logMsg(extra.msg, 100) };
        if (this.fails.length < 50) this.fails.push({ type, reason, ...extra });
        if (reason === 'timeout') this.pending.timeouts++;
        else if (reason === 'budget') this.pending.skipped++;
        else this.pending.errors++;
        this.pending.byType[type] = (this.pending.byType[type] || 0) + 1;
        if (reason !== 'budget') this.pending.lastError = `${type}:${reason}${extra.msg ? ' ' + extra.msg : ''}`.slice(0, 200);
    }
    hasPending() { return this.pending.errors + this.pending.timeouts + this.pending.skipped > 0; }
}

// Runs fn() under a pool: refuses when the pool is spent, abandons the call after min(2000, left) ms,
// charges the elapsed time to the pool. Never throws. {ok, value} or {ok:false, reason, error?}.
// v39.15: an optional absolute `deadline` (epoch ms). With none (every call that existed before v39.15) the
// behaviour is exactly as before. With one, the call is refused ('budget') when the deadline has passed and
// its cap is also limited to the time left before it.
async function timedLogCall(budget, pool, fn, deadline) {
    const rem = budget.remaining(pool);
    if (!(rem > 0)) return { ok: false, reason: 'budget' };
    let cap = Math.min(LOG_WRITE_CAP_MS, rem);
    const started = Date.now();
    if (deadline !== undefined) {
        const left = deadline - started;
        if (!(left > 0)) return { ok: false, reason: 'budget' };
        cap = Math.min(cap, left);
    }
    let timer;
    try {
        const work = (async () => fn())().then(v => ['ok', v], e => ['err', e]);
        const timeout = new Promise(resolve => { timer = setTimeout(() => resolve(['timeout']), cap); });
        const r = await Promise.race([work, timeout]);
        if (r[0] === 'timeout') return { ok: false, reason: 'timeout' };
        if (r[0] === 'err') return { ok: false, reason: 'error', error: r[1] };
        return { ok: true, value: r[1] };
    } catch (e) {
        return { ok: false, reason: 'error', error: e };
    } finally {
        clearTimeout(timer);
        budget.spend(pool, Date.now() - started);
    }
}

/**
 * Inserts one log row. NEVER throws and is time-bounded. Failures are recorded on the budget.
 * @returns {Promise<{ok: boolean, reason: 'ok'|'dup'|'timeout'|'error'|'budget'|'no_client_method'}>}
 */
async function writeLogRow(client, type, gaugeId, data, budget, pool, meta = {}, deadline) {
    try {
        if (!client || typeof client.from !== 'function') {
            budget.noteFailure(type, 'no_client_method', meta);
            return { ok: false, reason: 'no_client_method' };
        }
        const r = await timedLogCall(budget, pool, () => insertObs(client, type, gaugeId, data), deadline);
        if (!r.ok) {
            budget.noteFailure(type, r.reason, { ...meta, msg: logStr(r.error?.message, 100) });
            if (r.reason !== 'budget') console.warn(`⚠️ ${type} log write ${r.reason} (non-fatal)`, r.error?.message || '');
            return { ok: false, reason: r.reason };
        }
        const err = r.value && r.value.error;
        if (!err) return { ok: true, reason: 'ok' };
        if (err.code === '23505') return { ok: true, reason: 'dup' };   // unique violation: the row is already there
        budget.noteFailure(type, 'error', { ...meta, msg: logStr(err.message, 100) });
        console.warn(`⚠️ ${type} log write error (non-fatal):`, err.message);
        return { ok: false, reason: 'error' };
    } catch (e) {
        try { budget.noteFailure(type, 'error', { ...meta, msg: logStr(e?.message, 100) }); } catch (_) { /* never throws */ }
        return { ok: false, reason: 'error' };
    }
}

/**
 * Adds this run's failure counts to the single `log_health/system` row. Draws from the general pool and
 * is skipped (counters kept for a later try) when the pool is spent. Never throws.
 */
// v39.15: optional third argument {pool, deadline}; the default (pool 'general', no deadline) is unchanged.
async function flushLogHealth(client, budget, opts) {
    try {
        const pool = (opts && opts.pool) || 'general';
        const deadline = opts ? opts.deadline : undefined;
        if (!budget.hasPending()) return { status: 'none' };
        const read = await timedLogCall(budget, pool, () => getObsRaw(client, 'log_health', 'system'), deadline);
        if (!read.ok) return { status: 'skipped', reason: read.reason };
        const { data: row, error: readErr } = read.value || {};
        if (readErr && readErr.code !== 'PGRST116') return { status: 'skipped', reason: 'read_error' };
        const prev = row?.data || {};
        const p = budget.pending;
        const byType = { ...(prev.byType || {}) };
        for (const [k, v] of Object.entries(p.byType)) byType[k] = (byType[k] || 0) + v;
        const next = {
            errors: (prev.errors || 0) + p.errors,
            timeouts: (prev.timeouts || 0) + p.timeouts,
            skipped: (prev.skipped || 0) + p.skipped,
            byType,
            lastError: p.lastError ?? prev.lastError ?? null,
            lastAt: new Date().toISOString()
        };
        const write = await timedLogCall(budget, pool, () => upsertObs(client, 'log_health', 'system', next), deadline);
        if (!write.ok) return { status: 'skipped', reason: write.reason };
        if (write.value && write.value.error) return { status: 'skipped', reason: 'write_error' };
        budget.pending = { errors: 0, timeouts: 0, skipped: 0, byType: {}, lastError: null };
        return { status: 'written' };
    } catch (e) {
        return { status: 'skipped', reason: 'threw' };
    }
}

// ─────────────────────────────────────────────────────────────────────────────────────────────
// v39.6 (A5, A8): two additions to the audit log. OBSERVATION ONLY.
//   A5  the Difficult Run (USGS 01646000) reading, so "Little Falls minus Difficult Run" can be
//       analysed later. The truth used for learning stays Little Falls alone.
//   A8  the confidence label a FRESH page load would show for the cron's readings, and the 90%
//       band limits, so their usefulness can be measured. The label is NOT "what visitors saw":
//       a visitor with a long-open tab (Edwards Ferry trend known) can see a label one notch
//       different. The raw Edwards Ferry stage tail is logged so that variant can be rebuilt.
// Plan: analysis/truth-and-confidence-logging-plan-2026-11-10.md
// ─────────────────────────────────────────────────────────────────────────────────────────────

const DR_URL = 'https://waterservices.usgs.gov/nwis/iv/?sites=01646000&parameterCd=00060&period=PT6H&format=json';
const DR_SITE = '01646000';
const DR_CAP_MS = 2000;          // one timer over the request AND the body read
const DR_LATE_SKIP_MS = 20000;   // skip the fetch when the tick has already run this long
const DR_TAIL_MAX = 32;
const DR_OLD_MIN = 180;

// Runs fn and returns its value, or null when it throws. Used so a new log field can never cost the tick row.
function logTry(fn) {
    try { return fn(); } catch (_) { return null; }
}

// Compact series for the log. points: [{t (epoch ms), v (number|null)}]. Regular 15-minute (or `stepMin`)
// spacing is stored as {t0, step, v}; anything irregular as {ts, v}. Null when there is nothing to store.
function compactSeries(points, stepMin, decimals = 2) {
    if (!Array.isArray(points)) return null;
    const p = points.filter(x => x && typeof x.t === 'number' && Number.isFinite(x.t)).sort((a, b) => a.t - b.t);
    if (!p.length) return null;
    const step = stepMin * 60000;
    const v = p.map(x => logNum(x.v, decimals));
    const regular = p.every((x, i) => x.t - p[0].t === i * step);
    return regular ? { t0: Math.round(p[0].t), step: stepMin, v } : { ts: p.map(x => Math.round(x.t)), v };
}

// Edwards Ferry stage trend from the raw tail, mirroring getEdwardsFerryTrend (src/estimation/edwards-ferry.js):
// needs at least 4 readings, compares the latest with history[max(0, len - 5)], plus or minus 2 percent.
// Readings outside 0 < stage < 100 are dropped (the client never appends them). A server variant that no
// visitor sees: it is built from the 15-minute series, the client from its own poll history.
function efTrendOfTail(tail) {
    if (!Array.isArray(tail)) return null;
    const h = tail.filter(x => x && Number.isFinite(x.v) && x.v > 0 && x.v < 100);
    if (h.length < 4) return null;
    const current = h[h.length - 1].v;
    const ago = h[Math.max(0, h.length - 5)].v;
    const pct = ((current - ago) / ago) * 100;
    if (pct > 2) return 'rising';
    if (pct < -2) return 'falling';
    return 'steady';
}

// Copy of the label rule in src/estimation/great-falls.js (between the "Confidence" and "Forecast" markers).
// test/confidence-parity.test.mjs EXECUTES the browser's source text against this over all 96 inputs.
function confidenceLabel({ hasTribs, shifted, efUsed, efTrend, flowState }) {
    let confidence = 'medium';
    if (hasTribs && shifted) confidence = 'high';
    if (hasTribs && !shifted) confidence = 'medium';
    if (!hasTribs && !shifted) confidence = 'low';

    if (efUsed && confidence === 'medium') {
        confidence = 'high';
    }

    if (efTrend) {
        const efAgreement = (efTrend === flowState) || (efTrend === 'steady' && flowState === 'steady');
        if (!efAgreement && confidence === 'high') {
            confidence = 'medium';
        } else if (efAgreement && confidence === 'medium' && hasTribs) {
            confidence = 'high';
        }
    }
    return confidence;
}

// Copy of downgradeConfidence in src/ui/divergence-advisory.js.
function downgradeLabel(level) {
    return level === 'high' ? 'medium' : 'low';
}

// The displayed label after the advisory notches (src/ui/great-falls-ui.js): one step per active advisory.
// Null when either advisory state is unknown: unknown is never treated as inactive.
function shownLabel(base, advEf, advLfr) {
    if (typeof advEf !== 'boolean' || typeof advLfr !== 'boolean') return null;
    let shown = base;
    if (advEf) shown = downgradeLabel(shown);
    if (advLfr) shown = downgradeLabel(shown);
    return shown;
}

// The tick_log `conf` object. Names say what it is: `freshLoad` is the label a fresh page load would show
// for the cron's readings (Edwards Ferry trend null). Null without a prediction.
function buildConf(pred, g, adv) {
    if (!pred) return null;
    const hasTribs = !!(g('monocacy')?.q && g('goose')?.q);
    const shifted = !!pred.useTimeShifted;
    const efUsed = !!pred.useEfEnsemble;
    const freshLoad = confidenceLabel({ hasTribs, shifted, efUsed, efTrend: null, flowState: pred.flowState });
    const advEf = adv && typeof adv.ef === 'boolean' ? adv.ef : null;
    const advLfr = adv && typeof adv.lfr === 'boolean' ? adv.lfr : null;
    return {
        freshLoad,
        freshLoadShown: shownLabel(freshLoad, advEf, advLfr),
        tribs: hasTribs, shift: shifted, ef: efUsed, st: pred.flowState ?? null,
        advEf, advLfr
    };
}

// Plain-number copy of a Difficult Run result for storage. The tail only goes on the tick row.
function cleanDr(dr, withTail) {
    if (!dr || typeof dr !== 'object') return null;
    const out = {
        q: logNum(dr.q, 2), t: logEpoch(dr.t), at: logEpoch(dr.at), ms: logEpoch(dr.ms),
        qual: Array.isArray(dr.qual) ? dr.qual.slice(0, 6).map(x => logStr(x, 12)) : [],
        why: logStr(dr.why, 40), ageMin: logNum(dr.ageMin, 1)
    };
    if (dr.http !== undefined) out.http = logEpoch(dr.http);
    if (withTail) out.tail = dr.tail ? logClone(dr.tail) : null;
    return out;
}

// Pure. Parses a USGS IV response for Difficult Run. Never writes outside its own result.
function parseDifficultRun(json, atMs) {
    const out = { q: null, t: null, qual: [], why: null, ageMin: null, tail: null };
    const all = (json && json.value && json.value.timeSeries) || [];
    const series = Array.isArray(all) ? all.find(ts =>
        ts && ts.sourceInfo && ts.sourceInfo.siteCode && ts.sourceInfo.siteCode[0] && ts.sourceInfo.siteCode[0].value === DR_SITE &&
        ts.variable && ts.variable.variableCode && ts.variable.variableCode[0] && ts.variable.variableCode[0].value === '00060') : null;
    if (!series || !Array.isArray(series.values)) { out.why = 'no_series'; return out; }
    // Several `values` blocks (method ids) can exist: take the block whose newest reading is latest.
    let best = null;
    for (const block of series.values) {
        const arr = block && Array.isArray(block.value) ? block.value : [];
        const pts = arr.map(p => ({
            t: Date.parse(p && p.dateTime),
            n: parseFloat(p && p.value),
            // The real USGS feed gives qualifiers as plain strings (["P"]); the object form {qualifierCode}
            // is accepted too. Empty or missing codes are dropped.
            quals: Array.isArray(p && p.qualifiers)
                ? p.qualifiers.map(q => (typeof q === 'string' ? q : (q && q.qualifierCode))).filter(c => typeof c === 'string' && c !== '')
                : []
        })).filter(p => Number.isFinite(p.t)).sort((a, b) => a.t - b.t);
        if (pts.length && (!best || pts[pts.length - 1].t > best[best.length - 1].t)) best = pts;
    }
    if (!best) { out.why = 'no_series'; return out; }
    const last = best[best.length - 1];
    const sentinel = (p) => !(p.n > -999999);                 // also true for NaN
    const bad = (p) => sentinel(p) || p.n < 0 || p.quals.includes('Ice');
    out.t = last.t;
    out.qual = last.quals;
    out.ageMin = (atMs - last.t) / 60000;
    out.tail = compactSeries(best.slice(-DR_TAIL_MAX).map(p => ({ t: p.t, v: bad(p) ? null : p.n })), 15, 2);
    if (Number.isNaN(last.n) || last.n <= -999999) out.why = 'sentinel';
    else if (last.quals.includes('Ice')) out.why = 'ice';
    else if (last.n < 0) out.why = 'invalid';
    if (out.why === null) {
        out.q = last.n;
        if (out.ageMin < 0) out.why = 'future';
        else if (out.ageMin > DR_OLD_MIN) out.why = 'old';
    }
    return out;
}

/**
 * Fetches the latest Difficult Run (USGS 01646000) discharge for the audit log. NEVER throws.
 * One GET, bounded by ONE real timer over the request and the body read; skipped (`late_skip`) when
 * the tick has already run more than 20 s. Called only after the success ping.
 * @param {number} tickStartMs - Run start (epoch ms).
 * @returns {Promise<Object>} {q, t, at, ms, qual, why, ageMin, tail}; `why` is null on a clean reading.
 */
async function fetchDifficultRun(tickStartMs) {
    const at = Date.now();
    const res = { q: null, t: null, at, ms: null, qual: [], why: null, ageMin: null, tail: null };
    if (typeof tickStartMs === 'number' && at - tickStartMs > DR_LATE_SKIP_MS) {
        res.ms = 0; res.why = 'late_skip';
        return res;
    }
    let timer;
    try {
        const controller = new AbortController();
        // v39.11: same source rule as the other two requests; one attempt, no retry. A 429 is an
        // ordinary non-OK answer here: why 'http_error' with http 429.
        const src = usgsRequest({ sites: [DR_SITE], params: ['00060'], period: 'PT6H', oldUrl: DR_URL });
        const work = (async () => {
            const response = await fetch(src.url, src.headers ? { signal: controller.signal, headers: src.headers } : { signal: controller.signal });
            if (!response.ok) return { why: 'http_error', http: response.status };
            let json;
            try {
                json = await response.json();
                if (src.source === 'new') json = usgsAdapter.toLegacyIv(json);
            } catch (_) { return { why: 'parse_error' }; }
            return { json };
        })().then(v => ['ok', v], e => ['err', e]);
        const timeout = new Promise(resolve => { timer = setTimeout(() => resolve(['timeout']), DR_CAP_MS); });
        const r = await Promise.race([work, timeout]);
        if (r[0] === 'timeout') {
            res.why = 'timeout';
            try { controller.abort(); } catch (_) { /* nothing to abort */ }
        } else if (r[0] === 'err') {
            res.why = 'fetch_error';
        } else if (r[1].why) {
            res.why = r[1].why;
            if (r[1].http !== undefined) res.http = r[1].http;
        } else {
            Object.assign(res, parseDifficultRun(r[1].json, at));
        }
    } catch (_) {
        res.q = null; res.why = 'internal_error';
    } finally {
        clearTimeout(timer);
        res.ms = Date.now() - at;
    }
    return res;
}

// Queues `dr` (without the tail) and the join key to the tick row onto every queued validation row that
// carries the truth (claimed fates with actualCFS). Row ids, other fields and order are untouched. Never throws.
function attachDr(queue, dr, tickStartMs) {
    let n = 0;
    try {
        if (!Array.isArray(queue) || !dr) return 0;
        const tickAt = new Date(tickStartMs).toISOString();
        for (const item of queue) {
            const rec = item && item.rec;
            if (rec && rec.actualCFS !== undefined) {
                rec.dr = cleanDr(dr, false);
                rec.tickAt = tickAt;
                n++;
            }
        }
    } catch (_) { /* log-only */ }
    return n;
}

// v39.11: compact publish times for the log. pub = {'<site>': {'<param>': {time, lastModified}}} from the
// adapter; null when absent (old service). Pure.
function pubOf(pub) {
    if (!pub || typeof pub !== 'object') return null;
    const out = {};
    for (const site of Object.keys(pub).slice(0, 12)) {
        const p = pub[site] && (pub[site]['00060'] || pub[site]['00065']);
        if (!p) continue;
        out[site] = { lm: logEpoch(Date.parse(p.lastModified)), t: logEpoch(Date.parse(p.time)) };
    }
    return Object.keys(out).length ? out : null;
}

/**
 * Pure. Builds the tick_log record from the per-run context. Reads only; never writes to its inputs
 * (usgsData, prediction, trace and fullHistory may be frozen). Model fields are null when no
 * prediction was made.
 * @param {Object} ctx - tickCtx (stage, usgsData, waterTempC, tempT, fullHistory, trace, prediction, slot, val, adv, ice, aux).
 * @param {number} tickStartMs - Run start (epoch ms).
 * @param {{out: string, why?: string|null, err?: any, ms?: number}} o
 */
function buildTickRecord(ctx, tickStartMs, o = {}) {
    const c = ctx || {};
    const usgs = c.usgsData && c.usgsData.data && c.usgsData.gauges ? c.usgsData : null;
    const g = (name) => (usgs ? (usgs.data[usgs.gauges[name]] || null) : null);
    const lf = g('lf'), por = g('por'), ef = g('ef');
    const pred = c.prediction || null;
    const m = pred && c.trace ? c.trace : null;
    const fbOf = (flag, gd) => (typeof flag === 'boolean' ? flag : (usgs ? !gd?.q : null));
    const trib = (gd, eff, flag) => ({ q: logNum(gd?.q), qT: logEpoch(gd?.qTime), eff: logNum(eff), fb: fbOf(flag, gd) });
    const hist = Array.isArray(c.fullHistory) ? c.fullHistory : null;
    const adv = c.adv || null;
    const ice = c.ice || null;
    const at = new Date(tickStartMs).toISOString();

    return {
        v: LOG_SCHEMA,
        ver: SERVER_VERSION,
        commit: logCommit(),
        at,
        out: o.out,
        why: o.why ?? null,
        err: o.err == null ? null : logMsg(o.err?.message ?? o.err, 200),
        ms: logEpoch(o.ms),
        // v39.11 (schema 3): where the main USGS request was read from ('new' | 'new_429' | 'old' | 'old_nokey')
        // and the number of attempts. Logging only; never read by the estimate or the learning.
        src: logTry(() => (c.usgsMeta && c.usgsMeta.src) ? logStr(c.usgsMeta.src, 12) : null),
        att: logTry(() => (c.usgsMeta && Number.isFinite(c.usgsMeta.att)) ? c.usgsMeta.att : null),
        // v39.11: per gauge, the publish time (`lm`, USGS last_modified) and reading time (`t`) of the newest
        // reading in the main request (discharge, else stage), epoch ms. Null on the old service.
        pub: logTry(() => pubOf(c.usgsMeta && c.usgsMeta.pub)),
        in: {
            lf: { q: logNum(lf?.q), qT: logEpoch(lf?.qTime), h: logNum(lf?.h, 2), hT: logEpoch(lf?.hTime) },
            por: { q: logNum(por?.q), qT: logEpoch(por?.qTime), h: logNum(por?.h, 2), hT: logEpoch(por?.hTime) },
            mono: trib(g('monocacy'), m?.monoFlow, m?.fbMono),
            goose: trib(g('goose'), m?.gooseFlow, m?.fbGoose),
            br: trib(g('broadRun'), m?.brFlow, m?.fbBr),
            sen: trib(g('seneca'), m?.senFlow, m?.fbSen),
            ef: { h: logNum(ef?.h, 2), hT: logEpoch(ef?.hTime) },
            // v39.6: raw Edwards Ferry stage tail (ft) so any long-open-tab label can be rebuilt offline, plus the
            // 1 h trend. Kept beside `ef` (not inside it) so the v39.2 shape of `in.ef` is unchanged.
            efx: logTry(() => ({
                tail: compactSeries((ef?.hTail || []).filter(x => x && Number.isFinite(x.v) && x.v > 0 && x.v < 100).map(x => ({ t: x.t, v: x.v })), 15, 2),
                tr1h: efTrendOfTail(ef?.hTail)
            })),
            dr: logTry(() => cleanDr(c.dr, true)),
            tC: logNum(c.waterTempC),
            tT: logEpoch(c.tempT),
            ice: ice ? { lf: !!ice.lf, por: !!ice.por, efMiss: !!ice.efMiss } : null,
            porHist: hist ? {
                n: hist.length,
                firstT: logEpoch(hist[0]?.timestamp),
                lastT: logEpoch(hist[hist.length - 1]?.timestamp)
            } : null
        },
        rise: m ? { r: logNum(m.rate, 3), rst: m.rst ?? null } : null,
        trv: m ? {
            t0: logNum(m.t0, 2), t: logNum(m.t, 2), it: logEpoch(m.it), stop: m.stop ?? null,
            mult: logNum(m.mult, 3), nohist: !!m.nohist, gf2lf: logNum(m.gf2lf, 2)
        } : null,
        hist: m && !m.nohist ? { cfs: logNum(m.histCfs), ago: logNum(m.histAgo, 2), ts: logEpoch(m.histTs) } : null,
        pre: m ? { cfs: logNum(m.preCfs), shifted: m.preShifted ?? null } : null,
        delta: m ? { pct: logNum(m.pct, 2), decay: logNum(m.decay, 3), ratio: logNum(m.ratio, 4), on: !!m.deltaOn } : null,
        por: m ? { est: logNum(m.porEst) } : null,
        ef: m ? {
            est: logNum(pred.efEstimateCFS), type: pred.efModelType ?? null, w: logNum(pred.efWeight, 3),
            used: !!pred.useEfEnsemble, disc: logNum(m.efDisc, 3), skip: !!m.efSkip
        } : null,
        raw: m ? { cfs: logNum(m.rawUnc), stage: logNum(pred.rawFinalStage, 2) } : null,
        corr: m ? { bin: pred.flowBin ?? null, st: pred.flowState ?? null, c: logNum(m.corr), unc: logNum(m.unc) } : null,
        ceil: m ? { lim: logNum(m.ceilLim), bound: !!m.ceilBound } : null,
        final: pred ? { cfs: logNum(pred.predictedCFS, 0), stage: logNum(pred.predictedStage, 2), ts: pred.timestamp ?? null } : null,
        due: pred ? (pred.validationDue ?? null) : null,
        conf: usgs ? logTry(() => buildConf(pred, g, adv)) : null,
        ci: pred ? logTry(() => bandFor(pred.predictedCFS, pred.flowBin, pred.flowState)) : null,
        adv: adv ? { dbar: logNum(adv.dbar, 3), ef: adv.ef ?? null, lfr: adv.lfr ?? null, lfe: logNum(adv.lfe) } : null,
        slot: c.slot ?? 'none',
        val: c.val ? { n: logEpoch(c.val.n), cleaned: logEpoch(c.val.cleaned) } : null,
        aux: logTry(() => {
            const unk = c.usgsMeta && Array.isArray(c.usgsMeta.unkQ) && c.usgsMeta.unkQ.length ? c.usgsMeta.unkQ.slice(0, 10).map(x => logStr(x, 20)) : null;
            if (!c.aux && !unk) return null;
            return logClone(unk ? { ...(c.aux || {}), unkQ: unk } : c.aux);
        })
    };
}

/**
 * Pure. Builds one validation_log record. `pred` is the pending row ({id, created_at, data}); for a
 * replaced row only `data` is known. `x` holds the per-fate extras (the claimed fate carries the
 * full set). Reads only.
 */
function buildValidationRecord(outcome, pred, valAtMs, x = {}) {
    const d = (pred && pred.data) || {};
    const bin = (b) => (b ? { n: logNum(b.n, 0), ema: logNum(b.ema, 3), sd: logNum(b.sd, 3) } : null);
    const stage = x.stage || null;
    const rec = {
        v: LOG_SCHEMA,
        ver: SERVER_VERSION,
        commit: logCommit(),
        gateVersion: 'v39.0',
        outcome,
        predId: pred?.id ?? null,
        predTs: d.timestamp ?? null,
        predAt: pred?.created_at ?? null,
        dueAt: d.validationDue ?? null,
        valAt: new Date(valAtMs).toISOString(),
        rawCFS: logNum(d.rawFinalCFS ?? d.predictedCFS, 0),
        corrCFS: logNum(d.predictedCFS, 0),
        bin: x.bin ?? d.flowBin ?? null,
        st: x.st ?? d.flowState ?? null
    };
    if (x.delayMin !== undefined) rec.delayMin = logNum(x.delayMin, 0);
    if (x.ageH !== undefined) rec.ageH = logNum(x.ageH, 1);
    if (x.delFailed !== undefined) rec.delFailed = !!x.delFailed;
    if (x.claimErr !== undefined) rec.claimErr = logStr(x.claimErr, 120);
    if (x.actualCFS === undefined) return rec;   // non-claimed fates stop here (about 0.4 KB)

    Object.assign(rec, {
        corrApplied: logNum(x.corrApplied, 0),
        actualCFS: logNum(x.actualCFS, 0),
        lfAtPred: logNum(x.lfAtPred, 0),
        errRawCFS: logNum(x.errRawCFS, 1),
        errPctRaw: logNum(x.errPctRaw, 2),
        errPctCorr: logNum(x.errPctCorr, 2),
        actualT: logEpoch(x.actualT),
        actualStageT: logEpoch(x.actualStageT),
        rawStage: logNum(x.rawStage, 2),
        predStage: logNum(x.predStage, 2),
        actualStage: logNum(x.actualStage, 2),
        errStage: logNum(x.errStage, 2),
        hard: !!x.hard, soft: !!x.soft,
        hardScore: logNum(x.hardScore, 0), softScore: logNum(x.softScore, 0),
        flags: Array.isArray(x.flags) ? x.flags.map(f => logStr(f, 200)) : [],
        z: logNum(x.z, 2),
        learned: !!x.learned,
        binReadFailed: !!x.binReadFailed,
        binWriteFailed: !!x.binWriteFailed,
        stageBinWriteFailedKey: x.stageBinWriteFailedKey ?? null,
        accuracyCounted: !!x.accuracyCounted,
        binBefore: bin(x.binBefore),
        binAfter: x.binAfter ? logClone(x.binAfter) : null,
        stage: stage ? { key: stage.key ?? null, before: bin(stage.before), after: stage.after ? logClone(stage.after) : null } : null,
        ceilBound: x.ceilBound ?? null,
        efDiv: logNum(x.efDiv, 4), divActive: x.divActive ?? null,
        lfResActive: x.lfResActive ?? null, lfResErr: logNum(x.lfResErr, 1),
        tC: logNum(x.tC, 1),
        pairStored: x.pairStored ?? null
    });
    if (x.lb) rec.lb = logClone(x.lb);
    return rec;
}

// Records the validation_log row for one terminal fate. No-op when logCtx is null. Never throws and
// never alters the caller's control flow. `getExtras` is a thunk so even building the extras is
// inside the try. The ROW is built here, at the moment of the fate, from values already computed.
// With `logCtx.defer` (the handler sets it) the row is only queued, and written by
// flushDeferredLogs after the success ping: a hung log write then cannot delay the estimate, the
// learning writes or the ping. No log I/O happens before the ping; stored values are identical up
// to normal CPU jitter in wall-clock fields (building a record costs microseconds).
// Without `defer` (unit tests) it is written at once.
async function logValidationFate(client, logCtx, outcome, pred, valAtMs, getExtras) {
    if (!logCtx) return;
    try {
        const rec = buildValidationRecord(outcome, pred, valAtMs, getExtras ? getExtras() : {});
        const idPart = pred && pred.id != null ? pred.id : 'replaced';
        const item = { gaugeId: `${rec.valAt}_${idPart}`, rec, meta: { predTs: rec.predTs, outcome } };
        if (logCtx.defer) {
            (logCtx.queue = logCtx.queue || []).push(item);
            return;
        }
        await writeLogRow(client, 'validation_log', item.gaugeId, rec, logCtx.budget, 'general', item.meta);
    } catch (e) {
        try { logCtx.budget.noteFailure('validation_log', 'error', { predTs: pred?.data?.timestamp ?? null, msg: logStr(e?.message, 100) }); } catch (_) { /* never throws */ }
    }
}

// Writes the queued validation_log rows (general pool). Never throws. Rows that cannot be written
// (pool spent, timeout, error) are recorded on the budget and so appear in tick_log.aux.logFail.
async function flushDeferredLogs(client, logCtx) {
    try {
        const queue = (logCtx && logCtx.queue) || [];
        logCtx.queue = [];
        for (const item of queue) {
            await writeLogRow(client, 'validation_log', item.gaugeId, item.rec, logCtx.budget, 'general', item.meta);
        }
    } catch (e) { /* never throws */ }
}

/**
 * Pure. Builds the daily bin_snapshot record from the gf_correction_bin rows and the leaderboard.
 * @param {Array<{gauge_id: string, data: Object}>} binRows
 */
function buildBinSnapshot(binRows, leaderboard, key) {
    const bins = {};
    for (const r of binRows || []) {
        const b = r.data || {};
        const st = binStatsOf(b);
        bins[r.gauge_id] = {
            n: st ? st.n : null,
            ema: logNum(b.emaMeanError ?? null, 3),
            mean: logNum(b.meanError, 3),
            sum: logNum(b.sumError, 3),
            sumSq: logNum(b.sumErrorSq, 1),
            sd: st ? st.sd : null
        };
    }
    return { v: LOG_SCHEMA, ver: SERVER_VERSION, commit: logCommit(), key, bins, lb: logClone(leaderboard) };
}

// Daily snapshot. Hour 3 UTC attempts it; hours 4 and 5 check the day's row first and write only if
// missing. Returns a status string for tick_log.aux. Never throws.
async function runBinSnapshot(client, budget, nowMs) {
    try {
        const d = new Date(nowMs);
        const hour = d.getUTCHours();
        if (!SNAPSHOT_HOURS_UTC.includes(hour)) return 'not_due';
        const key = `${d.toISOString().slice(0, 10)}T03:00:00.000Z`;
        if (hour !== SNAPSHOT_HOURS_UTC[0]) {
            const chk = await timedLogCall(budget, 'general', () => client.from(OBS_TABLE).select('id')
                .eq('observation_type', 'bin_snapshot').eq('gauge_id', key).limit(1));
            if (!chk.ok) { budget.noteFailure('bin_snapshot', chk.reason); return `check_${chk.reason}`; }
            if (chk.value?.error) { budget.noteFailure('bin_snapshot', 'error', { msg: logStr(chk.value.error.message, 100) }); return 'check_error'; }
            if (Array.isArray(chk.value?.data) && chk.value.data.length > 0) return 'exists';
        }
        const binsRead = await timedLogCall(budget, 'general', () => getObsRows(client, 'gf_correction_bin', { columns: 'gauge_id, data' }));
        if (!binsRead.ok) { budget.noteFailure('bin_snapshot', binsRead.reason); return `read_${binsRead.reason}`; }
        if (binsRead.value?.error) { budget.noteFailure('bin_snapshot', 'error', { msg: logStr(binsRead.value.error.message, 100) }); return 'read_error'; }
        const rows = binsRead.value?.data || [];
        if (rows.length === 0) return 'no_bins';
        const lbRead = await timedLogCall(budget, 'general', () => getObs(client, 'shadow_leaderboard', 'system'));
        if (!lbRead.ok) { budget.noteFailure('bin_snapshot', lbRead.reason); return `read_${lbRead.reason}`; }
        const rec = buildBinSnapshot(rows, lbRead.value, key);
        const w = await writeLogRow(client, 'bin_snapshot', key, rec, budget, 'general');
        return w.ok ? (w.reason === 'dup' ? 'dup' : 'written') : w.reason;
    } catch (e) {
        return 'threw';
    }
}

/**
 * Bounded retention prune for ONE of the three append-only log types. Selects at most 100 ids older
 * than the cutoff, then deletes exactly those ids with the type predicate repeated. Never touches any
 * other observation_type. Never throws.
 * @param {Object} client
 * @param {string} type - must be a key of LOG_RETENTION_DAYS.
 * @param {{nowMs?: number, days?: number, budget?: LogBudget, pool?: string, deadline?: number}} [opts]
 * @returns {Promise<{cand: number, deleted: number, error?: string}>}
 */
async function pruneLogType(client, type, opts = {}) {
    try {
        if (!Object.hasOwn(LOG_RETENTION_DAYS, type)) return { cand: 0, deleted: 0, error: 'type_not_allowed' };
        const nowMs = opts.nowMs ?? Date.now();
        const days = opts.days ?? LOG_RETENTION_DAYS[type];
        const budget = opts.budget || new LogBudget();
        const pool = opts.pool || 'general';       // v39.15: optional pool and deadline; defaults unchanged
        const deadline = opts.deadline;
        const cutoffMs = nowMs - days * 86400000;
        if (!Number.isFinite(cutoffMs) || cutoffMs > nowMs - PRUNE_FLOOR_DAYS * 86400000) {
            return { cand: 0, deleted: 0, error: 'cutoff_refused' };
        }
        const cutoff = new Date(cutoffMs).toISOString();
        const sel = await timedLogCall(budget, pool, () => client.from(OBS_TABLE).select('id')
            .eq('observation_type', type).lt('gauge_id', cutoff).order('gauge_id').limit(PRUNE_BATCH), deadline);
        if (!sel.ok) { budget.noteFailure(`prune_${type}`, sel.reason); return { cand: 0, deleted: 0, error: `select_${sel.reason}` }; }
        if (sel.value?.error) { budget.noteFailure(`prune_${type}`, 'error', { msg: logStr(sel.value.error.message, 100) }); return { cand: 0, deleted: 0, error: 'select_error' }; }
        const ids = (sel.value?.data || []).map(r => r.id).filter(id => id != null).slice(0, PRUNE_BATCH);
        if (ids.length === 0) return { cand: 0, deleted: 0 };
        const del = await timedLogCall(budget, pool, () => client.from(OBS_TABLE).delete()
            .eq('observation_type', type).in('id', ids).select('id'), deadline);
        if (!del.ok) { budget.noteFailure(`prune_${type}`, del.reason); return { cand: ids.length, deleted: 0, error: `delete_${del.reason}` }; }
        if (del.value?.error) { budget.noteFailure(`prune_${type}`, 'error', { msg: logStr(del.value.error.message, 100) }); return { cand: ids.length, deleted: 0, error: 'delete_error' }; }
        // FM-2: report what the server says it removed, not what was requested.
        const deletedN = Array.isArray(del.value?.data) ? del.value.data.length : 0;
        return { cand: ids.length, deleted: deletedN };
    } catch (e) {
        return { cand: 0, deleted: 0, error: 'threw' };
    }
}

// Housekeeping after the success ping: snapshot (hours 3-5), prune (hour 3 only). Never throws.
async function runLogHousekeeping(client, budget, nowMs) {
    const aux = {};
    try {
        aux.snapshot = await runBinSnapshot(client, budget, nowMs);
        if (new Date(nowMs).getUTCHours() === SNAPSHOT_HOURS_UTC[0]) {
            aux.prune = {};
            for (const type of ['tick_log', 'validation_log', 'bin_snapshot']) {
                aux.prune[type] = await pruneLogType(client, type, { nowMs, budget });
            }
        }
    } catch (e) {
        aux.error = logMsg(e?.message, 100);
    }
    return aux;
}

// Why a tick made no prediction, from the same inputs makeGFPrediction tests.
function noPredictionWhy(criticalIce, usgsData) {
    if (criticalIce) return 'ice_skip';
    const d = usgsData && usgsData.data, gg = usgsData && usgsData.gauges;
    if (d && gg && (!d[gg.lf]?.q || !d[gg.por]?.q)) return 'null_lf_or_por';
    return 'no_prediction_unknown';
}

// Builds and writes the tick row (tick pool), then flushes log_health. Never throws.
async function finalizeTick(client, budget, ctx, tickStartMs, o) {
    try {
        ctx.aux = { ...(ctx.aux || {}), logFail: budget.fails.slice(0, LOG_FAIL_LIST_MAX), logFailTotal: budget.fails.length };
        await flushLogHealth(client, budget);
        const rec = buildTickRecord(ctx, tickStartMs, { ...o, ms: Date.now() - tickStartMs });
        const w = await writeLogRow(client, 'tick_log', rec.at, rec, budget, 'tick');
        if (!w.ok) await flushLogHealth(client, budget);
        return w;
    } catch (e) {
        console.warn('⚠️ tick log failed (non-fatal):', e?.message || e);
        return { ok: false, reason: 'error' };
    }
}


// ─────────────────────────────────────────────────────────────────────────────────────────────
// v39.15: the Weather Service forecast archive (`nws_fc`). OBSERVATION ONLY. Once an hour, after the
// success ping, the job asks the Weather Service for its river forecast at Little Falls (BRKM2) and
// Point of Rocks (PORM2) and keeps the answer as one row. Nothing here is read by the estimate, the
// learning or the scoring. Every new call ends by tickStart + 25 s or is not made. NWS_ARCHIVE=off
// turns off the request, the write, the extra health flush and the nws_fc prune.
// Plan: analysis/forecast-archive-plan-2026-11-24.md (version 2) and its PLAN_AUDIT.
// ─────────────────────────────────────────────────────────────────────────────────────────────

// Same path list as the browser (src/estimation/nws.js parseNWSForecast), so a shape change hits both alike.
function nwsArrayOf(json) {
    const paths = [
        json?.forecast?.data,
        json?.data,
        json?.forecast,
        json?.data?.forecast?.data,
        json?.data?.forecast,
        json?.stageflow?.forecast?.data,
        json?.stageflow?.forecast
    ];
    for (const p of paths) {
        if (Array.isArray(p) && p.length > 0) return p;
    }
    return null;
}

function nwsEpoch(v) {
    if (!v) return null;
    const t = new Date(v).getTime();
    return Number.isFinite(t) ? t : null;
}
function nwsVal(v) {
    if (typeof v === 'number') return Number.isFinite(v) ? v : null;
    if (typeof v === 'string') return v.slice(0, 24);
    return null;
}

/**
 * Pure. Reads one parsed answer into the archive fields. Every point is kept in order as
 * [validTime epoch ms or null, primary, secondary]; the time is `validTime` only (the rule the page's
 * forecast code uses), null when absent or unparseable. Returns {why:'shape'} when there is no array.
 */
function parseNwsForecastBody(json) {
    try {
        const arr = nwsArrayOf(json);
        if (!arr) return { why: 'shape' };
        let gen = null;
        const pts = [];
        for (const p of arr.slice(0, NWS_PTS_MAX)) {
            if (p === null || typeof p !== 'object') { pts.push([null, null, null]); continue; }
            pts.push([nwsEpoch(p.validTime), nwsVal(p.primary), nwsVal(p.secondary)]);
        }
        for (const p of arr) {
            const g = (p && typeof p === 'object') ? nwsEpoch(p.generatedTime) : null;
            if (g !== null && (gen === null || g > gen)) gen = g;
        }
        const out = {
            why: null,
            iss: nwsEpoch(json?.issuedTime ?? json?.forecast?.issuedTime),
            gen,
            u: logStr(json?.secondaryUnits || json?.forecast?.secondaryUnits, 16),
            pu: logStr(json?.primaryUnits || json?.forecast?.primaryUnits, 16),
            pedts: logStr(json?.pedts || json?.forecast?.pedts, 16),
            n: pts.length,
            pts
        };
        if (arr.length > pts.length) out.nAll = arr.length;
        return out;
    } catch (_) {
        return { why: 'shape' };
    }
}

// Result shape the row builder accepts, with both gauges carrying `why`. Calls no clock.
function nwsFallback(why) {
    const g = {};
    for (const [site, lid] of Object.entries(NWS_ARCHIVE_GAUGES)) g[lid] = { site, http: null, why, ms: null };
    return { ft: null, ms: null, g };
}

/**
 * One GET and one bounded body read for one gauge. Writes into `rec` as it learns things. Never rejects
 * (the caller also attaches a catch). Body bound: a stream reader with a byte counter; content-length is
 * only a hint.
 */
async function nwsFetchOne(lid, signal, rec) {
    const response = await fetch(NWS_BASE_URL + lid + '/stageflow/forecast', { signal });
    rec.http = response.status;
    if (!response.ok) { rec.why = 'http_error'; return; }
    const reader = response.body && typeof response.body.getReader === 'function' ? response.body.getReader() : null;
    if (!reader) { rec.why = 'shape'; return; }
    const cancel = () => { try { const c = reader.cancel(); if (c && c.catch) c.catch(() => {}); } catch (_) { /* nothing to cancel */ } };
    let hint = NaN;
    try { hint = Number(response.headers && response.headers.get && response.headers.get('content-length')); } catch (_) { /* hint only */ }
    if (Number.isFinite(hint) && hint > NWS_BODY_MAX) { cancel(); rec.why = 'shape'; return; }
    const chunks = [];
    let total = 0;
    for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        total += (value && value.byteLength) || 0;
        if (total > NWS_BODY_MAX) {
            cancel();
            rec.why = 'shape';
            rec.rawHead = logMsg(Buffer.concat(chunks).subarray(0, 1000).toString('utf8'), 1000);
            return;
        }
        chunks.push(Buffer.from(value));
    }
    const text = Buffer.concat(chunks).toString('utf8');
    let json;
    try { json = JSON.parse(text); } catch (_) {
        rec.why = 'parse_error';
        rec.rawHead = logMsg(text, 1000);
        return;
    }
    const parsed = parseNwsForecastBody(json);
    if (parsed.why) { rec.why = parsed.why; rec.rawHead = logMsg(text, 1000); return; }
    rec.parsed = parsed;
}

/**
 * Starts both requests together, under ONE real timer and ONE abort controller, capped at
 * NWS_CALL_CAP_MS (5000 ms) when a full log write (NWS_WRITE_RESERVE_MS) still fits before tickStart + 25 s
 * after it; with less time the longest wait that leaves that room, never below min(NWS_CALL_CAP_LATE_MS
 * (2000 ms), time left). `async`, so any throw becomes a rejection.
 * A gauge that finished before the timer keeps its result; the other gets why 'timeout'.
 * @returns {Promise<{ft:number, ms:number, g:Object}>}
 */
async function fetchNwsArchive(tickStartMs, callAt) {
    const ft = (typeof callAt === 'number') ? callAt : Date.now();
    const out = { ft, ms: null, g: {} };
    const recs = {};
    for (const [site, lid] of Object.entries(NWS_ARCHIVE_GAUGES)) recs[lid] = { site, http: null, why: null, ms: null };
    // v39.16: 5 s when a full log write still fits after it; with less time, the longest wait that leaves
    // that room, never less than the rule before v39.16 (2 s, or the time left below 2 s).
    const left = tickStartMs + NEW_LOG_DEADLINE_MS - ft;
    const cap = Math.min(NWS_CALL_CAP_MS, Math.max(left - NWS_WRITE_RESERVE_MS, Math.min(NWS_CALL_CAP_LATE_MS, left)));
    if (!(cap > 0)) {
        for (const lid of Object.keys(recs)) { recs[lid].why = 'late_skip'; recs[lid].ms = 0; }
        out.ms = 0; out.g = recs;
        return out;
    }
    const controller = new AbortController();
    let timer;
    const finished = {};
    const work = Promise.all(Object.keys(recs).map(lid => {
        const rec = { ...recs[lid] };
        recs[lid] = rec;
        const t0 = Date.now();
        return nwsFetchOne(lid, controller.signal, rec)
            .catch(() => { rec.why = 'fetch_error'; })
            .then(() => { rec.ms = Date.now() - t0; finished[lid] = true; });
    }));
    const timeout = new Promise(resolve => { timer = setTimeout(() => resolve('timeout'), cap); });
    try {
        const r = await Promise.race([work, timeout]);
        if (r === 'timeout') { try { controller.abort(); } catch (_) { /* nothing to abort */ } }
    } finally {
        clearTimeout(timer);
    }
    // Snapshot now: a late worker must not change what is stored.
    for (const [lid, rec] of Object.entries(recs)) {
        if (finished[lid]) {
            const c = { ...rec };
            if (c.parsed) c.parsed = { ...c.parsed };
            out.g[lid] = c;
        } else {
            out.g[lid] = { site: rec.site, http: rec.http ?? null, why: 'timeout', ms: cap };
        }
    }
    out.ms = Date.now() - ft;
    return out;
}

// Primitive copies of the tick's own numbers, rounded exactly as tick_log rounds them. Reads only.
function nwsFcInputs(usgsData, prediction) {
    const d = usgsData?.data, gg = usgsData?.gauges;
    const lf = d?.[gg?.lf], por = d?.[gg?.por];
    return {
        lfq: logNum(lf?.q), lfT: logEpoch(lf?.qTime),
        porq: logNum(por?.q), porT: logEpoch(por?.qTime),
        fin: logNum(prediction?.predictedCFS, 0),
        out: prediction ? 'predicted' : 'no_prediction'
    };
}

/** Pure. Builds the nws_fc row. Never mutates its inputs. */
function buildNwsFcRecord(nws, inp, tickStartMs) {
    const n = nws || nwsFallback('internal_error');
    const i = inp || {};
    const g = {};
    for (const [site, lid] of Object.entries(NWS_ARCHIVE_GAUGES)) {
        const r = (n.g && n.g[lid]) || { site, http: null, why: 'internal_error', ms: null };
        const p = r.parsed || null;
        const e = {
            site, http: logEpoch(r.http), why: r.why ?? null, ms: logEpoch(r.ms)
        };
        if (p) {
            e.iss = p.iss ?? null; e.gen = p.gen ?? null;
            e.u = p.u ?? null; e.pu = p.pu ?? null; e.pedts = p.pedts ?? null;
            e.n = p.n;
            if (p.nAll !== undefined) e.nAll = p.nAll;
            e.sig = nodeCrypto.createHash('sha1').update(JSON.stringify(p.pts)).digest('hex').slice(0, 8);
            e.pts = p.pts.map(x => x.slice());
        }
        if ((r.why === 'shape' || r.why === 'parse_error') && r.rawHead != null) e.rawHead = logMsg(r.rawHead, 1000);
        g[lid] = e;
    }
    return {
        v: FC_LOG_SCHEMA,
        ver: SERVER_VERSION,
        at: new Date(tickStartMs).toISOString(),
        ft: logEpoch(n.ft),
        ms: logEpoch(n.ms),
        in: {
            lfq: logNum(i.lfq), lfT: logEpoch(i.lfT), porq: logNum(i.porq), porT: logEpoch(i.porT),
            fin: logNum(i.fin, 0), out: i.out === 'predicted' ? 'predicted' : 'no_prediction'
        },
        g
    };
}

// Test seam: the handler calls these through this object so a test can make them throw.
const nwsHooks = { fetchNwsArchive, buildNwsFcRecord };

exports._test = {
    usgsRequest, fetchNewIvJson, pubOf,
    validateUSGSResponse, fetchWithTimeout, fetchWaterTemp,
    fetchUSGSData, getPoRFromHistory, estimateLFStage, makeGFPrediction,
    scoreShadowPredictions, storePrediction, validatePendingPredictions,
    shadowLFFeedback, shadowOnlineRegression, shadowKalman,
    runServerShadowModels, loadShadowModelState, saveShadowModelState,
    computeRunHealth,
    updateLfResidualAdvisory,
    validateForecastPredictions, FORECAST_STALE_MAX_AGE_HRS,
    // v39.2 (A3) audit logging
    SERVER_VERSION, LOG_SCHEMA, LOG_RETENTION_DAYS,
    LogBudget, writeLogRow, flushLogHealth, timedLogCall,
    buildTickRecord, buildValidationRecord, buildBinSnapshot,
    runBinSnapshot, pruneLogType, runLogHousekeeping, finalizeTick, noPredictionWhy, flushDeferredLogs,
    storeValidationPair, binStatsOf,
    // v39.6 (A5, A8)
    fetchDifficultRun, parseDifficultRun, attachDr, compactSeries, efTrendOfTail,
    confidenceLabel, downgradeLabel, shownLabel, buildConf, cleanDr, DR_URL, DR_CAP_MS, DR_LATE_SKIP_MS,
    // v39.15 forecast archive
    FC_LOG_SCHEMA, NWS_ARCHIVE_GAUGES, NEW_LOG_DEADLINE_MS, NWS_CALL_CAP_MS, NWS_WRITE_RESERVE_MS, NWS_CALL_CAP_LATE_MS, NWS_BODY_MAX, NWS_ARCH_POOL_MS,
    parseNwsForecastBody, fetchNwsArchive, buildNwsFcRecord, nwsFcInputs, nwsFallback, nwsHooks,
};

/**
 * Netlify scheduled-function entry point (hourly cron). Fetches USGS data and water temp, stores PoR history, validates pending nowcast and 48h forecast predictions (skipping learning when PoR/LF are ice-affected), makes and stores a new prediction with attached shadow models, records GF history, updates run health, and pings healthchecks.io on success/failure.
 * @param {Object} event - Netlify function event (unused).
 * @param {Object} context - Netlify function context (unused).
 * @returns {Promise<{statusCode: number, body: string}>} 200 with a JSON run summary on success; 500 when Supabase is unconfigured or the run throws (with a JSON error body).
 */
// Main handler
exports.handler = async (event, context) => {
    console.log('=== Scheduled Update Starting ===');
    console.log('Time:', new Date().toISOString());

    const client = getSupabase();
    if (!client) {
        console.error('Supabase not configured');
        return { statusCode: 500, body: 'Supabase not configured' };
    }

    // v39.2 (A3): audit-log context, declared BEFORE the try so the catch block can use it. This is
    // observation only: filled as the run progresses, read only by the log builders.
    // (The pre-try 'Supabase not configured' return above cannot be logged: there is no client.)
    const tickStartMs = Date.now();
    const tickCtx = { stage: 'fetch' };
    const logBudget = new LogBudget();
    const logCtx = { budget: logBudget, defer: true, queue: [] };

    try {
        // v37.15 (F2): run-start marker for the LF-residual concurrent-write skip-guard (5c).
        const runStartMs = Date.now();

        // 1. Fetch USGS data and water temperature in parallel
        console.log('Fetching USGS data and water temperature...');
        const tempOut = {};   // A3: receives the water-temperature reading time
        const usgsMeta = {};  // v39.11: log-only source label, publish times, unknown qualifier codes
        tickCtx.usgsMeta = usgsMeta;
        const [usgsData, waterTempC] = await Promise.all([
            fetchUSGSData(usgsMeta),
            fetchWaterTemp(tempOut)
        ]);
        tickCtx.usgsData = usgsData;
        tickCtx.waterTempC = waterTempC;
        tickCtx.tempT = tempOut.t ?? null;
        if (!usgsData) {
            // Throw (don't early-return) so the failure flows into the catch block's healthchecks
            // /fail ping — an early return here pinged neither success nor /fail, making a USGS-fetch
            // stall invisible to monitoring (it masked a ~2h outage on 2026-06-18). (Tier 2 #5)
            throw new Error('Failed to fetch USGS data');
        }
        console.log('USGS data fetched successfully');

        // 2. Store PoR history
        console.log('Storing PoR history...');
        tickCtx.stage = 'store_history';
        const porHistory = usgsData.data[usgsData.gauges.por]?.history || [];
        const porStored = await storePoRHistory(client, porHistory);
        if (!porStored) console.warn('⚠️ PoR history write failed — predictions may use incomplete history');

        // 3. Load stored PoR history for time-shifting
        const storedHistory = await getObs(client, 'por_history', 'system');

        const fullHistory = storedHistory?.readings || porHistory;
        tickCtx.fullHistory = fullHistory;

        // Check if critical gauges are ice-affected (PoR, LF, or EF missing)
        const porIce = usgsData.data[usgsData.gauges.por]?.iceAffected;
        const lfIce = usgsData.data[usgsData.gauges.lf]?.iceAffected;
        const efMissing = !usgsData.data[usgsData.gauges.ef]?.h;
        if (efMissing) {
            // EF is optional cross-check only — predictions fall back to PoR-only (makeGFPrediction handles this)
            console.warn('⚠️ EF stage unavailable — predictions will use PoR-only (no ensemble blending)');
        }

        // Only PoR/LF ice suspends learning; EF absence is non-blocking
        const criticalIce = porIce || lfIce;
        tickCtx.ice = { lf: !!lfIce, por: !!porIce, efMiss: efMissing };

        if (criticalIce) {
            console.log(`🧊 Critical gauge ice — skipping learning & validation (PoR ice: ${!!porIce}, LF ice: ${!!lfIce})`);
        }

        // 4. Validate pending predictions (skip if critical gauges ice-affected)
        let validated = 0, cleaned = 0;
        // v37.15: pairs feed the LF-residual advisory (step 5c). `|| []` also covers the
        // function's bare-0 early returns (no LF / out-of-range / no pending) and the ice skip.
        let lfPairs = [];
        tickCtx.stage = 'validate';
        if (!criticalIce) {
            console.log('Checking pending predictions...');
            const validationResult = await validatePendingPredictions(client, usgsData, waterTempC, logCtx);
            validated = validationResult.validated || 0;
            cleaned = validationResult.cleaned || 0;
            lfPairs = validationResult.pairs || [];
            console.log(`Validated ${validated} predictions, cleaned ${cleaned} stale`);
        }
        tickCtx.val = { n: validated, cleaned };

        // 4b. Validate pending 48h forecast predictions (skip if critical gauges ice-affected)
        let forecastValidation = { validated: 0, cleaned: 0 };
        if (!criticalIce) {
            console.log('Checking pending forecast predictions...');
            try {
                forecastValidation = await validateForecastPredictions(client, usgsData);
                console.log(`Validated ${forecastValidation.validated || 0} forecast predictions`);
            } catch (e) {
                console.error('Forecast validation error (non-fatal):', e);
            }
        }

        // 5. Make new prediction (skip if critical gauges ice-affected)
        let prediction = null;
        tickCtx.stage = 'predict';
        if (!criticalIce) {
            console.log('Making new prediction...');
            const correctionBins = await loadCorrectionBins(client);
            const trace = {};   // A3: write-only audit out-parameter; never read by the model
            tickCtx.trace = trace;
            prediction = makeGFPrediction(usgsData, fullHistory, waterTempC, correctionBins, trace);
            tickCtx.prediction = prediction;
        }

        // 5b. EF divergence advisory state — EVERY cycle, prediction or not (v37.13, plan §1/F10):
        // with no prediction the window still trims and the state decays to inactive rather than
        // freezing active. Display-only honesty signal (v38 gate FAIL fallback); never feeds the
        // estimate or learning; non-fatal by construction.
        let divergenceState = null;
        try {
            const prevDivergence = await getObs(client, 'ef_divergence', 'state');
            divergenceState = updateEfDivergenceState(prevDivergence, {
                nowMs: Date.now(),
                efEstimateCFS: prediction?.efEstimateCFS ?? null,
                porEstimateCFS: prediction?.porEstimateCFS ?? null,
                efReadingMs: usgsData.data[usgsData.gauges.ef]?.hTime ?? null,
                waterTempC,
                lfCFS: usgsData.data[usgsData.gauges.lf]?.q ?? null
            });
            const { error: divErr } = await upsertObs(client, 'ef_divergence', 'state', divergenceState);
            if (divErr) console.warn('⚠️ EF divergence state write failed (non-fatal):', divErr.message);
            else if (divergenceState.active) console.log(`⚠️ EF divergence ADVISORY active: D̄=${divergenceState.dbar}`);

            // v37.14: on deactivation, emit the completed firing as an append-only episode row —
            // duty/flow-regime documentation (validation-history stamps only live 7 days).
            if (prevDivergence?.active && !divergenceState.active && prevDivergence.episode) {
                const ep = prevDivergence.episode;
                const { error: epErr } = await insertObs(client, 'ef_divergence_episode', `${Date.now()}`, {
                    ...ep,
                    endedAt: divergenceState.updatedAt,
                    meanDbar: ep.cycles > 0 ? Math.round((ep.sumDbar / ep.cycles) * 10000) / 10000 : null
                });
                if (epErr) console.warn('⚠️ EF divergence episode log failed (non-fatal):', epErr.message);
                else console.log(`📒 EF divergence episode logged: ${ep.cycles} cycles, peak D̄=${ep.peakDbar}, LF ${ep.minLF}–${ep.maxLF}`);
            }
        } catch (e) {
            console.warn('⚠️ EF divergence state update threw (non-fatal):', e?.message || e);
        }

        // 5c. LF-residual advisory state — EVERY cycle, prediction or not (v37.15, plan §1):
        // the model's own validated scorecard; catches below-EF ungauged inflow the EF
        // detector is structurally blind to. Display-only honesty signal; never feeds the
        // estimate or learning; non-fatal by construction (the helper never throws).
        const lfResidualState = await updateLfResidualAdvisory(client, {
            runStartMs,
            pairs: lfPairs,
            lfCFS: usgsData.data[usgsData.gauges.lf]?.q ?? null
        });
        // A3: banner state in force this tick (present on no-prediction ticks too).
        tickCtx.adv = {
            dbar: divergenceState ? divergenceState.dbar : null,
            ef: divergenceState ? divergenceState.active : null,
            lfr: lfResidualState ? lfResidualState.active : null,
            lfe: lfResidualState ? lfResidualState.lastErrPct : null
        };
        tickCtx.stage = 'store';

        if (!criticalIce) {
            if (prediction) {
                // Stamp the advisory state onto the prediction (flows into the pending row and,
                // at validation, into the validation-history / validation_failure entries).
                if (divergenceState) {
                    prediction.efDivergence = divergenceState.dbar;
                    prediction.divergenceActive = divergenceState.active;
                }
                if (lfResidualState) {
                    prediction.lfResidualActive = lfResidualState.active;
                    prediction.lfResidualLastErrPct = lfResidualState.lastErrPct;
                }
                // Run server-side shadow models and attach before storing.
                // Shadows are RAW-model variants — seed them off the raw final (rawFinalCFS), NOT the
                // corrected predictedCFS, so their operating point is unchanged by the v36.0 cutover.
                try {
                    const shadowState = await loadShadowModelState(client);
                    const porRiseRate = getPoRRiseRateFromHistory(fullHistory);
                    const shadowResults = runServerShadowModels(
                        prediction.rawFinalCFS, usgsData, prediction, porRiseRate, shadowState
                    );
                    prediction.shadowModels = shadowResults;
                    await saveShadowModelState(client, shadowState);
                    console.log(`🏇 Server shadow: LF=${shadowResults.lfFeedback}, Reg=${shadowResults.onlineRegression}, Kal=${shadowResults.kalman}`);
                } catch (e) {
                    console.warn('Shadow model execution failed (non-fatal):', e.message);
                }

                tickCtx.slot = await storePrediction(client, prediction, logCtx);
                console.log(`📊 New prediction: ${prediction.predictedCFS} cfs (${prediction.flowBin}, ${prediction.flowState})`);

                // Store GF estimate in rolling 24h history for graph display
                // This ensures the history line is continuous even when no browser is open
                await storeGFHistory(client, prediction);
            }
        }

        // 6. Update run health (every run, regardless of prediction/ice outcome)
        await updateRunHealth(client);

        // 7. Log summary
        const summary = {
            timestamp: new Date().toISOString(),
            porCFS: usgsData.data[usgsData.gauges.por]?.q,
            lfCFS: usgsData.data[usgsData.gauges.lf]?.q,
            efStage: usgsData.data[usgsData.gauges.ef]?.h,
            waterTempC: waterTempC,                        // Water temp for EF model
            efModelType: prediction?.efModelType || null,  // 'cold' or 'default'
            iceAffected: criticalIce ? { por: !!porIce, lf: !!lfIce, efMissing } : false,
            learningSuspended: criticalIce,
            porHistoryCount: fullHistory.length,
            predictionsValidated: validated,
            predictionsCleaned: cleaned,
            forecastsValidated: forecastValidation.validated || 0,
            forecastsCleaned: forecastValidation.cleaned || 0,
            newPrediction: prediction ? {
                cfs: prediction.predictedCFS,
                flowBin: prediction.flowBin,
                flowState: prediction.flowState,
                validationDue: prediction.validationDue
            } : null
        };

        console.log('=== Scheduled Update Complete ===');
        console.log(JSON.stringify(summary, null, 2));

        // Heartbeat ping — tells healthchecks.io "cron ran successfully"
        if (process.env.HEALTHCHECKS_PING_URL) {
            try {
                await fetch(process.env.HEALTHCHECKS_PING_URL, {
                    signal: AbortSignal.timeout(5000)
                });
            } catch (pingErr) {
                console.warn('Healthchecks ping failed (non-fatal):', pingErr.message);
            }
        }

        // v39.15: start the Weather Service forecast archive request. After the ping, in its own try/catch.
        // The switch, the clock and the call are all inside the try; a synchronous throw, a rejection or
        // anything else gives a result with both gauges 'internal_error'. Awaited only after finalizeTick.
        let nwsOn = false;
        let nwsP = null;
        try {
            nwsOn = process.env.NWS_ARCHIVE !== 'off';
            if (nwsOn) {
                const callAt = Date.now();
                nwsP = Promise.resolve(nwsHooks.fetchNwsArchive(tickStartMs, callAt)).catch(() => nwsFallback('internal_error'));
            }
        } catch (_) {
            if (nwsOn) nwsP = Promise.resolve(nwsFallback('internal_error'));
        }

        // v39.6 (A5): the Difficult Run reading for the audit log. After the ping, in its OWN try/catch
        // (fetch and attach), so nothing here can reach the catch below, send a /fail ping or change the
        // status. Time-bounded (2 s) and skipped on a late tick. Never read by estimation or learning.
        try {
            const dr = await fetchDifficultRun(tickStartMs);
            tickCtx.dr = dr;
            attachDr(logCtx.queue, dr, tickStartMs);
        } catch (_) {
            try { if (!tickCtx.dr) tickCtx.dr = { q: null, t: null, at: null, ms: null, qual: [], why: 'internal_error', ageMin: null, tail: null }; } catch (__) { /* log-only */ }
        }

        // v39.2 (A3): housekeeping and the tick row run AFTER the success ping, so logging can never
        // delay monitoring. Every call is wrapped and time-bounded (3 s general + 3 s tick at most).
        // If the function limit hits in here, the ping has gone and the tick row is lost; the gap in
        // tick_log.at is the record.
        tickCtx.stage = 'housekeeping';
        await flushDeferredLogs(client, logCtx);   // validation_log rows queued during step 4
        tickCtx.aux = await runLogHousekeeping(client, logBudget, tickStartMs);
        await finalizeTick(client, logBudget, tickCtx, tickStartMs, {
            out: prediction ? 'predicted' : 'no_prediction',
            why: prediction ? null : noPredictionWhy(criticalIce, usgsData)
        });

        // v39.15: the archive row, AFTER the tick row, in its OWN try/catch so nothing here can reach the
        // catch below, send a /fail ping or change the status. Every call ends by tickStart + 25 s or is
        // skipped. A skipped write is NOT counted in log_health (the flush obeys the same deadline); it
        // shows only as a missing nws_fc key. Never read by estimation, learning or scoring.
        if (nwsOn) {
            try {
                const deadline = tickStartMs + NEW_LOG_DEADLINE_MS;
                const nws = await (nwsP || Promise.resolve(nwsFallback('internal_error')));
                let failed = false;
                let rec = null;
                try {
                    rec = nwsHooks.buildNwsFcRecord(nws, nwsFcInputs(usgsData, prediction), tickStartMs);
                } catch (e) {
                    failed = true;
                    try { logBudget.noteFailure('nws_fc', 'error', { msg: e?.message }); } catch (_) { /* log-only */ }
                }
                if (rec) {
                    const w = await writeLogRow(client, 'nws_fc', rec.at, rec, logBudget, 'arch', {}, deadline);
                    if (!w.ok) failed = true;
                }
                if (new Date(tickStartMs).getUTCHours() === SNAPSHOT_HOURS_UTC[0]) {
                    const pr = await pruneLogType(client, 'nws_fc', { nowMs: tickStartMs, budget: logBudget, deadline });
                    // A prune skipped only because the general pool is spent is not worth a health write.
                    if (pr && pr.error && !/_budget$/.test(pr.error)) failed = true;
                }
                if (failed) await flushLogHealth(client, logBudget, { pool: 'arch', deadline });
            } catch (_) { /* log-only: nothing here may change the run */ }
        }

        return {
            statusCode: 200,
            body: JSON.stringify(summary)
        };

    } catch (e) {
        console.error('Scheduled update error:', e);

        // Heartbeat failure ping — tells healthchecks.io "cron errored"
        if (process.env.HEALTHCHECKS_PING_URL) {
            try {
                await fetch(process.env.HEALTHCHECKS_PING_URL + '/fail', {
                    signal: AbortSignal.timeout(5000)
                });
            } catch (pingErr) {
                console.warn('Healthchecks fail-ping failed (non-fatal):', pingErr.message);
            }
        }

        // v39.2 (A3): the error row is written after the /fail ping. Never throws. Validation rows for
        // predictions already claimed before the throw are flushed first, so a late failure does not lose them.
        // A pending row that was claimed (deleted) when the throw happened would otherwise leave no fate row.
        if (logCtx.inflight) {
            const inf = logCtx.inflight;
            logCtx.inflight = null;
            await logValidationFate(client, logCtx, 'claimed_then_threw', inf.pred, Date.now(), () => ({
                delayMin: inf.delayMin, claimErr: logMsg(e?.message, 120)
            }));
        }
        await flushDeferredLogs(client, logCtx);
        await finalizeTick(client, logBudget, tickCtx, tickStartMs, {
            out: 'error',
            why: (tickCtx.stage === 'fetch' && e && e.message === 'Failed to fetch USGS data')
                ? 'usgs_fetch_failed' : (tickCtx.stage || 'unknown'),
            err: e
        });

        return {
            statusCode: 500,
            body: JSON.stringify({ error: e.message })
        };
    }
};
