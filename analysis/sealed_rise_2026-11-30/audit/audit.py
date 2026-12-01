# Independent audit program, written from PLAN.md sections 1-9 and 12 only.
# Run: python3 -I audit/audit.py  (from the study folder)
import math, os, sys
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'audit')
H = 3600000.0

def rnd(x):
    return math.floor(x + 0.5)

def iso_ms(s):
    s = s.replace('Z', '+00:00')
    return datetime.fromisoformat(s).timestamp() * 1000.0

def ms_iso(ms):
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

# ---------- readings ----------
series = {}
with open(os.path.join(BASE, 'data', 'readings_rise.csv')) as f:
    hdr = f.readline().strip().split(',')
    for line in f:
        p = line.rstrip('\n').split(',')
        r = dict(zip(hdr, p))
        key = (r['site'], r['parameter'])
        series.setdefault(key, [])
        v = r['value']
        if v == '':
            continue
        try:
            fv = float(v)
        except ValueError:
            continue
        if fv == -999999:
            continue
        series[key].append((float(r['t_ms']), fv))
for k in series:
    series[k].sort()
LF = series[('01646500', '00060')]
DR = series[('01646000', '00060')]
EF = series[('01644148', '00065')]

import bisect
def at(S, x):
    ts = [r for r, _ in S]
    i = bisect.bisect_left(ts, x)
    if i < len(ts) and ts[i] == x:
        return S[i][1]
    if x < ts[0] or x > ts[-1]:
        return None
    r0, v0 = S[i - 1]
    r1, v1 = S[i]
    if r1 - r0 > H:
        return None
    return v0 + (v1 - v0) * ((x - r0) / (r1 - r0))

# ---------- log ----------
rows = []
with open(os.path.join(BASE, 'data', 'tick_log_rise.csv')) as f:
    hdr = f.readline().strip().split(',')
    for line in f:
        p = line.rstrip('\n').split(',')
        rows.append(dict(zip(hdr, p)))
byhour = {}
dups = []
for r in rows:
    h = r['tick'][:13]
    if h in byhour:
        dups.append(r['tick'])
        if r['tick'] < byhour[h]['tick']:
            byhour[h] = r
    else:
        byhour[h] = r

def hour_list(start, n):
    t0 = iso_ms(start + ':00:00Z')
    return [ms_iso(t0 + i * H)[:13] for i in range(n)]

MAIN = hour_list('2026-11-28T12', 49)
CREEK = hour_list('2026-11-26T12', 31)
SEEN_LIMIT = iso_ms('2026-11-29T01:50:00Z')
CLOCKS = [('central', 1.0), ('long', 1.23), ('short', 0.30)]
FDR = 7.3 / 9.1

def per_run(h):
    r = byhour.get(h)
    if r is None:
        return {'hour': h, 'missing': True}
    d = {'hour': h, 'tick': r['tick'], 'missing': False, 'out': r['out']}
    t = iso_ms(r['tick'])
    L = float(r['lf_q']); a = (t - float(r['lf_qT'])) / H
    unc = float(r['corr_unc'])
    P = float(r['final_cfs']); N = rnd(unc)
    cap = float(r['ceil_lim']); capped = (r['ceil_bound'] == 'true')
    Qc = min(max(L, 1400.0), 20000.0)
    c0 = 98.2 * Qc ** -0.3935
    h3 = ms_iso(iso_ms(h + ':00:00Z') - 3 * H)[:13]
    r3 = byhour.get(h3)
    Y0 = rnd(L)
    if r3 is None or r3['lf_q'] == '':
        Y1 = Y0; L3 = None
    else:
        L3 = float(r3['lf_q'])
        Y1 = rnd(L + max(0.0, ((L - L3) / 3.0) * (c0 + a)))
    Qe = min(max(L, 1400.0), 12050.0)
    lag = math.exp(5.268869 - 0.352907 * math.log(Qe))
    S1 = at(EF, t - 0.64 * lag * H)
    S2 = at(EF, float(r['lf_qT']) - lag * H)
    tC = r['in_tC']
    k = 2.36 if (tC != '' and float(tC) <= 10.0) else 2.46
    if S1 is None or S2 is None or not (2.5 <= S1 <= 20.0) or not (2.5 <= S2 <= 20.0):
        rho = 1.0; rvalid = False
    else:
        rho = (S1 / S2) ** k; rvalid = True
    YE = rnd(L * rho)
    CEF = rnd(min(unc, 1.2 * L * max(1.0, rho)))
    C125 = rnd(min(unc, 1.25 * L))
    F0 = max(P, Y0)
    d.update(dict(t=t, L=L, a=a, P=P, N=N, unc=unc, cap=cap, capped=capped, c0=c0, L3=L3,
                  rising=(L3 is not None and L > L3), Y0=Y0, Y1=Y1, lag=lag, S1=S1, S2=S2, k=k,
                  rho=rho, rvalid=rvalid, YE=YE, CEF=CEF, C125=C125, F0=F0))
    for cname, m in CLOCKS:
        c = m * c0
        tau = t + c * H
        T1 = at(LF, tau)
        D = at(DR, tau - FDR * c * H)
        T2 = (T1 - D) if (T1 is not None and D is not None) else None
        inset = (T1 is not None and 500.0 <= T1 <= 500000.0 and T2 is not None and T2 > 0.0)
        reason = ''
        if T1 is None:
            reason = 'no yardstick 1' + (' (beyond last reading)' if tau > LF[-1][0] else '')
        elif not (500.0 <= T1 <= 500000.0):
            reason = 'yardstick 1 out of range'
        elif D is None:
            reason = 'no Difficult Run'
        elif T2 <= 0:
            reason = 'yardstick 2 not above zero'
        if r['out'] != 'predicted':
            inset = False; reason = 'out=' + r['out']
        d[cname] = dict(c=c, tau=tau, T1=T1, D=D, T2=T2, inset=inset, reason=reason,
                        seen=(tau <= SEEN_LIMIT))
    return d

