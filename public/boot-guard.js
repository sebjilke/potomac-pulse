// Potomac Pulse load guard (v39.24). Plan: analysis/v39.24-load-guard-plan-2026-12-29.md.
// Right after a deploy, a page served by the outgoing service worker can ask for an app file that the
// incoming worker has just removed from its cache and the server no longer has (404). The automatic update
// reload lives in that file, so the page would stay empty. This classic script runs before the app: if one of
// the app's own files (/assets/ on this origin) fails to load, it reloads the page, at most once in 5 minutes
// per tab. It listens only until the window load event. It never throws into the page.
(function () {
    'use strict';
    var KEY = 'pp-boot-reload';
    var GAP_MS = 300000;

    function isAppFile(t) {
        if (!t || !t.tagName) return false;
        var tag = String(t.tagName).toUpperCase();
        var url;
        if (tag === 'SCRIPT') url = t.src;
        else if (tag === 'LINK' && /(^|\s)(stylesheet|modulepreload)(\s|$)/i.test(t.rel || '')) url = t.href;
        else return false;
        if (!url) return false;
        var u = new URL(url, location.href);
        return u.origin === location.origin && u.pathname.indexOf('/assets/') === 0;
    }

    function onError(e) {
        try {
            if (!isAppFile(e && e.target)) return;
            var now = Date.now();
            var last = Number(sessionStorage.getItem(KEY)) || 0;
            if (last && now - last >= 0 && now - last < GAP_MS) return;
            sessionStorage.setItem(KEY, String(now));
            if (Number(sessionStorage.getItem(KEY)) !== now) return; // storage did not keep it: no reload, no loop
            location.reload();
        } catch (err) {
            // never break the page
        }
    }

    window.addEventListener('error', onError, true);
    window.addEventListener('load', function () { window.removeEventListener('error', onError, true); });
})();
