// v39.17 (TODO D18): source-text guards for the visit counter.
// What went wrong before: the page pinned the provider's "latest" file (count.js) to a fingerprint
// (integrity). The provider changed that file, the fingerprint no longer matched, and browsers
// refused the script without any visible sign. A versioned file (count.vN.js) is meant to stay
// fixed, so only a versioned file may be pinned. This test cannot reach the network; it checks the
// shape of the tag and of the security policy, not the fingerprint itself.
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => readFileSync(resolve(root, p), 'utf8');
const html = read('index.html');
const csp = read('netlify.toml').match(/Content-Security-Policy = "([^"]+)"/)[1];
const directive = (name) => csp.split(';').map((s) => s.trim()).find((s) => s.startsWith(name + ' '));

const COUNTER = 'https://potomacpulse.goatcounter.com';
const tags = html.match(/<script[^>]*goatcounter[^>]*>/g) || [];

describe('visit counter (v39.17)', () => {
    it('the page has exactly one counter tag, and it reports to the counter address', () => {
        assert.equal(tags.length, 1, JSON.stringify(tags));
        assert.match(tags[0], new RegExp(`data-goatcounter="${COUNTER}/count"`));
    });
    it('the pinned script is a versioned file, never the provider\'s "latest" file', () => {
        const src = tags[0].match(/\ssrc="([^"]+)"/)?.[1];
        assert.match(src, /^https:\/\/gc\.zgo\.at\/count\.v\d+\.js$/, `src is ${src}`);
        assert.ok(!html.includes('gc.zgo.at/count.js'), 'the unversioned count.js must not be loaded');
    });
    it('the tag carries a sha384 fingerprint and the crossorigin attribute a fingerprint needs', () => {
        assert.match(tags[0], /\sintegrity="sha384-[A-Za-z0-9+/]{64}"/);
        assert.match(tags[0], /\scrossorigin="anonymous"/);
    });
    it('the security policy lets the script load, send its count, and fall back to an image', () => {
        assert.ok(directive('script-src').split(' ').includes('https://gc.zgo.at'), directive('script-src'));
        assert.ok(directive('connect-src').split(' ').includes(COUNTER), directive('connect-src'));
        assert.ok(directive('img-src').split(' ').includes(COUNTER), directive('img-src'));
    });
    it('the image rule stays as narrow as before apart from the counter address', () => {
        assert.equal(directive('img-src'), `img-src 'self' data: ${COUNTER}`);
    });
});
