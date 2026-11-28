// Part 3: November's scored estimates under the rules of before November (export A, bfb2da9) and under
// today's rules (export D, 56f0a4c). Exact, sequential, no network, no database.
//
// Usage: node part3_old_rules.mjs <EXPORTS_DIR> <WORK_DIR>
//   EXPORTS_DIR holds exp_A/ and exp_D/ (each from `git archive <commit> netlify/functions`, with a
//   read-only symlink node_modules -> the repository's node_modules so shared/model.js can require supabase-js).
//   WORK_DIR is analysis/version_review_2026-11-28 (reads data/raw/supabase/*.json, writes part3_*.csv and part3_results.json).
//
// What is loaded from the exports (by path, never re-typed):
//   A: netlify/functions/shared/model.js -> updateCorrectionBin (v37.20 rule: post-increment clamp, gate count>=10 after increment)
//   D: netlify/functions/shared/model.js -> updateCorrectionBin, classifyOutlier, isIcePlausible, estimateLFFlowFromStage,
//      buildCorrectionBins, applyGFCorrection (the correction chain; identical in A, shown by diff in part3_README.md)
// What is re-implemented (decision logic of validatePendingPredictions, which cannot be loaded because it is wired to the database):
//   D: scheduled-update.js@56f0a4c lines 146-271 (checks 1-5, flag determination)
//   A: scheduled-update.js@bfb2da9 lines 139-256 (checks 1-5, flag determination)
// What is stubbed: nothing is called that needs a database. Check 1 (Edwards Ferry) needs the Edwards Ferry stage at scoring,
//   which is NOT logged; its outcome is taken from the logged flag EF_DISCREPANCY (Check 1 is character-for-character the same
//   in A and D, so the logged D outcome is the A outcome). See part3_README.md.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import crypto from 'node:crypto';
const require = createRequire(import.meta.url);
const [,, EXP, WORK] = process.argv;
const pA = `${EXP}/exp_A/netlify/functions/shared/model.js`;
const pD = `${EXP}/exp_D/netlify/functions/shared/model.js`;
const A = require(pA), D = require(pD);
const md5 = p => crypto.createHash('md5').update(fs.readFileSync(p)).digest('hex');
const sha = p => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const RAW = `${WORK}/data/raw/supabase`;
const state = JSON.parse(fs.readFileSync(`${RAW}/state_rows.json`, 'utf8'));
const ticks = JSON.parse(fs.readFileSync(`${RAW}/tick_log.json`, 'utf8')).map(r => r.data).sort((a, b) => a.at < b.at ? -1 : 1);
const ofType = t => state.filter(r => r.observation_type === t);
const logNum = (x, d = 1) => (typeof x !== 'number' || !Number.isFinite(x)) ? null : Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
const log = [];
const out = { checks: {}, notes: [] };
const say = s => { log.push(s); console.log(s); };

