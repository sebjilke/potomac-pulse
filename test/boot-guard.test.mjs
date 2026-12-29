// v39.24: the load guard (public/boot-guard.js), run as real source in node:vm with a fake browser.
// Plan analysis/v39.24-load-guard-plan-2026-12-29.md (version 2). The fake window delivers element load errors
// to capture-phase listeners only, as a browser does (load errors do not bubble), so a guard without capture fails.
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import vm from 'node:vm';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SRC = readFileSync(resolve(root, 'public/boot-guard.js'), 'utf8');
const ORIGIN = 'https://potomac-pulse.netlify.app';

function boot({ store = new Map(), storageThrows = false, now = 1_800_000_000_000 } = {}) {
    const listeners = [];
    const state = { reloads: 0, now };
    const storage = {
        getItem: (k) => { if (storageThrows) throw new Error('denied'); return store.has(k) ? store.get(k) : null; },
        setItem: (k, v) => { if (storageThrows) throw new Error('denied'); store.set(k, String(v)); }
    };
    const window = {
        addEventListener: (type, fn, capture) => listeners.push({ type, fn, capture: capture === true || capture?.capture === true }),
        removeEventListener: (type, fn, capture) => {
            const c = capture === true || capture?.capture === true;
            const i = listeners.findIndex((l) => l.type === type && l.fn === fn && l.capture === c);
            if (i >= 0) listeners.splice(i, 1);
        }
    };
    const FakeDate = { now: () => state.now };
    const ctx = { window, sessionStorage: storage, location: { href: ORIGIN + '/', origin: ORIGIN, reload: () => { state.reloads++; } }, URL, Date: FakeDate };
    vm.runInNewContext(SRC, ctx);
    // Element load error: capture listeners only. Runtime error: an ErrorEvent with no element target.
    const loadError = (target) => { for (const l of listeners.filter((x) => x.type === 'error' && x.capture)) l.fn({ target }); };
    const runtimeError = () => { for (const l of listeners.filter((x) => x.type === 'error')) l.fn({ target: window, message: 'boom' }); };
    const fireLoad = () => { for (const l of listeners.filter((x) => x.type === 'load')) l.fn({}); };
    return { state, store, listeners, loadError, runtimeError, fireLoad };
}
const script = (src) => ({ tagName: 'SCRIPT', src });
const link = (rel, href) => ({ tagName: 'LINK', rel, href });
const IMG = { tagName: 'IMG', src: ORIGIN + '/assets/x.png' };

describe('v39.24 load guard', () => {
    it('registers its error listener in the capture phase', () => {
        const g = boot();
        assert.ok(g.listeners.some((l) => l.type === 'error' && l.capture), 'capture-phase error listener');
        assert.equal(g.state.reloads, 0, 'loading the guard alone never reloads');
    });
    it('a 404 of an app script under /assets/ reloads once and records the time', () => {
        const g = boot();
        g.loadError(script(ORIGIN + '/assets/index-D7Tx8mMk.js'));
        assert.equal(g.state.reloads, 1);
        assert.equal(g.store.get('pp-boot-reload'), String(g.state.now));
    });
    it('a second error within 5 minutes does not reload; one after 5 minutes does', () => {
        const store = new Map();
        const a = boot({ store });
        a.loadError(script(ORIGIN + '/assets/a.js'));
        const b = boot({ store, now: a.state.now + 299_999 });
        b.loadError(script(ORIGIN + '/assets/a.js'));
        assert.equal(b.state.reloads, 0, 'within 5 minutes');
        const c = boot({ store, now: a.state.now + 300_000 });
        c.loadError(script(ORIGIN + '/assets/a.js'));
        assert.equal(c.state.reloads, 1, 'after 5 minutes');
    });
    it('a stored time in the future (clock moved back) does not switch the guard off', () => {
        const store = new Map([['pp-boot-reload', String(1_800_000_000_000 + 3_600_000)]]);
        const g = boot({ store });
        g.loadError(script(ORIGIN + '/assets/a.js'));
        assert.equal(g.state.reloads, 1);
    });
    it('a stylesheet or modulepreload link under /assets/ reloads', () => {
        const a = boot(); a.loadError(link('stylesheet', ORIGIN + '/assets/index.css')); assert.equal(a.state.reloads, 1);
        const b = boot(); b.loadError(link('modulepreload', '/assets/chunk.js')); assert.equal(b.state.reloads, 1);
    });
    it('ignores other origins, other paths, images, other link types and runtime errors', () => {
        const g = boot();
        g.loadError(script('https://gc.zgo.at/count.v5.js'));
        g.loadError(script('https://cdn.example.com/assets/x.js')); // other origin, same path
        g.loadError(script(ORIGIN + '/boot-guard.js'));
        g.loadError(script(ORIGIN + '/other/assets/x.js'));
        g.loadError(IMG);
        g.loadError(link('icon', ORIGIN + '/assets/icon.png'));
        g.loadError(script(''));
        g.loadError(null);
        g.runtimeError();
        assert.equal(g.state.reloads, 0);
    });
    it('storage that throws: no reload and no exception', () => {
        const g = boot({ storageThrows: true });
        assert.doesNotThrow(() => g.loadError(script(ORIGIN + '/assets/a.js')));
        assert.equal(g.state.reloads, 0);
    });
    it('storage that silently drops writes: no reload (no loop)', () => {
        const store = new Map(); store.set = () => store; // writes vanish
        const g = boot({ store });
        g.loadError(script(ORIGIN + '/assets/a.js'));
        assert.equal(g.state.reloads, 0);
    });
    it('stops listening at the window load event', () => {
        const g = boot();
        g.fireLoad();
        assert.ok(!g.listeners.some((l) => l.type === 'error'), 'error listener removed');
        g.loadError(script(ORIGIN + '/assets/late-chunk.js'));
        assert.equal(g.state.reloads, 0);
    });
});

describe('v39.24 load guard: the page loads it first', () => {
    const html = readFileSync(resolve(root, 'index.html'), 'utf8');
    it('index.html has exactly one guard tag, in <head>, before every other script, plain (no async, defer or type)', () => {
        const tags = [...html.matchAll(/<script\b[^>]*>/g)].map((m) => ({ tag: m[0], at: m.index }));
        const guard = tags.filter((t) => /boot-guard\.js/.test(t.tag));
        assert.equal(guard.length, 1);
        assert.equal(guard[0].tag, '<script src="/boot-guard.js">'); // opening tag: no async, defer or type
        assert.ok(html.includes('<script src="/boot-guard.js"></script>'), 'closed right away, no inline code');
        assert.ok(guard[0].at < html.indexOf('</head>'), 'in <head>');
        assert.equal(tags[0].tag, guard[0].tag, 'first script on the page');
    });
});
