// usage: node d1.mjs <out.json>
import { writeFileSync } from 'node:fs';
const R = '/Users/sebjilke/Desktop/PotomacPulse/';
const { loadEstimators } = await import(R + 'test/characterization/harness.mjs');
const { FIXTURES, GAUGES, NOW } = await import(R + 'test/characterization/fixtures.mjs');
const E = await loadEstimators();
const sortKeys = (v) => Array.isArray(v) ? v.map(sortKeys) : (v && typeof v === 'object') ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])])) : v;
function run(base) {
    const f = structuredClone(base);
    f.data._mult = { mult: E.model.getFlowMultiplier(f.data[GAUGES.lf].q).mult };
    E.store.setData(f.data);
    E.store.setPorHistory(f.porHistory);
    E.store.setGfLearningData(f.gfLearningData ?? null);
    E.store.setEdwardsFerryData(f.edwardsFerryData ?? { current: null, history: [], correlation: null });
    E.store.setWaterTempC(f.waterTempC ?? null);
    return E.estimateGreatFalls();
}
const fixtures = FIXTURES.map((fx) => ({ name: fx.name, build: fx.build }));
const normal = FIXTURES.find((x) => x.name === 'normal-steady-warm');
fixtures.push({ name: 'extra-sparse-por-48h-trend', build: () => {
    const b = normal.build();
    b.porHistory = [{ timestamp: NOW - 0.5 * 3600000, cfs: 4800, stage: null }, { timestamp: NOW, cfs: 4800, stage: null }];
    b.data['01638500'].trend = { source: 'NWS', direction: 'up', rate: 0.3, forecast24: null, forecast48: 1300 };
    return b;
} });
const realNow = Date.now; const out = {};
try { Date.now = () => NOW; for (const fx of fixtures) out[fx.name] = run(fx.build()); } finally { Date.now = realNow; }
writeFileSync(process.argv[2], JSON.stringify(sortKeys(out), null, 1));
console.log(Object.keys(out).length, 'fixtures;', 'extra flowState:', out['extra-sparse-por-48h-trend']?.flowState);