// ---------- start state ----------
const snaps = ofType('bin_snapshot').sort((a, b) => a.gauge_id < b.gauge_id ? -1 : 1);
const snap0 = snaps[0];
const V = ofType('validation_log').map(r => r.data).sort((a, b) => a.valAt < b.valAt ? -1 : 1);
say(`start snapshot: ${snap0.gauge_id} (created_at ${snap0.created_at}); first scored estimate valAt ${V[0].valAt}; scored estimates ${V.length}`);
const mkCell = (s) => ({ count: s.n, sumError: s.sum, sumErrorSq: s.sumSq, meanError: s.sum / s.n, emaMeanError: s.ema });
const startCells = {};
for (const [k, s] of Object.entries(snap0.data.bins)) if (!k.startsWith('stage_')) startCells[k] = mkCell(s);
// Refine the 3-decimal EMA of cells whose first scored estimate was learned unclamped: invert
// ema_after = 0.3 * e + 0.7 * ema_before using the full-precision binAfter logged with that estimate.
const refinements = [];
{
    const seen = new Set();
    for (const d of V) {
        const key = `${d.bin}_${d.st}`;
        if (seen.has(key)) continue; seen.add(key);
        if (!d.learned) { refinements.push({ key, refined: false, why: 'first estimate in cell was not learned' }); continue; }
        if (d.soft) {   // soft-flagged first estimate: its soft_outlier_event row (if any) logs the full-precision pre-update EMA
            const ev = ofType('soft_outlier_event').find(r => r.data.predictionId === d.predId);
            if (ev && startCells[key]) { const eb = ev.data.emaBefore; refinements.push({ key, refined: true, source: 'soft_outlier_event.emaBefore', snapshotEma: startCells[key].emaMeanError, refinedEma: eb, diff: eb - startCells[key].emaMeanError });
                if (Math.abs(eb - startCells[key].emaMeanError) < 0.0006) startCells[key].emaMeanError = eb; }
            else refinements.push({ key, refined: false, why: 'first estimate in cell was soft-flagged (EF discrepancy, no soft_outlier_event row); snapshot 3-decimal EMA kept' });
            continue; }
        const e = d.rawCFS - d.actualCFS;
        const emaBefore = (d.binAfter.emaMeanError - 0.3 * e) / 0.7;
        const snapEma = startCells[key] ? startCells[key].emaMeanError : null;
        refinements.push({ key, refined: true, snapshotEma: snapEma, refinedEma: emaBefore, diff: snapEma === null ? null : emaBefore - snapEma });
        if (startCells[key] && Math.abs(emaBefore - snapEma) < 0.0006) startCells[key].emaMeanError = emaBefore;
        else if (!startCells[key]) refinements[refinements.length - 1].note = 'cell absent from snapshot (empty); not refined';
    }
}
out.refinements = refinements;
for (const r of refinements) say(`start-ema refinement ${r.key}: ${r.refined ? `snapshot ${r.snapshotEma} refined ${r.refinedEma} diff ${r.diff}` : r.why}`);
const clone = o => JSON.parse(JSON.stringify(o));

// ---------- decision logic ----------
const EFflag = d => (d.flags || []).find(f => f.startsWith('EF_DISCREPANCY')) || null;   // Check 1 input (EF stage not logged)
function decide(rules, d, bin) {
    const actualCFS = d.actualCFS, actualStage = d.actualStage, waterTempC = d.tC;
    const rawCFS = d.rawCFS;
    const errorCFS = rawCFS - actualCFS;
    const errorPercentRaw = (errorCFS / actualCFS) * 100;
    let hardScore = 0, softScore = 0; const flags = []; let zScore = null, isOutlier = false;
    // Check 1 (D 146-163 = A 139-156, identical): logged outcome
    const ef = EFflag(d); if (ef) { softScore += 2; flags.push(ef); }
    // Check 2 (D 165-175 = A 158-168, identical): recomputed
    if (actualStage && actualCFS) {
        const exp = D.estimateLFFlowFromStage(actualStage);
        if (exp > 0) { const disc = (exp - actualCFS) / actualCFS;
            if (disc > 0.35) { hardScore += 2; flags.push(`STAGE_DISCHARGE:expected=${Math.round(exp)},actual=${Math.round(actualCFS)},disc=${(disc * 100).toFixed(0)}%`); } }
    }
    // Check 3
    if (rules === 'D') {            // D 177-184: gated by ice plausibility (v37.21)
        const now = new Date(d.valAt).getTime();
        const ice = D.isIcePlausible(Number.isFinite(waterTempC) ? waterTempC : null, now);
        if (actualCFS < 1500 && actualStage > 2.45 && ice.plausible) {
            hardScore += 2; const tag = ice.basis === 'temp' ? `T=${waterTempC.toFixed(1)}C` : 'T=unknown(month)';
            flags.push(`LOW_FLOW_HIGH_STAGE:${Math.round(actualCFS)}cfs@${actualStage}ft,${tag}`);
        }
    } else {                         // A 170-174: no ice condition
        if (actualCFS < 1500 && actualStage > 2.45) { hardScore += 2; flags.push(`LOW_FLOW_HIGH_STAGE:${Math.round(actualCFS)}cfs@${actualStage}ft`); }
    }
    // Check 4 (D 186-191 = A 176-181, identical): raw error percent
    if (Math.abs(errorPercentRaw) > 50) { softScore += 1; flags.push(`LARGE_ERROR:${errorPercentRaw.toFixed(0)}%`); }
    // Check 5
    if (rules === 'D') {            // D 256-267: soft, EMA-centred, via D's classifyOutlier on the pre-update bin
        const r = D.classifyOutlier(bin, errorCFS); zScore = r.zScore; isOutlier = r.isOutlier;
        if (isOutlier) { softScore += 2; flags.push(`OUTLIER:z=${zScore.toFixed(1)}`); }
    } else {                         // A 236-251: HARD, lifetime-mean-centred, count>=10 (pre-update bin)
        if (bin.count >= 10) {
            const variance = (bin.sumErrorSq / bin.count) - (bin.meanError * bin.meanError);
            const stdDev = Math.sqrt(Math.max(0, variance));
            if (stdDev > 0) { zScore = Math.abs((errorCFS - bin.meanError) / stdDev); isOutlier = zScore > 3;
                if (isOutlier) { hardScore += 2; flags.push(`STATISTICAL_OUTLIER:z=${zScore.toFixed(1)}`); } }
        }
    }
    const hard = hardScore >= 2, soft = !hard && softScore >= 2;   // D 270-271 = A 254-255
    return { errorCFS, errorPercentRaw, hardScore, softScore, flags, zScore, isOutlier, hard, soft };
}
const binStats = b => { const n = b.count; let sd = null; if (n > 0) { const v = b.sumErrorSq / n - b.meanError * b.meanError; sd = Number.isFinite(v) ? Math.sqrt(Math.max(0, v)) : null; }
    return { n: logNum(n, 0), ema: logNum(b.emaMeanError ?? null, 3), sd: logNum(sd, 3) }; };
