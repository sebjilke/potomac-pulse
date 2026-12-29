// D26 code-identity gate: runs the REAL updateForecastPeriods (src/ui/great-falls-ui.js) on every usable archived row.
// Run from the repo root:  node analysis/d26_forecast_comparison_2026-12-29/js/f0_harness.mjs
// Nothing under src/ is modified. Two esbuild bundles are built in memory:
//   as-posted : the source untouched; predictedCFS in the POST is Math.round(forecastCFS) (an integer).
//   unrounded : identical, except an in-memory onLoad transform drops the one Math.round on the NWS-path
//               `cfs: Math.round(forecastCFS)` so the POST carries the unrounded value. Asserted below to
//               round to the as-posted value on every row.
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import { readFileSync, writeFileSync } from 'node:fs';
import { build } from 'esbuild';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../..');
const dataDir = resolve(here, '../data');
const LF = '01646500', POR = '01638500';
const realLog = console.log, realWarn = console.warn;

const jl = (f) => readFileSync(resolve(dataDir, f), 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
const byT = (rows) => new Map(rows.map((r) => [r.t, r]));

async function bundle(patch) {
    const q = (p) => JSON.stringify(resolve(root, p));
    const entry = [
        `export { updateForecastPeriods } from ${q('src/ui/great-falls-ui.js')};`,
        `export { clear } from ${q('src/state/event-bus.js')};`,
        `export * as store from ${q('src/state/store.js')};`
    ].join('\n');
    const plugins = patch ? [{
        name: 'unround', setup(b) {
            b.onLoad({ filter: /great-falls-ui\.js$/ }, (a) => {
                const src = readFileSync(a.path, 'utf8');
                const needle = 'cfs: Math.round(forecastCFS),';
                if (src.split(needle).length !== 2) throw new Error('patch needle not unique');
                return { contents: src.replace(needle, 'cfs: forecastCFS,'), loader: 'js', resolveDir: dirname(a.path) };
            });
        }
    }] : [];
    const out = await build({
        stdin: { contents: entry, resolveDir: root, sourcefile: 'f0-entry.mjs', loader: 'js' },
        bundle: true, format: 'esm', platform: 'node', write: false, logLevel: 'silent', plugins
    });
    return import('data:text/javascript;base64,' + Buffer.from(out.outputFiles[0].text).toString('base64') + '#' + (patch ? 'u' : 'p'));
}

// ---- fake browser ----
const els = {};
const el = (id) => (els[id] ??= {
    id, style: {}, hidden: false, disabled: false, classList: { add() {}, remove() {}, toggle() {} },
    textContent: '', className: '', title: '', innerHTML: '', children: [], dataset: {},
    clientWidth: 300, parentElement: { clientWidth: 300 }, getBoundingClientRect: () => ({ left: 0, width: 300, top: 0, height: 100 }),
    appendChild() {}, setAttribute() {}, addEventListener() {}, querySelector: () => null, querySelectorAll: () => []
});
const setG = (k, v) => Object.defineProperty(globalThis, k, { value: v, configurable: true, writable: true });

const RealDate = Date;
let FAKE_NOW = RealDate.now();
class FakeDate extends RealDate {
    constructor(...a) { if (a.length === 0) super(FAKE_NOW); else super(...a); }
    static now() { return FAKE_NOW; }
}
setG('Date', FakeDate);

let posts = [];
setG('localStorage', (() => { const m = new Map(); return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear() }; })());
setG('document', { getElementById: el, visibilityState: 'visible', querySelectorAll: () => [], querySelector: () => null, createElement: () => el('__c' + Math.random()), body: el('__body') });
setG('navigator', { onLine: true });
setG('setTimeout', () => 0);
setG('clearTimeout', () => {});
setG('fetch', async (u, opts) => {
    if (opts && opts.method === 'POST') { posts.push({ url: String(u), body: JSON.parse(opts.body) }); return { ok: true, json: async () => ({}) }; }
    return { ok: false, json: async () => ({}) };
});
console.log = () => {}; console.warn = () => {};

const P = await bundle(false);
const U = await bundle(true);

const nws = jl('nws_fc.jsonl'), times = byT(jl('nws_fc_times.jsonl')), ticks = byT(jl('tick_log.jsonl'));
const T0 = '2026-11-25T00:00:00Z', T1 = '2026-12-27T06:00:59Z';
const drops = { why_not_null: 0, no_pts: 0, no_tick: 0, no_lfq_or_fin: 0, no_times: 0, out_of_window: 0 };
const usable = [];
for (const r of nws) {
    if (r.t < T0 || r.t > T1) { drops.out_of_window++; continue; }
    if (r.why !== null) { drops.why_not_null++; continue; }
    if (!r.pts || r.pts.length === 0) { drops.no_pts++; continue; }
    if (!ticks.has(r.t)) { drops.no_tick++; continue; }
    if (!(r.lfq > 0) || !(r.fin > 0)) { drops.no_lfq_or_fin++; continue; }
    const tm = times.get(r.t);
    if (!tm) { drops.no_times++; continue; }
    usable.push({ r, ft: tm.ft });
}

