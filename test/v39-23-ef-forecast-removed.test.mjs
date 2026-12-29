// v39.23 (TODO A3o): the dead Edwards Ferry blend was removed from the forecast. Source guard; the behaviour test
// ("an Edwards Ferry forecast has no effect") is in clean-screen-behaviour.test.mjs.
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => readFileSync(resolve(root, p), 'utf8');

describe('v39.23: the forecast holds no Edwards Ferry branch', () => {
    it('great-falls-ui.js: no Edwards Ferry forecast read, no blend, no NWS+EF label', () => {
        const s = read('src/ui/great-falls-ui.js');
        for (const w of ['efForecast', 'hasEFForecast', 'efPoints', 'getEFWeight', 'EF_MODEL', "'NWS+EF'", "'+EF'"]) {
            assert.ok(!s.includes(w), `great-falls-ui.js still contains ${w}`);
        }
    });
    it('forecast-format.js: no Edwards Ferry hover text or label', () => {
        const s = read('src/ui/forecast-format.js');
        assert.ok(!s.includes('NWS+EF'));
        assert.ok(!s.includes('Edwards Ferry'));
    });
    it('the estimate keeps its own Edwards Ferry blend (not part of this removal)', () => {
        assert.ok(read('src/model/shared-model.js').includes('export function getEFWeight'));
    });
});