const emptyCell = () => ({ count: 0, sumError: 0, sumErrorSq: 0, meanError: 0, emaMeanError: 0 });

// ---------- sequential engine over the hourly runs ----------
const T = { D: { cells: clone(startCells), mod: D }, A: { cells: clone(startCells), mod: A } };
const binsOf = (cells) => D.buildCorrectionBins(Object.entries(clone(cells)).map(([k, data]) => ({ gauge_id: k, data })));
const firstTickAt = V[0].tickAt;
const valByTick = new Map(V.map(d => [d.tickAt, d]));
const shownFor = (cells, raw, lf, st) => { const r = D.applyGFCorrection({ rawFinalUnclipped: raw, lfCFS: lf, correctionBins: binsOf(cells), flowState: st });
    return { corr: r.correction, unc: r.correctedFinalUnclipped, shown: Math.round(r.correctedFinal), capped: r.ceilingApplied, bin: r.flowBin }; };

const scored = [];      // one row per scored estimate
const hourly = [];      // one row per hourly run from the first scored estimate on
const shownAtPredTs = new Map();   // predTs -> { D:{...}, A:{...} } shown numbers at the run that stored the prediction
const mism = [];
const daily = [];
for (const tk of ticks) {
    if (tk.at < firstTickAt) continue;
    // 1. validation of this run (happens before the estimate of the same run)
    const d = valByTick.get(tk.at);
    if (d) {
        const key = `${d.bin}_${d.st}`;
        const row = { i: scored.length + 1, valAt: d.valAt, tickAt: d.tickAt, predTs: d.predTs, cell: key, rawCFS: d.rawCFS, actualCFS: d.actualCFS,
            errRawCFS: d.rawCFS - d.actualCFS, errPctCorrLogged: d.errPctCorr, lfAtPred: d.lfAtPred, actualStage: d.actualStage, tC: d.tC };
        // prediction-run shown numbers (corrected value stored with the pending row)
        let ps = shownAtPredTs.get(d.predTs);
        if (!ps) {   // first estimate: its prediction run (2026-11-10 19:01) is before the tick log; start cells applied to the stored raw
            const rawI = d.rawCFS;       // integer stored raw (the 1-decimal raw of that run is not logged)
            ps = { D: shownFor(startCells, rawI, d.lfAtPred, d.st), A: shownFor(startCells, rawI, d.lfAtPred, d.st), note: 'prediction run not in tick_log; start cells, integer raw and lfAtPred used' };
        }
        row.predRunNote = ps.note || '';
        for (const R of ['D', 'A']) {
            const tr = T[R]; const cell = tr.cells[key] || emptyCell();
            const dec = decide(R, d, cell);
            const before = { ...cell };
            const stBefore = binStats(before);
            let after = null; let clamp = null;
            if (!dec.hard) {   // not hard-flagged and bin read ok (no read failures in the log: binReadFailed false on all 33)
                const upd = tr.mod.updateCorrectionBin(cell, dec.errorCFS, dec.soft); tr.cells[key] = cell; after = { ...cell }; clamp = upd;
            }
            const errPctCorr = ((ps[R].shown - d.actualCFS) / d.actualCFS) * 100;
            row[R] = { ...dec, before: stBefore, beforeFull: before, after, clamp, errPctCorr, counted: !dec.hard, shownAtPred: ps[R].shown };
        }
        // ---- track D vs the live log ----
        const m = []; const dd = row.D;
        const canon = x => (x && typeof x === 'object' && !Array.isArray(x)) ? JSON.stringify(Object.keys(x).sort().map(k => [k, x[k]])) : JSON.stringify(x);
        const eq = (name, a, b) => { if (canon(a) !== canon(b)) m.push(`${name}: mine ${JSON.stringify(a)} logged ${JSON.stringify(b)}`); };
        eq('hard', dd.hard, d.hard); eq('soft', dd.soft, d.soft); eq('hardScore', dd.hardScore, d.hardScore); eq('softScore', dd.softScore, d.softScore);
        eq('flags', dd.flags, d.flags); eq('z', logNum(dd.isOutlier ? dd.zScore : null, 2), d.z);
        eq('learned', !dd.hard, d.learned); eq('accuracyCounted', !dd.hard, d.accuracyCounted);
        eq('errRawCFS', logNum(dd.errorCFS, 1), d.errRawCFS); eq('errPctRaw', logNum(dd.errorPercentRaw, 2), d.errPctRaw);
        eq('binBefore', dd.before, d.binBefore);
        eq('errPctCorr(shown at pred run, D)', logNum(dd.errPctCorr, 2), d.errPctCorr);
        eq('corrCFS(shown at pred run, D)', dd.shownAtPred, d.corrCFS);
        if (dd.after) { const la = d.binAfter; for (const f of ['count', 'sumError', 'sumErrorSq', 'meanError', 'emaMeanError']) if (dd.after[f] !== la[f]) m.push(`binAfter.${f}: mine ${dd.after[f]} logged ${la[f]} (diff ${dd.after[f] - la[f]})`); }
        else m.push('D left out but logged learned');
        row.dMismatches = m; if (m.length) mism.push({ i: row.i, valAt: d.valAt, m });
        scored.push(row);
    }
    // 2. the estimate of this run (cells as they stand after this run's validation)
    const h = { at: tk.at, out: tk.out, lf: tk.in?.lf?.q ?? null, lfT: tk.in?.lf?.qT ?? null };
    if (tk.out === 'predicted' && tk.raw && tk.corr && tk.final) {
        const raw = tk.raw.cfs, lf = tk.in.lf.q, st = tk.corr.st;
        const sD = shownFor(T.D.cells, raw, lf, st), sA = shownFor(T.A.cells, raw, lf, st);
        // logged raw is rounded to 1 decimal: the true raw lies in [raw-0.05, raw+0.05]; scan it for consistency with the logged shown and correction
        let shownOK = false, corrOK = false;
        for (let k = -50; k <= 50; k++) { const r2 = raw + k / 1000; const q = shownFor(T.D.cells, r2, lf, st); if (q.shown === tk.final.cfs) shownOK = true; if (Math.abs(q.corr - tk.corr.c) <= 0.05001) corrOK = true; }
        h.D_shown_consistent_with_raw_rounding = shownOK; h.D_corr_consistent_with_raw_rounding = corrOK;
        Object.assign(h, { st, bin: tk.corr.bin, rawCFS1dp: raw, loggedCorr: tk.corr.c, loggedShown: tk.final.cfs, capLogged: tk.ceil?.bound,
            D_corr: sD.corr, D_shown: sD.shown, A_corr: sA.corr, A_shown: sA.shown, D_capped: sD.capped, A_capped: sA.capped,
            D_minus_logged: sD.shown - tk.final.cfs, corrDiffD: sD.corr - tk.corr.c, A_minus_D: sA.shown - sD.shown, corrA_minus_corrD: sA.corr - sD.corr,
            validatedThisRun: !!d });
        if (tk.final.ts) shownAtPredTs.set(tk.final.ts, { D: sD, A: sA });
    }
    hourly.push(h);
}
// ---------- checks ----------
say(`\nTRACK D check: ${scored.length - mism.length} of ${scored.length} scored estimates reproduce the live log on every compared field; ${mism.length} with a mismatch`);
for (const x of mism) { say(`  #${x.i} ${x.valAt}`); for (const s of x.m) say('    ' + s); }
out.checks.trackD = { scored: scored.length, reproduced: scored.length - mism.length, mismatches: mism };