main = [per_run(h) for h in MAIN]
creek = [per_run(h) for h in CREEK]

def f6(x):
    if x is None: return ''
    if isinstance(x, bool): return '1' if x else '0'
    if isinstance(x, int): return str(x)
    s = '%.6f' % x
    return '0.000000' if s == '-0.000000' else s

NUMS = ['P', 'N', 'Y0', 'Y1', 'YE', 'CEF', 'C125', 'F0']
def write_runs(name, runs):
    with open(os.path.join(OUT, name), 'w') as f:
        cols = ['hour', 'tick', 'L', 'a', 'P', 'N', 'cap', 'capped', 'L3', 'Y0', 'Y1', 'lag', 'S1', 'S2', 'k', 'rho',
                'YE', 'CEF', 'C125', 'F0', 'c0']
        for cn, _ in CLOCKS:
            cols += [cn + '_tau', cn + '_T1', cn + '_D', cn + '_T2', cn + '_inset', cn + '_seen', cn + '_reason']
        f.write(','.join(cols) + '\n')
        for d in runs:
            if d['missing']:
                f.write(d['hour'] + ',MISSING\n'); continue
            v = [d['hour'], d['tick']] + [f6(d[c]) for c in cols[2:21]]
            for cn, _ in CLOCKS:
                e = d[cn]
                v += [ms_iso(e['tau']), f6(e['T1']), f6(e['D']), f6(e['T2']), f6(e['inset']), f6(e['seen']), e['reason']]
            f.write(','.join(v) + '\n')
write_runs('runs_main.csv', main)
write_runs('runs_creek.csv', creek)

def err(x, T): return (x - T) / T * 100.0

def label(A, B, n):
    if n < 5: return 'too few runs to say'
    if 3 * A >= 2 * n: return 'the cap helped'
    if 3 * B >= 2 * n: return 'the cap hurt'
    return 'no clear difference'

rep = []
rep.append('missing hours main: %s' % [d['hour'] for d in main if d['missing']])
rep.append('missing hours creek: %s' % [d['hour'] for d in creek if d['missing']])
rep.append('duplicate hours: %s' % dups)
rep.append('not predicted main: %s' % [d['hour'] for d in main if not d['missing'] and d['out'] != 'predicted'])
cappedruns = [d for d in main if not d['missing'] and d['capped'] and d['out'] == 'predicted']
rep.append('capped runs main: %d %s' % (len(cappedruns), [d['hour'] for d in cappedruns]))
# section 2 falling side
pk = max((v, r) for r, v in LF if iso_ms('2026-11-28T12:00:00Z') <= r <= iso_ms('2026-11-30T18:00:00Z'))
rep.append('LF peak in 11-28 12:00..11-30 18:00: %s at %s; at/after 11-30 00:00: %s' % (pk[0], ms_iso(pk[1]), pk[1] >= iso_ms('2026-11-30T00:00:00Z')))

