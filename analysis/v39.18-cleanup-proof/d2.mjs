// usage: node d2.mjs <out.json>   (captures forecast cards, source line, tooltip texts and POST bodies through the fake browser)
import { writeFileSync } from 'node:fs';
const R = '/Users/sebjilke/Desktop/PotomacPulse/';
const { build } = await import(R + 'node_modules/esbuild/lib/main.js');
const FROZEN = 1_700_000_000_000;
const realNow = Date.now; Date.now = () => FROZEN;
const RealDate = Date;
globalThis.Date = class extends RealDate { constructor(...a) { if (a.length === 0) super(FROZEN); else super(...a); } static now() { return FROZEN; } };
const m = new Map();
globalThis.localStorage = { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear() };
const q = (p) => JSON.stringify(R + p);
const entry = [
    `export { updateForecastPeriods, showGraphMarker } from ${q('src/ui/great-falls-ui.js')};`,
    `export { clear } from ${q('src/state/event-bus.js')};`,
    `export * as store from ${q('src/state/store.js')};`
].join('\n');
const out = await build({ stdin: { contents: entry, resolveDir: R, sourcefile: 'd2-entry.mjs', loader: 'js' }, bundle: true, format: 'esm', platform: 'node', write: false, logLevel: 'silent' });
const B = await import('data:text/javascript;base64,' + Buffer.from(out.outputFiles[0].text).toString('base64'));
const MIN = 60000, HR = 3600000, LF = '01646500', POR = '01638500';
const els = {}; let posts = [];
const el = (id) => (els[id] ??= { id, style: {}, hidden: false, disabled: false, classList: { add() {}, remove() {}, toggle() {} }, textContent: '', className: '', title: '', innerHTML: '', children: [], dataset: {}, clientWidth: 300, parentElement: { clientWidth: 300 }, getBoundingClientRect: () => ({ left: 0, width: 300, top: 0, height: 100 }), appendChild() {}, setAttribute() {}, addEventListener() {}, querySelector: () => null, querySelectorAll: () => [] });
globalThis.document = { getElementById: el, visibilityState: 'visible', querySelectorAll: () => [], querySelector: () => null, createElement: () => el('__c'), body: el('__b') };
Object.defineProperty(globalThis, 'navigator', { value: { onLine: true }, configurable: true });
globalThis.setTimeout = () => 1; globalThis.clearTimeout = () => {};
globalThis.fetch = async (u, o) => { if (o && o.method === 'POST') { posts.push({ url: String(u), body: JSON.parse(o.body) }); } return { ok: true, json: async () => ({}) }; };
const log = console.log; console.log = () => {}; console.warn = () => {};
const iso = (ms) => new Date(ms).toISOString();
const flat = (k) => ({ data: Array.from({ length: 100 }, (_, i) => ({ validTime: iso(FROZEN + (i - 4) * HR), primary: 5, secondary: k })) });
const ramp = (k0, slope) => ({ data: Array.from({ length: 100 }, (_, i) => ({ validTime: iso(FROZEN + (i - 4) * HR), primary: 5, secondary: k0 + slope * (i - 4) })) });
const tick = async () => { for (let i = 0; i < 20; i++) await new Promise((r) => setImmediate(r)); };
const gfEst = (cfs, stage = 6.43) => ({ cfs, stage, forecastCFS: cfs, inputs: { travelPoRtoGF: 8 } });
const fixtures = [
    { name: 'normal-flat-10812', est: gfEst(10812), data: { [POR]: { q: 10812, forecast: flat(10.812) }, [LF]: { q: 10812, forecast: flat(10.812) } } },
    { name: 'nws-rising-5000', est: gfEst(5000, 3.4), data: { [POR]: { q: 5000, forecast: ramp(5.0, 0.15) }, [LF]: { q: 5000, forecast: ramp(5.0, 0.2) } } },
    { name: 'no-nws-forecast', est: gfEst(5000, 3.4), data: { [POR]: { q: 4000 }, [LF]: { q: 5000 } } },
];
const result = {};
for (const fx of fixtures) {
    for (const k of Object.keys(els)) delete els[k]; posts = []; localStorage.clear(); B.clear();
    const s = B.store;
    s.setLastForecastPredictionTime(0); s.setGfEstimate(null);
    s.setGfHistory([{ timestamp: FROZEN - 3 * HR, cfs: 10700, stage: 6.3 }, { timestamp: FROZEN - 1 * HR, cfs: 10790, stage: 6.4 }]);
    s.setGfLearningData({ correctionBins: {}, pendingPredictions: [], metadata: {}, efCorrelation: null });
    s.edwardsFerryData.current = { stage: 5.2, time: new Date() };
    s.setPorHistory([]); s.setData(fx.data);
    B.updateForecastPeriods(fx.est); await tick();
    const hover = el('gf-graph-hover');
    const tips = {};
    const xAt = (h) => 35 + ((h + 24) / 72) * 235;
    for (const h of [-3, 0, 6, 24]) { hover.onmousemove({ clientX: xAt(h) }); tips['hover' + h] = ['gf-tooltip-time', 'gf-tooltip-stage', 'gf-tooltip-cfs'].map((i) => el(i).textContent); }
    B.showGraphMarker(6); tips.marker6 = ['gf-tooltip-time', 'gf-tooltip-stage', 'gf-tooltip-cfs'].map((i) => el(i).textContent);
    result[fx.name] = { cardsHtml: el('gf-forecast-periods').innerHTML, sourceText: el('gf-forecast-source').textContent, sourceTitle: el('gf-forecast-source').title, tooltips: tips, posts };
}
const sortKeys = (v) => Array.isArray(v) ? v.map(sortKeys) : (v && typeof v === 'object') ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])])) : v;
writeFileSync(process.argv[2], JSON.stringify(sortKeys(result), null, 1));
log(Object.entries(result).map(([k, v]) => `${k}: posts=${v.posts.length} cards=${v.cardsHtml.length}`).join('\n'));