const hp = hourly.filter(h => h.D_shown !== undefined);
const hm = hp.filter(h => h.D_minus_logged !== 0);
const cm = hp.filter(h => Math.abs(h.corrDiffD) > 0.05001);
const hmX = hp.filter(h => h.D_minus_logged !== 0 && !h.D_shown_consistent_with_raw_rounding), cmX = hp.filter(h => !h.D_corr_consistent_with_raw_rounding);
say(`TRACK D hourly, allowing the 1-decimal rounding of the logged raw value (true raw within +-0.05): shown unexplained on ${hmX.length}; correction unexplained on ${cmX.length}`);
for (const h of [...hmX, ...cmX]) say(`  UNEXPLAINED ${h.at} shown ${h.D_shown} vs ${h.loggedShown}; corr ${h.D_corr} vs ${h.loggedCorr}`);
say(`\nTRACK D hourly shown check: ${hp.length} predicted runs from the first scored estimate on (${hourly.length} runs in all, ${hourly.length - hp.length} without a prediction); shown recomputed equals logged final.cfs on ${hp.length - hm.length}; differ on ${hm.length}; max |diff| ${Math.max(0, ...hm.map(h => Math.abs(h.D_minus_logged)))}`);
for (const h of hm) say(`  ${h.at} logged ${h.loggedShown} recomputed ${h.D_shown} diff ${h.D_minus_logged}  corr recomputed ${h.D_corr} logged ${h.loggedCorr}  raw1dp ${h.rawCFS1dp}`);
say(`TRACK D correction check: recomputed correction within 0.05 of logged (1-decimal) corr.c on ${hp.length - cm.length} of ${hp.length}; outside on ${cm.length}`);
for (const h of cm) say(`  ${h.at} recomputed ${h.D_corr} logged ${h.loggedCorr}`);
out.checks.trackDHourly = { unexplainedShown: hmX.length, unexplainedCorr: cmX.length, runs: hourly.length, predicted: hp.length, shownMismatch: hm.map(h => ({ at: h.at, logged: h.loggedShown, mine: h.D_shown, diff: h.D_minus_logged, rawCFS1dp: h.rawCFS1dp, D_corr: h.D_corr, loggedCorr: h.loggedCorr })), corrMismatch: cm.length };