lab = open(os.path.join(OUT, 'labels.csv'), 'w')
lab.write('yardstick,clock,set,n,A,B,ties,label\n')
spl = open(os.path.join(OUT, 'split.csv'), 'w')
spl.write('yardstick,clock,subset,n,at_or_below_cap,above_cap,A_above,B_above,ties_above\n')
cls = open(os.path.join(OUT, 'classes.csv'), 'w')
cls.write('yardstick,clock,set,both_within,rescued,spoiled,both_bad,detail\n')
for y in (1, 2):
    for cn, _ in CLOCKS:
        base = [d for d in cappedruns if d[cn]['inset']]
        for sname, sel in (('all', lambda d: True), ('seen', lambda d: d[cn]['seen']), ('not_seen', lambda d: not d[cn]['seen'])):
            S = [d for d in base if sel(d)]
            A = B = Ti = 0
            for d in S:
                T = d[cn]['T1'] if y == 1 else d[cn]['T2']
                dp, dn = abs(d['P'] - T), abs(d['N'] - T)
                if dp < dn: A += 1
                elif dn < dp: B += 1
                else: Ti += 1
            lab.write('%d,%s,%s,%d,%d,%d,%d,%s\n' % (y, cn, sname, len(S), A, B, Ti, label(A, B, len(S))))
            # classes
            bw = rs = sp = bb = 0; det = []
            for d in S:
                T = d[cn]['T1'] if y == 1 else d[cn]['T2']
                ep, en = err(d['P'], T), err(d['N'], T)
                bp, bn = abs(ep) >= 15, abs(en) >= 15
                if not bp and not bn: bw += 1
                elif bn and not bp: rs += 1; det.append(d['hour'][5:] + ':rescued N' + ('high' if en > 0 else 'low'))
                elif bp and not bn: sp += 1; det.append(d['hour'][5:] + ':spoiled P' + ('high' if ep > 0 else 'low'))
                else: bb += 1; det.append(d['hour'][5:] + ':both P%s N%s' % ('high' if ep > 0 else 'low', 'high' if en > 0 else 'low'))
            cls.write('%d,%s,%s,%d,%d,%d,%d,%s\n' % (y, cn, sname, bw, rs, sp, bb, ' '.join(det)))
        for sub, sel in (('all', lambda d: True), ('rising', lambda d: d['rising'])):
            S = [d for d in base if sel(d)]
            lo = hi = Aa = Ba = Ta = 0
            for d in S:
                T = d[cn]['T1'] if y == 1 else d[cn]['T2']
                if T <= d['cap']: lo += 1
                else:
                    hi += 1
                    dp, dn = abs(d['P'] - T), abs(d['N'] - T)
                    if dp < dn: Aa += 1
                    elif dn < dp: Ba += 1
                    else: Ta += 1
            spl.write('%d,%s,%s,%d,%d,%d,%d,%d,%d\n' % (y, cn, sub, len(S), lo, hi, Aa, Ba, Ta))
lab.close(); spl.close(); cls.close()

# whole-rise clause: at central clock, yardstick 1 & 2: k at/below cap, j known (seen)
ab = open(os.path.join(OUT, 'above_cap.csv'), 'w')
ab.write('window,yardstick,clock,n,k_above,k_above_not_seen,ge5,ge10,ge15,max_excess_pct,max_run,runs\n')
for wname, W in (('main', main), ('creek', creek)):
    for y in (1, 2):
        for cn, _ in CLOCKS:
            S = [d for d in W if not d['missing'] and d[cn]['inset']]
            above = []
            for d in S:
                T = d[cn]['T1'] if y == 1 else d[cn]['T2']
                if T > d['cap']:
                    above.append((100.0 * (T - d['cap']) / d['cap'], d))
            mx = max(above, key=lambda z: z[0]) if above else None
            ab.write('%s,%d,%s,%d,%d,%d,%d,%d,%d,%s,%s,%s\n' % (wname, y, cn, len(S), len(above),
                     sum(1 for e, d in above if not d[cn]['seen']),
                     sum(1 for e, d in above if e >= 5), sum(1 for e, d in above if e >= 10), sum(1 for e, d in above if e >= 15),
                     f6(mx[0]) if mx else '', mx[1]['hour'] if mx else '',
                     ' '.join('%s:%.2f%%:cap%s:N%d' % (d['hour'][5:], e, 'Y' if d['capped'] else 'N', d['N']) for e, d in above)))
