#!/usr/bin/env python3
"""D26 analysis, Python (standard library only). Implements ANALYSIS_SPEC.md.
Run: python3 -I py/analysis.py   (paths resolved from this file's location)."""
import bisect, calendar, csv, json, math, os, sys
from collections import defaultdict, Counter
from itertools import chain
from operator import itemgetter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
OUT = HERE
HMS = 3600000.0


def jl(name):
    with open(os.path.join(DATA, name)) as f:
        return [json.loads(l) for l in f if l.strip()]


def iso_ms(s):
    # 'YYYY-MM-DDTHH:MM:SS[.fff](Z|+00:00)'
    s = s.replace('Z', '').replace('+00:00', '')
    main, _, frac = s.partition('.')
    t = calendar.timegm(__import__('time').strptime(main, '%Y-%m-%dT%H:%M:%S'))
    ms = int(round(float('0.' + frac) * 1000)) if frac else 0
    return t * 1000 + ms


def day_of(ms):
    return __import__('time').strftime('%Y-%m-%d', __import__('time').gmtime(ms // 1000))


class Series:
    def __init__(self, name):
        with open(os.path.join(DATA, name)) as f:
            rows = json.load(f)['rows']
        self.t = []
        self.v = []
        for r in rows:
            if r[1] is None or r[1] == '':
                continue
            self.t.append(iso_ms(r[0]))
            self.v.append(float(r[1]))
        assert all(self.t[i] <= self.t[i + 1] for i in range(len(self.t) - 1))

    def reading(self, x):
        if x is None:
            return None
        i = bisect.bisect_right(self.t, x) - 1
        if i < 0:
            return None
        if x - self.t[i] > 30 * 60 * 1000:
            return None
        return self.v[i]


def mult(q):
    return 4139.0 * max(q, 1000) ** (-0.5963) / 25.8


def interp(points, H):
    """points: list of (ha, cfs) sorted by ha."""
    if not points:
        return None
    before = None
    after = None
    for p in points:
        if p[0] <= H:
            before = p
    for p in points:
        if p[0] >= H:
            after = p
            break
    if before is not None and after is not None and before is not after:
        if before[0] == after[0]:
            return after[1]
        return before[1] + (after[1] - before[1]) * (H - before[0]) / (after[0] - before[0])
    if after is not None:
        return after[1]
    if before is not None:
        return before[1]
    return None


def mkpoints(pts, now):
    return [((p[0] - now) / HMS, p[2] * 1000.0) for p in pts]


def f0_from(points, lfq, Tread_h, offset_mode='normal', off_override=None):
    """Return F0 (unrounded) given points, observed lfq, read-ahead hours."""
    if off_override is not None:
        offset = off_override
    else:
        off0 = interp(points, 0)
        if off0 is None or off0 == 0:
            off0 = points[0][1]
        offset = (lfq - off0) if (lfq != 0 and off0 != 0) else 0
    raw = interp(points, Tread_h)
    return max(0.0, raw + offset)


def quant7(xs, p):
    n = len(xs)
    h = (n - 1) * p
    f = int(math.floor(h))
    if f + 1 >= n:
        return xs[f]
    return xs[f] + (h - f) * (xs[f + 1] - xs[f])


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return None
    if n % 2:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2.0


notes_ambig = []
counts = []  # (category, reason, n)


def cnt(cat, reason, n):
    counts.append((cat, reason, n))


def main():
    lf = Series('lf.json')
    por = Series('por.json')
    nws = jl('nws_fc.jsonl')
    times = {r['t']: r for r in jl('nws_fc_times.jsonl')}
    ticks = {r['t']: r for r in jl('tick_log.jsonl')}
    pending = jl('forecast_pending.jsonl')

    # ------------------------------------------------------------ C. issue rows
    T0, T1 = '2026-11-25T00:00:00Z', '2026-12-27T06:00:59Z'
    cand = [r for r in nws if T0 <= r['t'] <= T1]
    cnt('rows', 'nws_fc_total', len(nws))
    cnt('rows', 'candidate_in_window', len(cand))
    drops = Counter()
    usable = []
    out_tab = Counter()
    for r in cand:
        out_tab[('nws_fc.out', str(r['out']))] += 1
        tk = ticks.get(r['t'])
        if tk is not None:
            out_tab[('tick_log.out', str(tk['out']))] += 1
        if r['why'] is not None:
            drops['why_not_null'] += 1
            continue
        if not r['pts']:
            drops['no_pts'] += 1
            continue
        if tk is None or r['t'] not in times:
            drops['no_tick'] += 1
            continue
        if r['lfq'] is None or r['fin'] is None or not (r['lfq'] > 0) or not (r['fin'] > 0):
            drops['no_lfq_or_fin'] += 1
            continue
        usable.append(r)
    for k in ('why_not_null', 'no_pts', 'no_tick', 'no_lfq_or_fin'):
        cnt('drop_issue_rows', k, drops[k])
    cnt('rows', 'usable', len(usable))
    for (a, b), n in sorted(out_tab.items()):
        cnt('out_values_candidate_rows', a + '=' + b, n)
    usable.sort(key=lambda r: r['t'])

    # ------------------------------------------------------------ checks: in.lfq vs lf reading
    checks = []  # (check, key, a, b, diffpct, flag)
    over2 = 0
    nchk = 0
    for r in cand:
        if r['lfq'] is None or r['lfT'] is None:
            continue
        v = lf.reading(r['lfT'])
        if v is None:
            checks.append(('lfq_vs_usgs', r['t'], r['lfq'], '', '', 'usgs_missing'))
            continue
        d = 100.0 * (r['lfq'] - v) / v if v else float('nan')
        nchk += 1
        flag = 'over2pct' if abs(d) > 2 else ''
        if flag:
            over2 += 1
        if abs(d) > 0:
            checks.append(('lfq_vs_usgs', r['t'], r['lfq'], v, round(d, 6), flag))
    cnt('checks', 'lfq_vs_usgs_rows_compared', nchk)
    cnt('checks', 'lfq_vs_usgs_rows_nonzero_diff', sum(1 for c in checks if c[0] == 'lfq_vs_usgs' and c[5] != 'usgs_missing'))
    cnt('checks', 'lfq_vs_usgs_rows_over_2pct', over2)

    # ------------------------------------------------------------ per-row construction
    rows = []  # dicts for usable rows
    prev_r = None
    for r in usable:
        tm = times[r['t']]
        tk = ticks[r['t']]
        ft = tm['ft']
        fin = r['fin']
        lfq = r['lfq']
        Tf = 6.5 * mult(fin)
        pts = r['pts']
        points = mkpoints(pts, ft)
        allFuture = pts[0][0] > ft
        gf = tk.get('gf2lf')
        d = {'t': r['t'], 'ft': ft, 'lfq': lfq, 'fin': fin, 'Tf': Tf, 'gf': gf,
             'allFuture': allFuture, 'rst': tk.get('rst'), 'day': day_of(ft),
             'age': (ft - r['iss']) / HMS if r['iss'] is not None else None,
             'last': pts[-1][0]}
        # previous-row offset for F0-p
        prev_off = 0.0
        if allFuture and prev_r is not None:
            pp = mkpoints(prev_r['pts'], ft)
            io = interp(pp, 0)
            if io is not None and prev_r['pts'][0][0] <= ft:
                prev_off = lfq - io
        for h in (6, 12, 24, 48):
            F0 = f0_from(points, lfq, h + Tf)
            d['F0_%d' % h] = F0
            d['F0p0_%d' % h] = f0_from(points, lfq, h + Tf, off_override=0.0) if allFuture else F0
            d['F0p_%d' % h] = f0_from(points, lfq, h + Tf, off_override=prev_off) if allFuture else F0
            d['F0t_%d' % h] = f0_from(points, lfq, h + gf) if gf is not None else None
            d['P_%d' % h] = float(lfq)
            d['E_%d' % h] = float(fin)
            s = ft + h * HMS
            d['Y1_%d' % h] = lf.reading(s + gf * HMS) if gf is not None else None
            d['Y2_%d' % h] = lf.reading(s + Tf * HMS)
            d['Y3_%d' % h] = lf.reading(s)
            # R
            hist = tk.get('histts')
            porT = tk.get('porqT')
            Rv = None
            inside = False
            if not tk.get('nohist') and hist is not None and porT is not None and gf is not None \
                    and tk.get('lfqT') is not None:
                uStar = min(hist + h * HMS, porT)
                uLF = hist - gf * HMS - (ft - tk['lfqT'])
                q1 = por.reading(uStar)
                q2 = por.reading(uLF)
                if q1 is not None and q2 is not None:
                    Rv = lfq + q1 - q2
                inside = (hist + h * HMS <= porT)
            d['R_%d' % h] = Rv
            d['in_%d' % h] = inside
        # backed
        d['backed'] = pts[-1][0] >= ft + (48 + Tf) * HMS
        rows.append(d)
        prev_r = r

    # por check
    npc = 0
    nover = 0
    for r in usable:
        tk = ticks[r['t']]
        if tk.get('porqT') is None or tk.get('porq') is None:
            continue
        v = por.reading(tk['porqT'])
        if v is None:
            checks.append(('porq_vs_usgs', r['t'], tk['porq'], '', '', 'usgs_missing'))
            continue
        dd = 100.0 * (tk['porq'] - v) / v if v else float('nan')
        npc += 1
        fl = 'over2pct' if abs(dd) > 2 else ''
        if fl:
            nover += 1
        if dd != 0:
            checks.append(('porq_vs_usgs', r['t'], tk['porq'], v, round(dd, 6), fl))
    cnt('checks', 'porq_vs_usgs_rows_compared', npc)
    cnt('checks', 'porq_vs_usgs_rows_over_2pct', nover)

    # f0_rows.csv
    with open(os.path.join(OUT, 'f0_rows.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['t', 'ft', 'F0_6', 'F0_12', 'F0_24', 'F0_48'])
        for d in rows:
            w.writerow([d['t'], d['ft']] + ['%.6f' % d['F0_%d' % h] for h in (6, 12, 24, 48)])

    # ------------------------------------------------------------ rises
    H = {}
    u = iso_ms('2026-11-21T00:00:00Z')
    uend = iso_ms('2026-12-29T13:00:00Z')
    hours = []
    while u <= uend:
        hours.append(u)
        H[u] = lf.reading(u)
        u += int(HMS)
    HH = [H[u] for u in hours]
    nH = len(hours)
    SPANS = [('2026-11-25T00:00:00Z', '2026-11-27T00:00:00Z', '2026-12-01T00:00:00Z'),
             ('2026-12-06T00:00:00Z', '2026-12-08T12:00:00Z', '2026-12-12T00:00:00Z'),
             ('2026-12-13T00:00:00Z', '2026-12-15T12:00:00Z', '2026-12-19T12:00:00Z'),
             ('2026-12-23T00:00:00Z', '2026-12-25T06:00:00Z', '2026-12-27T06:00:00Z')]
    found = []
    for s0, s1, pe in SPANS:
        s0, s1, pe = iso_ms(s0), iso_ms(s1), iso_ms(pe)
        cands = [(H[u], u) for u in hours if s0 <= u <= s1 and H[u] is not None]
        ha, a = min(cands, key=lambda x: (x[0], x[1]))
        pc = [(H[u], u) for u in hours if a <= u <= pe and H[u] is not None]
        hp, p = max(pc, key=lambda x: (x[0], -x[1]))
        found.append((a, ha, p, hp, False))
    sc0 = iso_ms(T0)
    sc1 = iso_ms(T1)
    inside_found = [x for x in found if sc0 <= x[0] <= sc1]

    def fmt(ms):
        return __import__('time').strftime('%Y-%m-%dT%H:%M:%SZ', __import__('time').gmtime(ms // 1000))
    with open(os.path.join(OUT, 'rises.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['k', 'a', 'H_a', 'p', 'H_p', 'a_in_scored_window', 'peak_hit_series_end'])
        for k, x in enumerate(found, 1):
            w.writerow([k, fmt(x[0]), '%.6f' % x[1], fmt(x[2]), '%.6f' % x[3],
                        'yes' if sc0 <= x[0] <= sc1 else 'no', 'yes' if x[4] else 'no'])
    cnt('rises', 'found_total', len(found))
    cnt('rises', 'found_with_a_in_scored_window', len(inside_found))
    if len(inside_found) != 4:
        with open(os.path.join(OUT, 'NOTES.md'), 'w') as f:
            f.write('# NOTES (Python)\n\nSTOPPED before scoring: the rise rule found %d rises starting inside the scored '
                    'window (spec requires exactly 4). See rises.csv. No rule was adjusted.\n' % len(inside_found))
        write_counts()
        print('STOP: rises inside window =', len(inside_found))
        for x in found:
            print(fmt(x[0]), x[1], fmt(x[2]), x[3], x[4])
        return
    rise_win = []
    for (a, ha, p, hp, _) in inside_found:
        rise_win.append((a - 24 * HMS, p))
    for d in rows:
        flags = [rw[0] <= d['ft'] <= rw[1] for rw in rise_win]
        d['rise_k'] = flags
        d['rise'] = any(flags)

    # ------------------------------------------------------------ pair sets & subsets
    def band(a):
        if a is None:
            return None
        if a < 12:
            return '0-12'
        if a < 24:
            return '12-24'
        if a < 36:
            return '24-36'
        if a < 48:
            return '36-48'
        return '48+'

    def subset_preds(h):
        P = {}
        P['all'] = lambda d: True
        for s in ('rising', 'steady', 'falling'):
            P['trend_' + s] = (lambda s: lambda d: d['rst'] == s)(s)
        P['flow_lt6k'] = lambda d: d['lfq'] < 6000
        P['flow_6to25k'] = lambda d: 6000 <= d['lfq'] < 25000
        P['flow_ge25k'] = lambda d: d['lfq'] >= 25000
        P['a3p'] = lambda d: d['allFuture']
        P['not_a3p'] = lambda d: not d['allFuture']
        P['rise'] = lambda d: d['rise']
        for k in range(4):
            P['rise_%d' % (k + 1)] = (lambda k: lambda d: d['rise_k'][k])(k)
            P['no_rise_%d' % (k + 1)] = (lambda k: lambda d: not d['rise_k'][k])(k)
            P['a3p&no_rise_%d' % (k + 1)] = (lambda k: lambda d: d['allFuture'] and not d['rise_k'][k])(k)
            P['trend_rising&no_rise_%d' % (k + 1)] = (lambda k: lambda d: d['rst'] == 'rising' and not d['rise_k'][k])(k)
        if h == 48:
            P['backed'] = lambda d: d['backed']
            P['held'] = lambda d: not d['backed']
            for b in ('0-12', '12-24', '24-36', '36-48', '48+'):
                P['backed_age' + b] = (lambda b: lambda d: d['backed'] and band(d['age']) == b)(b)
                P['held_age' + b] = (lambda b: lambda d: (not d['backed']) and band(d['age']) == b)(b)
        return P

    ARMS = [('F0', 'F0_'), ('F0-p0', 'F0p0_'), ('F0-p', 'F0p_'), ('F0-t', 'F0t_'), ('P', 'P_'), ('E', 'E_')]
    DIFFS = ['P', 'E', 'F0-p0', 'F0-p', 'F0-t']
    TRUTHS = ['Y1', 'Y2', 'Y3']

    # boot indices
    def read_boot(name):
        res = defaultdict(list)
        with open(os.path.join(DATA, name)) as f:
            rd = csv.reader(f)
            next(rd)
            for r_, s_, dy in rd:
                res[int(r_)].append((int(s_), dy))
        out = []
        for r_ in sorted(res):
            sl = sorted(res[r_])
            out.append([dy for _, dy in sl])
        return out
    boots = {'b3': read_boot('boot_idx_b3.csv'), 'b5': read_boot('boot_idx_b5.csv')}
    boot_days = sorted({dy for b in boots.values() for rs in b for dy in rs})
    didx = {dy: i for i, dy in enumerate(boot_days)}
    getters = {}
    for bn, bl in boots.items():
        gs = []
        for rs in bl:
            ix = [didx[dy] for dy in rs]
            if len(ix) == 1:
                ix = ix * 1
                gs.append((lambda i: (lambda arr: (arr[i],)))(ix[0]))
            else:
                gs.append(itemgetter(*ix))
        getters[bn] = gs
    cnt('bootstrap', 'b3_resamples', len(boots['b3']))
    cnt('bootstrap', 'b5_resamples', len(boots['b5']))
    row_days = {d['day'] for d in rows}
    cnt('bootstrap', 'usable_row_days_not_in_index', len(row_days - set(boot_days)))
    ND = len(boot_days)

    results = []  # dict rows
    metricstore = {}  # (kind,truth,h,subset,arm) -> value
    diffstore = {}    # (truth,h,subset,arm,block) -> (n,val,lo,hi,skips)

    def add(kind, truth, h, subset, arm, ref, block, n, value, lo='', hi='', skips=''):
        def f6(x):
            return x if x == '' or x is None else '%.6f' % x
        results.append((kind, truth, h, subset, arm, ref, block, n, f6(value), f6(lo), f6(hi), skips))

    def bootdiff(items, bn):
        """items: list of (dayidx, absX, absF0). Return (lo,hi,skips)."""
        sd = [0.0] * ND
        nn = [0] * ND
        for di, ax, af in items:
            if di is None:
                continue
            sd[di] += ax - af
            nn[di] += 1
        Ds = []
        skips = 0
        for g in getters[bn]:
            N = sum(g(nn))
            if N == 0:
                skips += 1
                continue
            Ds.append(sum(g(sd)) / N)
        if not Ds:
            return None, None, skips
        Ds.sort()
        return quant7(Ds, 0.025), quant7(Ds, 0.975), skips

    for truth in TRUTHS:
        ti = TRUTHS.index(truth) + 1
        for h in (6, 12, 24, 48):
            ykey = 'Y%d_%d' % (ti, h)
            # truth counts
            miss = sum(1 for d in rows if d[ykey] is None)
            low = sum(1 for d in rows if d[ykey] is not None and d[ykey] < 500)
            cnt('truth_drop', '%s_h%d_missing' % (truth, h), miss)
            cnt('truth_drop', '%s_h%d_below500' % (truth, h), low)
            main = []
            armmiss = Counter()
            for d in rows:
                y = d[ykey]
                if y is None or y < 500:
                    continue
                ok = True
                for an, pre in ARMS:
                    if d[pre + str(h)] is None:
                        armmiss[an] += 1
                        ok = False
                if not ok:
                    continue
                main.append(d)
            for an, n in sorted(armmiss.items()):
                cnt('main_set_drop', '%s_h%d_arm_%s_missing' % (truth, h, an), n)
            cnt('pair_sets', '%s_h%d_main' % (truth, h), len(main))
            Rany = [d for d in main if d['R_%d' % h] is not None]
            Rset = [d for d in Rany if d['in_%d' % h]]
            cnt('pair_sets', '%s_h%d_R_present_all' % (truth, h), len(Rany))
            cnt('pair_sets', '%s_h%d_R_set_inside' % (truth, h), len(Rset))
            cnt('pair_sets', '%s_h%d_R_missing_in_main' % (truth, h), len(main) - len(Rany))
            preds = subset_preds(h)

            def errs(d, pre):
                y = d[ykey]
                v = d[pre + str(h)]
                e = 100.0 * (v - y) / y
                return e

            for setname, S in (('', main), ('Rset:', Rset), ('Rany:', Rany)):
                for sname, pr in preds.items():
                    if setname == 'Rany:' and sname != 'all':
                        continue
                    sub = [d for d in S if pr(d)]
                    arms = list(ARMS) + ([('R', 'R_')] if setname else [])
                    E = {}
                    for an, pre in arms:
                        E[an] = [errs(d, pre) for d in sub]
                    for an, pre in arms:
                        es = E[an]
                        n = len(es)
                        ab = [abs(x) for x in es]
                        sn = setname + sname
                        add('metric:n', truth, h, sn, an, '', '', n, float(n))
                        if n:
                            mae = sum(ab) / n
                            add('metric:mae', truth, h, sn, an, '', '', n, mae)
                            add('metric:medae', truth, h, sn, an, '', '', n, median(ab))
                            add('metric:mse', truth, h, sn, an, '', '', n, sum(es) / n)
                            add('metric:p25', truth, h, sn, an, '', '', n, 100.0 * sum(1 for x in ab if x > 25) / n)
                            metricstore[('mae', truth, h, sn, an)] = mae
                            metricstore[('mse', truth, h, sn, an)] = sum(es) / n
                        metricstore[('n', truth, h, sn, an)] = n
                    # diffs
                    dl = (['R'] if setname else DIFFS)
                    items_day = [didx.get(d['day']) for d in sub]
                    abF0 = [abs(x) for x in E['F0']]
                    for X in dl:
                        abX = [abs(x) for x in E[X]]
                        n = len(sub)
                        sn = setname + sname
                        if n == 0:
                            for bn in ('b3', 'b5'):
                                add('diff', truth, h, sn, X, 'F0', bn, 0, '', '', '', '')
                            continue
                        Dval = sum(abX) / n - sum(abF0) / n
                        items = list(zip(items_day, abX, abF0))
                        blocks = ['b3']
                        if not (('no_rise' in sname) or '&' in sname):
                            blocks.append('b5')
                        for bn in blocks:
                            lo_, hi_, sk = bootdiff(items, bn)
                            add('diff', truth, h, sn, X, 'F0', bn, n, Dval,
                                '' if lo_ is None else lo_, '' if hi_ is None else hi_, sk)
                            diffstore[(truth, h, sn, X, bn)] = (n, Dval, lo_, hi_, sk)

    results.sort(key=lambda r: tuple(str(x) for x in (r[0], r[1], r[2], r[3], r[4], r[5], r[6])))
    with open(os.path.join(OUT, 'results_python.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['kind', 'truth', 'h', 'subset', 'arm', 'ref', 'block', 'n', 'value', 'lo', 'hi', 'skips'])
        for r in results:
            w.writerow(r)

    # ------------------------------------------------------------ verdicts
    def D(truth, h, sub, X, bn='b3'):
        return diffstore.get((truth, h, sub, X, bn))

    def hi_of(truth, h, sub, X, bn='b3'):
        v = D(truth, h, sub, X, bn)
        return None if v is None else v[3]

    def lo_of(truth, h, sub, X, bn='b3'):
        v = D(truth, h, sub, X, bn)
        return None if v is None else v[2]

    def le(a, b):
        return a is not None and a <= b

    def rule1(truth, X, h):
        def intervalok(sub, bn):
            return le(hi_of(truth, h, sub, X, bn), -1.0)
        mae_r = metricstore.get(('mae', truth, h, 'trend_rising', X))
        mae_f = metricstore.get(('mae', truth, h, 'trend_rising', 'F0'))
        mse_r = metricstore.get(('mse', truth, h, 'trend_rising', X))
        mse_f = metricstore.get(('mse', truth, h, 'trend_rising', 'F0'))
        base = intervalok('all', 'b3')
        rising = (mae_r is not None and mae_f is not None and mae_r - mae_f <= 0.5 and mse_r >= mse_f)
        rob = intervalok('all', 'b5')
        robd = []
        for k in range(1, 5):
            ok = intervalok('no_rise_%d' % k, 'b3')
            sn = 'trend_rising&no_rise_%d' % k
            a1 = metricstore.get(('mae', truth, h, sn, X))
            a2 = metricstore.get(('mae', truth, h, sn, 'F0'))
            s1 = metricstore.get(('mse', truth, h, sn, X))
            s2 = metricstore.get(('mse', truth, h, sn, 'F0'))
            if a1 is not None and a2 is not None:
                ok = ok and (a1 - a2 <= 0.5 and s1 >= s2)
            robd.append(ok)
        robust = rob and all(robd)
        v = 'PROPOSE' if (base and rising and robust) else 'KEEP'
        dv = D(truth, h, 'all', X)
        txt = 'D=%s lo=%s hi=%s | rising: maeX-maeF0=%s mseX=%s mseF0=%s | b5hi=%s | no_rise hi=%s' % (
            fm(dv[1] if dv else None), fm(dv[2] if dv else None), fm(dv[3] if dv else None),
            fm(None if mae_r is None else mae_r - mae_f), fm(mse_r), fm(mse_f),
            fm(hi_of(truth, h, 'all', X, 'b5')), ','.join(fm(hi_of(truth, h, 'no_rise_%d' % k, X)) for k in range(1, 5)))
        return v, txt

    def rule2(truth, sfx=''):
        def cond_prop(sub, bn):
            h_ok = le(hi_of(truth, 6, sub, 'F0-p0', bn), -1.0) or le(hi_of(truth, 12, sub, 'F0-p0', bn), -1.0)
            return h_ok and all(le(hi_of(truth, h, sub, 'F0-p0', bn), 0.5) for h in (6, 12, 24, 48))
        base = cond_prop('a3p', 'b3')
        rob = cond_prop('a3p', 'b5') and all(cond_prop('a3p&no_rise_%d' % k, 'b3') for k in range(1, 5))
        close = True
        for h in (6, 12, 24, 48):
            lo_ = lo_of(truth, h, 'a3p', 'F0-p0')
            hi_ = hi_of(truth, h, 'a3p', 'F0-p0')
            if lo_ is None or hi_ is None or not (lo_ >= -0.5 and hi_ <= 0.5):
                close = False
        if base and rob:
            v = 'PROPOSE'
        elif close:
            v = 'CLOSE'
        else:
            v = 'UNCLEAR'
        txt = '; '.join('h%d n=%s D=%s [%s,%s]' % (h, (D(truth, h, 'a3p', 'F0-p0') or ['NA'])[0],
                                                  fm((D(truth, h, 'a3p', 'F0-p0') or [0, None])[1]),
                                                  fm(lo_of(truth, h, 'a3p', 'F0-p0')), fm(hi_of(truth, h, 'a3p', 'F0-p0')))
                        for h in (6, 12, 24, 48))
        return v, txt

    def rule5(truth):
        def prop(sub, bn):
            return le(hi_of(truth, 6, sub, 'R', bn), -1.0) or le(hi_of(truth, 12, sub, 'R', bn), -1.0)
        base = prop('Rset:all', 'b3')
        rob = prop('Rset:all', 'b5') and all(prop('Rset:no_rise_%d' % k, 'b3') for k in range(1, 5))
        ok_h = []
        for h in (6, 12):
            lo_ = lo_of(truth, h, 'Rset:all', 'R')
            hi_ = hi_of(truth, h, 'Rset:all', 'R')
            ok_h.append(lo_ is not None and hi_ is not None and ((lo_ >= -0.5 and hi_ <= 0.5) or lo_ > 0))
        if base and rob:
            v = 'PROPOSE'
        elif all(ok_h):
            v = 'CLOSE'
        else:
            v = 'UNCLEAR'
        txt = '; '.join('h%d n=%s D=%s [%s,%s]' % (h, (D(truth, h, 'Rset:all', 'R') or ['NA'])[0],
                                                  fm((D(truth, h, 'Rset:all', 'R') or [0, None])[1]),
                                                  fm(lo_of(truth, h, 'Rset:all', 'R')), fm(hi_of(truth, h, 'Rset:all', 'R')))
                        for h in (6, 12))
        return v, txt

    def fm(x):
        return 'NA' if x is None else '%.4f' % x

    vrows = []
    for X in ('P', 'E'):
        for h in (6, 12, 24):
            v1, t1 = rule1('Y1', X, h)
            v2, t2 = rule1('Y2', X, h)
            v3, t3 = rule1('Y3', X, h)
            vrows.append(('1:' + X, h, v1, t1, v2, v3, 'yes' if (v2 != v1 or v3 != v1) else 'no'))
    v1, t1 = rule2('Y1')
    v2, _ = rule2('Y2')
    v3, _ = rule2('Y3')
    vrows.append(('2:F0-p0@a3p', 'all', v1, t1, v2, v3, 'yes' if (v2 != v1 or v3 != v1) else 'no'))
    # rule 3
    r3 = {}
    detail = []
    for tr in ('Y2', 'Y3'):
        for h in (6, 12, 24, 48):
            hh = hi_of(tr, h, 'all', 'F0-t')
            detail.append('%s h%d hi=%s' % (tr, h, fm(hh)))
            if hh is not None and hh > 0.5:
                r3[(tr, h)] = True
    vrows.append(('3:F0-t', 'all', 'NOT_RECOMMENDED' if r3 else 'RECOMMEND', '; '.join(detail), 'n/a', 'n/a', 'n/a'))
    # rule 4
    d4 = []
    for h in (48,):
        for tr in ('Y1',):
            for sub in ('backed', 'held') + tuple('%s_age%s' % (a, b) for a in ('backed', 'held')
                                                  for b in ('0-12', '12-24', '24-36', '36-48', '48+')):
                m = metricstore.get(('mae', tr, h, sub, 'F0'))
                n = metricstore.get(('n', tr, h, sub, 'F0'))
                d4.append('%s n=%s maeF0=%s' % (sub, n, fm(m)))
    vrows.append(('4:A3r', 48, 'REPORTED', '; '.join(d4), 'n/a', 'n/a', 'n/a'))
    v1, t1 = rule5('Y1')
    v2, _ = rule5('Y2')
    v3, _ = rule5('Y3')
    vrows.append(('5:R@inside', '6,12', v1, t1, v2, v3, 'yes' if (v2 != v1 or v3 != v1) else 'no'))
    with open(os.path.join(OUT, 'verdicts.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rule', 'h', 'verdict', 'numbers', 'verdict_Y2', 'verdict_Y3', 'flips'])
        for r in vrows:
            w.writerow(r)

    # ------------------------------------------------------------ fidelity gate
    fid = []
    nws_ok = []  # usable rows with ft
    for r in usable:
        nws_ok.append((times[r['t']]['ft'], r))
    nws_ok.sort(key=lambda x: x[0])
    fts = [x[0] for x in nws_ok]
    # all usable rows irrespective of the candidate window
    allus = []
    for r in nws:
        tk = ticks.get(r['t'])
        if r['why'] is None and r['pts'] and tk is not None and r['t'] in times and \
                r['lfq'] is not None and r['fin'] is not None and r['lfq'] > 0 and r['fin'] > 0:
            allus.append((times[r['t']]['ft'], r))
    allus.sort(key=lambda x: x[0])
    fts = [x[0] for x in allus]
    nofind = 0
    for p in pending:
        dd = p['d']
        ca = iso_ms(dd['createdAt'])
        i = bisect.bisect_right(fts, ca) - 1
        if i < 0 or not (fts[i] > ca - 70 * 60 * 1000):
            nofind += 1
            fid.append((p['id'], dd['createdAt'], dd['horizon'], dd['predictedCFS'], '', '', ''))
            continue
        r = allus[i][1]
        # issue-age sanity: no other row with ft<=ca has newer iss
        newest_iss = max(x[1]['iss'] for x in allus[:i + 1] if x[1]['iss'] is not None)
        if r['iss'] < newest_iss:
            cnt('fidelity', 'dropped_older_iss', 1)
            fid.append((p['id'], dd['createdAt'], dd['horizon'], dd['predictedCFS'], '', '', 'older_iss'))
            continue
        Tf = 6.5 * mult(r['fin'])
        pts_ = mkpoints(r['pts'], ca)
        reb = f0_from(pts_, dd['persistenceCFS'], dd['horizon'] + Tf)
        pct = 100.0 * (reb - dd['predictedCFS']) / dd['predictedCFS'] if dd['predictedCFS'] else float('nan')
        fid.append((p['id'], dd['createdAt'], dd['horizon'], dd['predictedCFS'], '%.6f' % reb, '%.6f' % pct, r['t']))
    loads = defaultdict(list)
    for x in fid:
        loads[x[1]].append(x)
    good = 0
    good_matched = 0
    matched_loads = 0
    for ca, lst in loads.items():
        allm = all(x[4] != '' for x in lst)
        if allm:
            matched_loads += 1
        if allm and all(abs(float(x[5])) <= 0.2 for x in lst):
            good += 1
    with open(os.path.join(OUT, 'fidelity.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'createdAt', 'horizon', 'predicted', 'rebuilt', 'pct_diff', 'nws_row_t'])
        for x in sorted(fid, key=lambda x: (x[1], x[2])):
            w.writerow(x)
    cnt('fidelity', 'pending_rows', len(pending))
    cnt('fidelity', 'pending_rows_no_nws_row_within_70min', nofind)
    cnt('fidelity', 'page_loads', len(loads))
    cnt('fidelity', 'page_loads_all_matched', matched_loads)
    cnt('fidelity', 'page_loads_all_horizons_within_0.2pct', good)
    cnt('fidelity', 'gate_share_pct_of_all_loads_x1000', int(round(100000.0 * good / max(1, len(loads)))))
    cnt('fidelity', 'gate_share_pct_of_matched_loads_x1000', int(round(100000.0 * good / max(1, matched_loads))))
    pdiffs = [abs(float(x[5])) for x in fid if x[5] != '']
    cnt('fidelity', 'rows_over_0.2pct', sum(1 for x in pdiffs if x > 0.2))
    cnt('fidelity', 'max_abs_pct_diff_x1000', int(round(1000 * max(pdiffs))) if pdiffs else 0)

    with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['check', 't', 'value_a', 'value_b', 'diff_pct', 'flag'])
        for c in checks:
            w.writerow(c)
    write_counts()
    print('rises:')
    for x in found:
        print(' ', fmt(x[0]), x[1], fmt(x[2]), x[3])
    print('usable', len(usable), dict(drops))
    print('fidelity: loads', len(loads), 'good', good, 'matched', matched_loads)
    for r in vrows:
        print(r[:3], r[4:], )


def write_counts():
    with open(os.path.join(OUT, 'counts.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['category', 'reason', 'n'])
        for c in counts:
            w.writerow(c)


if __name__ == '__main__':
    main()