// D end state vs live gf_correction_bin rows, and D cells vs each daily bin_snapshot (state after validations with valAt < snapshot key)
const liveRows = ofType('gf_correction_bin').filter(r => !r.gauge_id.startsWith('stage_'));
const cmpCells = (mine, live, label) => { const diffs = [];
    const keys = new Set([...Object.keys(mine), ...Object.keys(live)]);
    for (const k of keys) { const a = mine[k], b = live[k]; if (!a || !b) { if ((a && a.count) || (b && b.count)) diffs.push(`${k}: ${a ? 'mine only' : 'live only'}`); continue; }
        for (const f of ['count', 'sumError', 'sumErrorSq', 'meanError', 'emaMeanError']) if (a[f] !== b[f]) diffs.push(`${k}.${f}: mine ${a[f]} live ${b[f]}`); }
    say(`${label}: ${diffs.length ? diffs.length + ' differences' : 'identical'}`); for (const x of diffs) say('  ' + x); return diffs; };
const liveMap = Object.fromEntries(liveRows.map(r => [r.gauge_id, r.data]));
const touchedKeys = new Set(scored.map(r => r.cell)); const mineT = {}, liveT = {}, mineU = {}, liveU = {};
for (const k of new Set([...Object.keys(T.D.cells), ...Object.keys(liveMap)])) { (touchedKeys.has(k) ? mineT : mineU)[k] = T.D.cells[k]; (touchedKeys.has(k) ? liveT : liveU)[k] = liveMap[k]; }
out.checks.endStateD_untouched = cmpCells(mineU, liveU, 'untouched cells vs live (differences are the snapshot 3-decimal rounding of ema only)');
out.checks.endStateD = cmpCells(mineT, liveT, 'TRACK D end cells vs live gf_correction_bin rows (full precision, cells touched or not)');
// daily snapshots: replay D only on validations, compare with 3-decimal snapshot values
{
    const cells = clone(startCells); let vi = 0; const rep = [];
    const Vs = scored.map(r => r); // use mine D after-states in order
    for (const s of snaps.slice(1)) {
        const key = s.gauge_id;
        const upTo = Vs.filter(r => r.valAt <= s.created_at.replace(' ', 'T').replace('+00', 'Z')).length;   // the snapshot is written after the same run's validation
        // state after the first `upTo` scored estimates under D
        const st = clone(startCells);
        for (const r of Vs.slice(0, upTo)) if (r.D.after) st[r.cell] = { ...r.D.after };
        let bad = 0, cnt = 0;
        for (const [k, sv] of Object.entries(s.data.bins)) { if (k.startsWith('stage_')) continue; cnt++; const mine = st[k] || emptyCell();
            if (mine.count !== (sv.n || 0) || Math.abs((mine.emaMeanError || 0) - (sv.ema || 0)) > 0.0006 || (mine.count > 0 && Math.abs(mine.sumError - sv.sum) > 0.6)) { bad++; rep.push(`${key} ${k}: mine n=${mine.count} ema=${mine.emaMeanError} snapshot n=${sv.n} ema=${sv.ema}`); } }
        // cells that I hold with count>0 but the snapshot lacks
        for (const [k, mv] of Object.entries(st)) if (mv.count > 0 && !(k in s.data.bins)) { bad++; rep.push(`${key} ${k}: in mine, absent in snapshot`); }
        daily.push({ snapshot: key, afterScored: upTo, cellsCompared: cnt, bad });
    }
    say(`TRACK D cells vs the 17 later daily bin_snapshot rows (3-decimal tolerance): ${daily.filter(x => x.bad === 0).length} of ${daily.length} snapshots agree on every cell`);
    for (const x of rep) say('  ' + x);
    out.checks.dailySnapshots = { daily, mismatches: rep };
}