ab.close()

cc = open(os.path.join(OUT, 'counts15.csv'), 'w')
cc.write('window,yardstick,clock,number,n,within,badly_low,badly_high\n')
for wname, W in (('main', main), ('creek', creek)):
    for y in (1, 2):
        for cn, _ in CLOCKS:
            S = [d for d in W if not d['missing'] and d[cn]['inset']]
            for X in NUMS:
                w = lo = hi = 0
                for d in S:
                    T = d[cn]['T1'] if y == 1 else d[cn]['T2']
                    e = err(d[X], T)
                    if e <= -15: lo += 1
                    elif e >= 15: hi += 1
                    else: w += 1
                cc.write('%s,%d,%s,%s,%d,%d,%d,%d\n' % (wname, y, cn, X, len(S), w, lo, hi))
cc.close()

# whole-rise clause (central clock)
for y in (1, 2):
    S = [d for d in cappedruns if d['central']['inset']]
    k = [d for d in S if (d['central']['T1'] if y == 1 else d['central']['T2']) <= d['cap']]
    rep.append('clause y%d central: n=%d k_at_or_below_cap=%d of_which_seen=%d' % (y, len(S), len(k), sum(1 for d in k if d['central']['seen'])))
# left out
for wname, W in (('main', main), ('creek', creek)):
    for d in W:
        if d['missing']: continue
        for cn, _ in CLOCKS:
            if not d[cn]['inset']:
                rep.append('left out %s %s %s: %s' % (wname, d['hour'], cn, d[cn]['reason']))
# checks: log vs pull
for d in main + creek:
    if d['missing']: continue
    r = byhour[d['hour']]
    lfp = at(LF, float(r['lf_qT']))
    efp = at(EF, float(r['ef_hT'])) if r['ef_hT'] else None
    if lfp is None or abs(lfp - float(r['lf_q'])) > 1e-9:
        rep.append('LF diff %s logged %s pull %s' % (d['hour'], r['lf_q'], lfp))
    if r['ef_h'] and (efp is None or abs(efp - float(r['ef_h'])) > 1e-9):
        rep.append('EF diff %s logged %s at %s pull %s' % (d['hour'], r['ef_h'], ms_iso(float(r['ef_hT'])), efp))
    if r['ef_type'] and d.get('rvalid'):
        want = 'cold' if d['k'] == 2.36 else 'warm'
        if r['ef_type'] != want:
            rep.append('ef_type %s %s vs k %s' % (d['hour'], r['ef_type'], d['k']))
# stopping checks 2 and 4
r20 = byhour['2026-11-28T20']
rep.append('check2: raw %d corr %d unc %s lf %s lim %s final %s bound %s' % (rnd(float(r20['raw_cfs'])), rnd(float(r20['corr_c'])), r20['corr_unc'], r20['lf_q'], r20['ceil_lim'], r20['final_cfs'], r20['ceil_bound']))
c4 = []
for r in rows:
    if r['out'] != 'predicted': continue
    unc, lim = float(r['corr_unc']), float(r['ceil_lim'])
    b = r['ceil_bound'] == 'true'
    if b != (unc > lim):
        c4.append('%s bound/unc (%s,%s,%s)%s' % (r['tick'], b, unc, lim, ' within0.1' if abs(unc - lim) <= 0.1 else ''))
    if abs(lim - 1.2 * float(r['lf_q'])) > 0.05:
        c4.append('%s lim %s vs 1.2L %s' % (r['tick'], lim, 1.2 * float(r['lf_q'])))
    if b and abs(float(r['final_cfs']) - rnd(lim)) > 1:
        c4.append('%s final %s vs lim %s' % (r['tick'], r['final_cfs'], lim))
rep.append('check4 failures: %s' % c4)
for tstr, v in (('2026-11-28T23:10:00Z', 13400), ('2026-11-28T23:15:00Z', 13500), ('2026-11-28T23:50:00Z', 13900), ('2026-11-29T00:45:00Z', 14900), ('2026-11-29T01:50:00Z', 16500)):
    rep.append('written-down %s %s pull %s' % (tstr, v, at(LF, iso_ms(tstr))))
with open(os.path.join(OUT, 'report.txt'), 'w') as f:
    f.write('\n'.join(rep) + '\n')
print('\n'.join(rep))