const HS = [6, 12, 24, 48];
const iso = (ms) => new RealDate(ms).toISOString();

function run(M, row, ft, porSeries) {
    const s = M.store;
    FAKE_NOW = ft;
    posts = [];
    for (const k of Object.keys(els)) delete els[k];
    s.setIsFetching(false); s.setGfDataReady(true); s.setGfEstimate(null);
    s.setGfHistory([{ timestamp: ft - 3600000, cfs: row.fin, stage: 6.3 }]);
    s.setLastForecastPredictionTime(0); // throttle (2 h, in-memory) defeated: fake clock is ~1.8e12 ms, so now - 0 >> 2 h
    s.setGfLearningData({ correctionBins: {}, pendingPredictions: [], metadata: {}, efCorrelation: null });
    s.edwardsFerryData.current = { stage: 5.2, time: new RealDate(ft) }; // posting is skipped without an EF reading (isCriticalGaugeIceAffected)
    s.edwardsFerryData.history = [];
    s.setPorHistory([]);
    const points = row.pts.map(([vt, stage, kcfs]) => ({ validTime: iso(vt), primary: stage, secondary: kcfs }));
    s.setData({
        [LF]: { q: row.lfq, forecast: { data: points } },
        [POR]: { q: row.porq, forecast: { data: porSeries ?? points } }
    });
    M.updateForecastPeriods({ cfs: row.fin, stage: 6.43, forecastCFS: row.fin, inputs: { travelPoRtoGF: 8 } });
    return posts;
}
const tick = async () => { for (let i = 0; i < 6; i++) await new Promise((r) => setImmediate(r)); };
function grab(ps) {
    if (ps.length !== 1) return null;
    const f = ps[0].body.forecasts;
    const o = {};
    for (const h of HS) { const x = f.find((p) => p.horizon === h); if (!x) return null; o[h] = x.predictedCFS; }
    return o;
}

const failed = [];
const outRows = [], asPosted = [];
let porCheckN = 0, porCheckBad = 0, srcBad = 0, roundBad = 0;
const decoyPor = [{ validTime: iso(1e12), primary: 99, secondary: 9999 }];
for (const { r, ft } of usable) {
    const pu = run(U, r, ft); await tick();
    const pp = run(P, r, ft); await tick();
    const u = grab(pu), p = grab(pp);
    if (!u || !p) { failed.push({ t: r.t, why: `post count unrounded=${pu.length} asposted=${pp.length}` }); continue; }
    for (const h of HS) {
        if (Math.round(u[h]) !== p[h]) roundBad++;
    }
    for (const x of [...pu, ...pp]) for (const f of x.body.forecasts) if (f.source !== 'NWS' || f.travelApplied !== true) srcBad++;
    // PoR-independence check: replace the PoR series by a decoy and a different porq; Little Falls path must not change.
    if (porCheckN < 2000) {
        const d = run(U, { ...r, porq: 123456 }, ft, decoyPor); await tick();
        const g = grab(d); porCheckN++;
        if (!g || HS.some((h) => g[h] !== u[h])) porCheckBad++;
    }
    outRows.push({ t: r.t, ft, u }); asPosted.push({ t: r.t, ft, p });
}

console.log = realLog; console.warn = realWarn;
const f6 = (x) => x.toFixed(6);
writeFileSync(resolve(here, 'f0_js.csv'), 't,ft,F0_6,F0_12,F0_24,F0_48\n' + outRows.map((o) => [o.t, o.ft, ...HS.map((h) => f6(o.u[h]))].join(',')).join('\n') + '\n');
writeFileSync(resolve(here, 'f0_js_asposted.csv'), 't,ft,F0_6,F0_12,F0_24,F0_48\n' + asPosted.map((o) => [o.t, o.ft, ...HS.map((h) => o.p[h])].join(',')).join('\n') + '\n');
const summary = { nws_rows: nws.length, usable: usable.length, processed: outRows.length, failed: failed.length, drops, roundBad, srcBad, porCheckN, porCheckBad };
console.log(JSON.stringify(summary, null, 1));
if (failed.length) console.log(JSON.stringify(failed.slice(0, 10)));