// ---------- accuracy line ----------
const meta = ofType('gf_metadata')[0].data;
const sumD = scored.reduce((s, r) => s + Math.abs(((r.D.shownAtPred - r.actualCFS) / r.actualCFS) * 100), 0);
const startSum = meta.sumAbsErrorPercent - sumD, startValid = meta.validValidations - scored.filter(r => r.D.counted).length;
const startTotal = meta.totalValidations - scored.length;
const lineA = { valid: startValid, sum: startSum }, lineD = { valid: startValid, sum: startSum };
let aCounted = 0, aLeft = 0, aSum = 0, dSum = 0;
for (const r of scored) { if (r.D.counted) { lineD.valid++; lineD.sum += Math.abs(r.D.errPctCorr); dSum += Math.abs(r.D.errPctCorr); }
    if (r.A.counted) { lineA.valid++; lineA.sum += Math.abs(r.A.errPctCorr); aCounted++; aSum += Math.abs(r.A.errPctCorr); } else aLeft++; }
const snap10 = JSON.parse(fs.readFileSync(`${WORK}/../snapshot-2026-11-10-gf.json`, 'utf8')).metadata;
out.accuracy = {
    meta_now: { total: meta.totalValidations, valid: meta.validValidations, sumAbs: meta.sumAbsErrorPercent, avg: meta.avgErrorPercent, hard: meta.hardFlaggedValidations, soft: meta.softFlaggedValidations, softOutlier: meta.softOutlierValidations, lastValidation: meta.lastValidation },
    check_avg_equals_sum_over_valid: meta.sumAbsErrorPercent / meta.validValidations - meta.avgErrorPercent,
    snapshot_2026_11_10: { total: snap10.totalValidations, valid: snap10.validValidations, sumAbs: snap10.sumAbsErrorPercent, avg: snap10.avgErrorPercent },
    derivedStart: { total: startTotal, valid: startValid, sumAbs: startSum, avg: startSum / startValid },
    unloggedBetween_10Nov_snapshot_and_start: { validations: startValid - snap10.validValidations, sumAbs: startSum - snap10.sumAbsErrorPercent },
    trackD: { valid: lineD.valid, sumAbs: lineD.sum, avg: lineD.sum / lineD.valid, counted33: scored.filter(r => r.D.counted).length, leftOut33: scored.filter(r => !r.D.counted).length, meanAbsErr33: dSum / scored.filter(r => r.D.counted).length },
    trackA: { valid: lineA.valid, sumAbs: lineA.sum, avg: lineA.sum / lineA.valid, counted33: aCounted, leftOut33: aLeft, meanAbsErr33: aCounted ? aSum / aCounted : null },
    liveCheck: { trackD_end_sum_minus_meta_now: lineD.sum - meta.sumAbsErrorPercent }
};
say('\nACCURACY ' + JSON.stringify(out.accuracy, null, 1));

