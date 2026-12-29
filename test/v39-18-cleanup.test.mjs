// v39.18: the clean-up release (client only, display only). Source guards for the removals and text changes,
// plus the permanent test that the estimate's flow state still comes from a 48 h-only Point of Rocks trend.
// Behavioural tests of the same release are in clean-screen-behaviour, data-freshness and creek-level tests.
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve, join } from 'node:path';
import { loadEstimators } from './characterization/harness.mjs';
import { FIXTURES, NOW } from './characterization/fixtures.mjs';
import * as cap from '../src/ui/cap-indicator.js';
import { NWS_LIDS } from '../src/model/constants.js';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => readFileSync(resolve(root, p), 'utf8');
const jsFiles = (dir) => readdirSync(dir).flatMap((n) => {
    const f = join(dir, n);
    return statSync(f).isDirectory() ? jsFiles(f) : /\.(m?js)$/.test(n) ? [f] : [];
});
const html = read('index.html');
const appendix = read('src/assets/tech-appendix.md');

describe('v39.18 item 2 (C7): getTrendText is gone', () => {
    it('no source file mentions it', () => {
        for (const f of jsFiles(resolve(root, 'src'))) assert.ok(!read(f.slice(root.length + 1)).includes('getTrendText'), f);
    });
});

describe('v39.18 item 3 (A8): the 90% CI row and its helpers are gone; the band itself stays', () => {
    it('index.html has no "90% CI" and no uncertainty element', () => {
        assert.ok(!html.includes('90% CI'));
        assert.ok(!/id="[^"]*uncertaint/.test(html));
    });
    it('cap-indicator.js exports neither ciRowText nor CI_SUFFIX and has no ciSuffix', () => {
        assert.equal(cap.ciRowText, undefined);
        assert.equal(cap.CI_SUFFIX, undefined);
        assert.ok(!read('src/ui/cap-indicator.js').includes('ciSuffix'));
        assert.ok(!('ciSuffix' in cap.capView(null, 0)));
    });
    it('great-falls-ui.js no longer writes or imports anything for the row', () => {
        const ui = read('src/ui/great-falls-ui.js');
        assert.ok(!/ciRowText|uncertaint/i.test(ui));
    });
    it('the band computation and the server table stay', () => {
        assert.ok(read('src/model/constants.js').includes('EMPIRICAL_CI_90'));
        assert.ok(read('src/estimation/great-falls.js').includes('uncertaintyRange'));
    });
    it('the appendix says the page no longer shows the band', () => {
        assert.ok(appendix.includes('### 5.10 Uncertainty band (empirical 90% CI, v36.1; not shown on the page since v39.18)'));
        assert.ok(appendix.includes('since v39.18 the page no longer shows it'));
        assert.ok(!appendix.includes('From v39.3 the inputs-panel row is marked'));
    });
});

describe('v39.18 item 4 (A3o): the Edwards Ferry forecast blend never runs, and the appendix says so', () => {
    it('the old sentence is gone and the premise holds', () => {
        assert.ok(!appendix.includes('When EF forecast data is available'));
        assert.ok(appendix.includes('### 8.5 Edwards Ferry and the Forecast')); // v39.23: the branch was removed (A3o)
        assert.ok(!appendix.includes('an Edwards Ferry blend that is under 1%'));
        assert.ok(!appendix.includes('small Edwards Ferry blend that is negligible'));
        assert.ok(appendix.includes('falls back to the Point of Rocks forecast'));
        assert.ok(Object.keys(NWS_LIDS).length > 5 && !('01644148' in NWS_LIDS), 'Edwards Ferry is not in NWS_LIDS');
    });
});

describe('v39.18 item 7 (C9): the trend data is unchanged, only its display is', () => {
    it('nws.js still writes the trend from the 24 h point or else the 48 h point (source guard)', () => {
        // The estimate reads data[PoR].trend as its flow-state fallback (great-falls.js), so this must not be "fixed" in nws.js.
        assert.ok(read('src/estimation/nws.js').includes('forecast.forecast24 || forecast.forecast48'));
    });
    it('the estimate flow state still comes from a 48 h-only Point of Rocks trend when there is no rise rate (audit F3)', async () => {
        const E = await loadEstimators();
        const fx = FIXTURES.find((x) => x.name === 'normal-steady-warm');
        const run = (trend) => {
            const f = structuredClone(fx.build());
            f.porHistory = [{ timestamp: NOW - 0.5 * 3600000, cfs: 4800, stage: null }, { timestamp: NOW, cfs: 4800, stage: null }];
            if (trend) f.data['01638500'].trend = trend;
            f.data._mult = { mult: E.model.getFlowMultiplier(f.data['01646500'].q).mult };
            E.store.setData(f.data); E.store.setPorHistory(f.porHistory);
            E.store.setGfLearningData(null);
            E.store.setEdwardsFerryData(f.edwardsFerryData);
            E.store.setWaterTempC(f.waterTempC);
            const realNow = Date.now; const realLog = console.log;
            Date.now = () => NOW; console.log = () => {};
            try { return E.estimateGreatFalls(); } finally { Date.now = realNow; console.log = realLog; }
        };
        assert.equal(run(null).flowState, 'steady');
        assert.equal(run({ source: 'NWS', direction: 'up', rate: 0.3, forecast24: null, forecast48: 1300 }).flowState, 'rising');
    });
});

describe('v39.18 item 10: travel-time sentences', () => {
    it('both sentences are in the page and the table keeps three columns', () => {
        assert.ok(html.includes('Travel time to Great Falls depends on flow'));
        assert.ok(html.includes('These times are from Point of Rocks to Little Falls. Great Falls is reached about a quarter earlier.'));
        const t = html.match(/<table[^>]*>\s*<tr><th style="text-align:left;">Flow<\/th>[\s\S]*?<\/table>/)[0];
        assert.equal((t.match(/<th/g) || []).length, 3);
    });
});

describe('v39.18 item 11: appendix 6.10 and 6.10.1', () => {
    it('old claims are gone', () => {
        assert.ok(!appendix.includes('the table at `commit`'));
        assert.ok(!appendix.includes('Size (estimate)'));
        assert.ok(!appendix.includes('`commit` from `COMMIT_REF`'));
    });
    it('the value fields and the Ice rule are defined', () => {
        for (const w of ['`errStage`', '`gateVersion`', '`lfResErr`', '`efDiv`', '`tC`']) assert.ok(appendix.includes(`- ${w}:`), w);
        assert.ok(appendix.includes('(or `sentinel` when the value is also the -999999 sentinel, which is checked first)'));
    });
});

describe('v39.18 item 12: the dead client outlier check is gone', () => {
    it('no source file mentions isGFOutlier or GF_OUTLIER_THRESHOLD; the server threshold stays', () => {
        for (const f of jsFiles(resolve(root, 'src'))) {
            const t = read(f.slice(root.length + 1));
            assert.ok(!t.includes('isGFOutlier') && !t.includes('GF_OUTLIER_THRESHOLD'), f);
        }
        assert.ok(read('netlify/functions/shared/model.js').includes('zThreshold'));
    });
});
