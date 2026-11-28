// Direct comparison of makeGFPrediction across exports on identical inputs (auditor's own harness).
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(import.meta.url);
const [,, S, csv, binsJson] = process.argv;
const G = { por: '01638500', lf: '01646500', monocacy: '01643000', goose: '01644000', broadRun: '01644280', seneca: '01645000', ef: '01644148' };
const exps = ['A','D'].map(n => ({ n, mk: require(`${S}/exp_${n}/netlify/functions/scheduled-update.js`)._test.makeGFPrediction }));
const lines = fs.readFileSync(csv, 'utf8').trim().split('\n'); const h = lines[0].split(','); const ix = Object.fromEntries(h.map((x,i)=>[x,i]));
const num = s => (s===undefined||s==='') ? null : (Number.isFinite(parseFloat(s)) ? parseFloat(s) : null);
const rows = lines.slice(1).map(l => { const c=l.split(','); return { t: Date.parse(c[ix.timestamp].replace(' ','T')+':00Z'), por: num(c[ix.por_now]), ef: num(c[ix.ef_stage]), lf: num(c[ix.lf_discharge]), lfh: num(c[ix.lf_stage]), temp: num(c[ix.water_temp_c]), mono: num(c[ix.monocacy]), goose: num(c[ix.goose]), br: num(c[ix.broad_run]), sen: num(c[ix.seneca]) }; }).sort((a,b)=>a.t-b.t);
const binSets = { none: {} };
if (binsJson) binSets.snap = JSON.parse(fs.readFileSync(binsJson,'utf8')).correctionBins;
const realNow = Date.now, realLog = console.log; const hist = [];
const fieldDiff = {}; const fieldKeys = {};
const res = {}; for (const k of Object.keys(binSets)) res[k] = { n: 0, diff: { AD:0 }, maxAbs: { AD:0 }, first: {} };
for (const r of rows) {
  if (r.por && r.por > 0) { hist.push({ timestamp: r.t, cfs: r.por }); while (hist[0].timestamp < r.t - 72*3600e3) hist.shift(); }
  if (!(r.por > 0) || !(r.lf > 0)) continue;
  const d = {}; d[G.por]={q:r.por}; d[G.lf]={q:r.lf,h:r.lfh};
  d[G.monocacy]=r.mono!==null?{q:r.mono}:{}; d[G.goose]=r.goose!==null?{q:r.goose}:{}; d[G.broadRun]=r.br!==null?{q:r.br}:{}; d[G.seneca]=r.sen!==null?{q:r.sen}:{}; d[G.ef]=r.ef!==null?{h:r.ef}:{};
  for (const [k, bins] of Object.entries(binSets)) {
    const out = {};
    Date.now = () => r.t; console.log = () => {};
    try { for (const e of exps) out[e.n] = e.mk({ data: JSON.parse(JSON.stringify(d)), gauges: G }, hist.slice(), r.temp, JSON.parse(JSON.stringify(bins))); }
    finally { Date.now = realNow; console.log = realLog; }
    res[k].n++;
    { // ADDED: per-field comparison (A vs D), timestamp excluded; a field present in only one is a difference
      const fd = fieldDiff[k] ??= {}; const a = out.A, d2 = out.D;
      const keys = new Set([...Object.keys(a || {}), ...Object.keys(d2 || {})]); keys.delete('timestamp');
      if (!a || !d2) { fd['__null_vs_object'] = (fd['__null_vs_object'] || 0) + (String(!!a) !== String(!!d2) ? 1 : 0); }
      for (const f of keys) { fieldKeys[f] = 1; if (JSON.stringify(a?.[f]) !== JSON.stringify(d2?.[f])) fd[f] = (fd[f] || 0) + 1; }
      fd.__hours = res[k].n; fd.__fieldsChecked = Object.keys(fieldKeys).sort().join(','); }
    for (const o of ['D']) {
      const strip = x => x ? JSON.stringify({ ...x, timestamp: null }) : String(x); const a = strip(out.A), b = strip(out[o]);
      if (a !== b) { res[k].diff['A'+o]++; if (!res[k].first['A'+o]) res[k].first['A'+o] = { t: new Date(r.t).toISOString(), a: out.A, b: out[o] };
        const dv = Math.abs((out.A?.predictedCFS ?? 0) - (out[o]?.predictedCFS ?? 0)); if (dv > res[k].maxAbs['A'+o]) res[k].maxAbs['A'+o] = dv; }
    }
  }
}
console.log(JSON.stringify(res, null, 1).slice(0, 4000));
// ADDED (part 1 re-run): per-field differing-hour counts and hours compared.
console.log('FIELDS ' + JSON.stringify(fieldDiff, null, 1));