// ---------- outputs ----------
const csv = (rows, cols) => [cols.join(','), ...rows.map(r => cols.map(c => { const v = r[c]; if (v === undefined || v === null) return ''; const s = typeof v === 'number' ? String(v) : String(v); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }).join(','))].join('\n') + '\n';
const rowS = scored.map(r => ({
    n: r.i, scored_at_utc: r.valAt, predicted_at_utc: r.predTs, cell: r.cell, little_falls_cfs_at_scoring: r.actualCFS, little_falls_stage_at_scoring: r.actualStage, water_temp_c: r.tC,
    raw_estimate_cfs: r.rawCFS, raw_error_cfs: r.errRawCFS,
    corrected_error_pct_as_logged: r.errPctCorrLogged,
    D_outcome: r.D.counted ? (r.D.soft ? 'counted_soft' : 'counted') : 'left_out', D_flags: r.D.flags.join(' | '), D_cell_n_after: r.D.after?.count, D_cell_ema_after: r.D.after?.emaMeanError,
    D_matches_live_log: r.dMismatches.length === 0 ? 'yes' : 'NO: ' + r.dMismatches.join('; '),
    A_flags: r.A.flags.join(' | '), A_hard: r.A.hard, A_soft: r.A.soft, A_z_lifetime: r.A.zScore === null ? '' : r.A.zScore.toFixed(3), A_outcome: r.A.counted ? (r.A.soft ? 'counted_soft' : 'counted') : 'left_out',
    A_cell_n_before: r.A.beforeFull.count, A_cell_ema_before: r.A.beforeFull.emaMeanError, A_cell_n_after: r.A.after?.count ?? '', A_cell_ema_after: r.A.after?.emaMeanError ?? '',
    D_cell_ema_before: r.D.beforeFull.emaMeanError, shown_at_prediction_D: r.D.shownAtPred, shown_at_prediction_A: r.A.shownAtPred, corrected_error_pct_D_recomputed: r.D.errPctCorr, corrected_error_pct_A: r.A.errPctCorr
}));
fs.writeFileSync(`${WORK}/part3_scored.csv`, csv(rowS, Object.keys(rowS[0])));
const cols = ['at', 'out', 'lf', 'st', 'bin', 'rawCFS1dp', 'loggedShown', 'loggedCorr', 'D_shown', 'D_corr', 'A_shown', 'A_corr', 'D_minus_logged', 'corrDiffD', 'A_minus_D', 'corrA_minus_corrD', 'D_capped', 'A_capped', 'validatedThisRun'];
const hn = { at: 'run_at_utc', out: 'run_outcome', lf: 'little_falls_cfs', st: 'flow_state', bin: 'flow_bin', rawCFS1dp: 'model_before_correction_cfs', loggedShown: 'shown_as_logged', loggedCorr: 'correction_as_logged', D_shown: 'shown_D_recomputed', D_corr: 'correction_D', A_shown: 'shown_A', A_corr: 'correction_A', D_minus_logged: 'D_recomputed_minus_logged', corrDiffD: 'correction_D_minus_logged', A_minus_D: 'shown_A_minus_shown_D', corrA_minus_corrD: 'correction_A_minus_correction_D', D_capped: 'D_capped_at_120pct_LF', A_capped: 'A_capped_at_120pct_LF', validatedThisRun: 'a_scored_estimate_was_processed_this_run' };
fs.writeFileSync(`${WORK}/part3_hourly.csv`, cols.map(c => hn[c]).join(',') + '\n' + hourly.map(h => cols.map(c => { const v = h[c]; return v === undefined || v === null ? '' : String(v); }).join(',')).join('\n') + '\n');

const diffs = hp.map(h => h.A_minus_D);
const abs = diffs.map(Math.abs).sort((a, b) => a - b);
const q = p => abs[Math.min(abs.length - 1, Math.floor(p * (abs.length - 1)))];
const lastD = Object.fromEntries(Object.entries(T.D.cells).filter(([k, v]) => v.count > 0 && startCells[k] && JSON.stringify(startCells[k]) !== JSON.stringify(v) || (v.count > 0 && !startCells[k])));
out.shownDiff = { runs: hp.length, nonzero: diffs.filter(x => x !== 0).length, maxAbs: abs[abs.length - 1], median: q(0.5), p90: q(0.9), meanAbs: abs.reduce((s, x) => s + x, 0) / abs.length,
    maxAt: hp.find(h => Math.abs(h.A_minus_D) === abs[abs.length - 1])?.at, signedMean: diffs.reduce((s, x) => s + x, 0) / diffs.length };
const pct = hp.map(h => Math.abs(h.A_minus_D) / h.D_shown * 100).sort((a, b) => a - b);
out.shownDiff.pctMax = pct[pct.length - 1]; out.shownDiff.pctMedian = pct[Math.floor(0.5 * (pct.length - 1))]; out.shownDiff.pctMean = pct.reduce((s, x) => s + x, 0) / pct.length;
out.finalCells = { D: {}, A: {}, start: {} };
const touched = new Set(scored.map(r => r.cell));
for (const k of touched) for (const [R, c] of [['D', T.D.cells[k]], ['A', T.A.cells[k]], ['start', startCells[k]]]) out.finalCells[R][k] = c ? { n: c.count, ema: c.emaMeanError, mean: c.meanError, sumError: c.sumError, sumErrorSq: c.sumErrorSq } : null;
out.scoredSummary = { A_leftOut: scored.filter(r => !r.A.counted).map(r => ({ n: r.i, valAt: r.valAt, cell: r.cell, flags: r.A.flags })),
    A_hard_but_not_D: scored.filter(r => r.A.hard && !r.D.hard).map(r => r.i), A_soft: scored.filter(r => r.A.soft).map(r => r.i), D_soft: scored.filter(r => r.D.soft).map(r => r.i), D_leftOut: scored.filter(r => !r.D.counted).map(r => r.i),
    flagsDiffer: scored.filter(r => JSON.stringify(r.A.flags) !== JSON.stringify(r.D.flags)).map(r => r.i) };
out.loaded = { A_model_js: { path: pA, md5: md5(pA), sha256: sha(pA) }, D_model_js: { path: pD, md5: md5(pD), sha256: sha(pD) },
    A_scheduled_update_js: { md5: md5(`${EXP}/exp_A/netlify/functions/scheduled-update.js`) }, D_scheduled_update_js: { md5: md5(`${EXP}/exp_D/netlify/functions/scheduled-update.js`) } };
out.inputs = { state_rows_json: sha(`${RAW}/state_rows.json`), tick_log_json: sha(`${RAW}/tick_log.json`), snapshot_2026_11_10_gf_json: sha(`${WORK}/../snapshot-2026-11-10-gf.json`) };
fs.writeFileSync(`${WORK}/part3_results.json`, JSON.stringify(out, null, 1));
fs.writeFileSync(`${WORK}/part3_run.log`, log.join('\n') + '\n');
say('\nSHOWN DIFF A vs D ' + JSON.stringify(out.shownDiff));
say('FINAL CELLS ' + JSON.stringify(out.finalCells, null, 1));
say('SCORED SUMMARY ' + JSON.stringify(out.scoredSummary, null, 1));
say('LOADED ' + JSON.stringify(out.loaded, null, 1));
fs.writeFileSync(`${WORK}/part3_run.log`, log.join('\n') + '\n');
