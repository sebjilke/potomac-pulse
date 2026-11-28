#!/usr/bin/env python3
# Step replay S against R, Python analyst. Specification: ANALYSIS_SPEC.md v1.1.
# Run from analysis/version_review_2026-11-28/ :  python3 -I py/run_all.py
# Standard library only. No sum(), math.fsum, statistics.*, no round().
import sys
import os
import re
import math
import time
import hashlib

T0 = time.time()
BASE = os.getcwd()
OUT = os.path.join(BASE, 'py')
HOUR = 3600000.0
CENTER = 1350000.0

OUTFILES = ['table1_daily_stretch.csv', 'table2_reading.csv', 'table3_learning_path.csv',
            'table3_stretch_totals.csv', 'table4_fidelity.csv', 'table5_outage.csv',
            'checks.csv', 'row_accounting.csv']

CHECKS = []   # rows: [id, expected, got, result]


def write_text(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def write_checks():
    lines = ['id,description,expected,got,result']
    for r in CHECKS:
        lines.append(','.join([r[0], r[0], r[1], r[2], r[3]]))
    write_text(os.path.join(OUT, 'checks.csv'), '\n'.join(lines) + '\n')


def stop(msg):
    # only checks.csv is written; remove stale outputs of a previous run
    for n in OUTFILES:
        p = os.path.join(OUT, n)
        if n != 'checks.csv' and os.path.exists(p):
            os.remove(p)
    write_checks()
    sys.stderr.write('STOP: ' + msg + '\n')
    sys.exit(1)


def add_check(cid, expected, got, info=False):
    expected = str(expected)
    got = str(got)
    if info:
        res = 'I'
    else:
        res = 'P' if expected == got else 'F'
    CHECKS.append([cid, expected, got, res])
    if res == 'F':
        stop('check %s failed: expected %s got %s' % (cid, expected, got))


# ---------------------------------------------------------------- basic functions
def days_from_civil(Y, M, D):
    y = Y - (1 if M <= 2 else 0)
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (M + (-3 if M > 2 else 9)) + 2) // 5 + D - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def hour_key(Y, M, D, HH):
    return days_from_civil(Y, M, D) * 24 + HH


def key_of_predts(s):
    return hour_key(int(s[0:4]), int(s[5:7]), int(s[8:10]), int(s[11:13]))


def key_of_hourly(s):
    return hour_key(int(s[0:4]), int(s[5:7]), int(s[8:10]), int(s[11:13]))


def stretch_of(date):
    # date = 'YYYY-MM-DD'
    if date < '2026-10-08':
        return ''
    if date <= '2026-11-13':
        return '1'
    if date <= '2026-11-26':
        return '2'
    return '3'


def fsum(xs):
    s = 0.0
    for x in xs:
        s = s + x
    return s


def mean_of(xs):
    if len(xs) == 0:
        return None
    return fsum(xs) / len(xs)


def median_of(xs):
    n = len(xs)
    if n == 0:
        return None
    x = sorted(xs)
    if n % 2 == 1:
        return x[(n - 1) // 2]
    return (x[n // 2 - 1] + x[n // 2]) / 2.0


def percentile_of(xs, p):
    m = len(xs)
    if m == 0:
        return None
    x = sorted(xs)
    pos = (m - 1) * p
    i = int(math.floor(pos))
    frac = pos - i
    if i + 1 > m - 1:
        return x[i]
    return x[i] + frac * (x[i + 1] - x[i])


def fmt6(x):
    if x is None:
        return ''
    if x != x or x in (float('inf'), float('-inf')):
        stop('non-finite number written')
    s = '%.6f' % x
    if s == '-0.000000':
        s = '0.000000'
    return s


def fmt_int(n):
    if n is None:
        return ''
    return '%d' % n


def mic(s):
    return int(s.replace('.', ''))


def truth(mp, tau):
    lo0 = math.floor((tau - CENTER) / HOUR) * HOUR
    cLo = lo0 + CENTER
    cHi = lo0 + HOUR + CENTER
    lo = mp.get(lo0)
    hi = mp.get(lo0 + HOUR)
    if lo is not None and hi is not None:
        return lo + (hi - lo) * ((tau - cLo) / HOUR)
    if lo is not None and (tau - cLo) <= HOUR:
        return lo
    if hi is not None and (cHi - tau) <= HOUR:
        return hi
    return None


def in_range(v):
    return v >= 500.0 and v <= 500000.0


def capped_and_shown(u, L):
    lim = 1.2 * L
    return (u > lim), int(math.floor(min(u, lim) + 0.5))


def ratio_err(x, Y):
    return (x / Y) * 100.0, ((x - Y) / Y) * 100.0


def label_rule(r, passv):
    if r == '':
        return 'no conclusion (no data)'
    if passv == '0':
        return 'no conclusion (fidelity)'
    m = mic(r)
    if m < 500000:
        return 'step caused it'
    if m >= 800000:
        return 'step did not cause it'
    return 'in between'


def read_text(path):
    with open(path, 'r', encoding='utf-8', newline='') as f:
        return f.read()


def split_lines(text):
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    out = []
    for l in lines:
        if l.endswith('\r'):
            l = l[:-1]
        out.append(l)
    return out


# ---------------------------------------------------------------- unit tests U01..U08
def run_units():
    v = 0
    c, s = capped_and_shown(1200.0, 1000.0)
    if c or s != 1200:
        v += 1
    c, s = capped_and_shown(1300.0, 1000.0)
    if (not c) or s != 1200:
        v += 1
    c, s = capped_and_shown(1100.4, 1000.0)
    if c or s != 1100:
        v += 1
    add_check('U01_shown_cap', 0, v)

    v = 0
    pairs = [(1250.0, 1000.0, 125.0, 25.0), (750.0, 1000.0, 75.0, -25.0), (1000.0, 800.0, 125.0, 25.0)]
    rats = []
    aes = []
    for x, Y, er, ee in pairs:
        r, e = ratio_err(x, Y)
        if r != er or e != ee:
            v += 1
        rats.append(r)
        aes.append(abs(e))
    if fmt6(mean_of(rats)) != '108.333333':
        v += 1
    if median_of(rats) != 125.0:
        v += 1
    if fmt6(mean_of(aes)) != '25.000000':
        v += 1
    add_check('U02_error', 0, v)

    v = 0
    tests = [('2026-09-30T23:00:00.000Z', ''), ('2026-10-07T23:00:00.000Z', ''),
             ('2026-10-08T00:00:00.000Z', '1'), ('2026-11-13T23:00:00.000Z', '1'),
             ('2026-11-14T00:00:00.000Z', '2'), ('2026-11-26T23:00:00.000Z', '2'),
             ('2026-11-27T00:00:00.000Z', '3'), ('2026-11-28T11:00:00.000Z', '3')]
    for ts, ex in tests:
        if stretch_of(ts[0:10]) != ex:
            v += 1
    if hour_key(2026, 11, 9, 23) != 498407:
        v += 1
    if hour_key(2026, 11, 28, 11) != 498851:
        v += 1
    if hour_key(2020, 1, 1, 0) != 438288:
        v += 1
    if hour_key(1970, 1, 1, 0) != 0:
        v += 1
    add_check('U03_stretch', 0, v)

    v = 0
    if label_rule('0.499999', '1') != 'step caused it':
        v += 1
    if label_rule('0.500000', '1') != 'in between':
        v += 1
    if label_rule('0.799999', '1') != 'in between':
        v += 1
    if label_rule('0.800000', '1') != 'step did not cause it':
        v += 1
    if label_rule('', '1') != 'no conclusion (no data)':
        v += 1
    if label_rule('0.400000', '0') != 'no conclusion (fidelity)':
        v += 1
    if label_rule('0.900000', '0') != 'no conclusion (fidelity)':
        v += 1
    add_check('U04_label', 0, v)

    v = 0
    for lf, ex in [(1400.0, 5.676885120), (500.0, 5.676885120), (20000.0, 1.993683362),
                   (30000.0, 1.993683362), (5000.0, 3.440066128)]:
        Qc = min(max(lf, 1400.0), 20000.0)
        cl = 98.2 * (Qc ** -0.3935)
        if abs(cl - ex) > 1e-9:
            v += 1
    add_check('U05_clock', 0, v)

    v = 0
    mp = {0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}
    for tau, ex in [(2250000.0, 1250.0), (1350000.0, 1000.0), (5400000.0, 2000.0),
                    (8100000.0, 2000.0), (8550000.0, 4000.0)]:
        t = truth(mp, tau)
        if t is None or t != ex:
            v += 1
    if truth(mp, 19350005.0) is not None:
        v += 1
    if not in_range(500.0):
        v += 1
    if in_range(499.9):
        v += 1
    if not in_range(500000.0):
        v += 1
    if in_range(500000.1):
        v += 1
    add_check('U06_truth', 0, v)

    v = 0
    if median_of([1.0, 2.0, 3.0, 4.0]) != 2.5:
        v += 1
    e11 = [float(i) for i in range(1, 12)]
    e10 = [float(i) for i in range(1, 11)]
    if median_of(e11) != 6.0:
        v += 1
    if abs(percentile_of(e11, 0.9) - 10.0) > 1e-9:
        v += 1
    if abs(percentile_of(e10, 0.9) - 9.1) > 1e-9:
        v += 1
    if abs(((abs(105.0 - 100.0) / abs(100.0)) * 100.0) - 5.0) > 1e-9:
        v += 1
    if abs(((abs(-90.0 - -100.0) / abs(-100.0)) * 100.0) - 10.0) > 1e-9:
        v += 1
    add_check('U07_stats', 0, v)

    v = 0
    if mic('0.500000') != 500000:
        v += 1
    if mic('-0.020000') != -20000:
        v += 1
    if mic('10.000000') != 10000000:
        v += 1
    if mic(fmt6(-0.0000001)) != 0:
        v += 1
    add_check('U08_mic', 0, v)


# ---------------------------------------------------------------- inputs
INPUTS = [
    ('S01_sha_shadow_S', 'replay_S/shadow_L.csv', 110337085, '0e79470fdb8426d67654c7a2437ed90894042874eeab11f0f56ae38570347e21'),
    ('S02_sha_shadow_R', 'replay_R/shadow_L.csv', 110336805, 'd3489b7febf693152f155af08c5eeb66a08b0264c47bf97bb3757c3482796e72'),
    ('S03_sha_learn_S', 'replay_S/learn_L.csv', 5204406, '8ef347a1cb7de1e86716c5fa83f81d551feba09358c127974979b28a75680127'),
    ('S04_sha_learn_R', 'replay_R/learn_L.csv', 5205782, '2940143e6e66948fabc2a1cfe470a37a802a82dea796095f1008dc5bb7b4bc57'),
    ('S05_sha_bins_S', 'replay_S/bins_L.csv', 1660895, '2ba9a8027303e6977f7e025207b1ee85007cbd5421455b2884034855f0e08c6c'),
    ('S06_sha_bins_R', 'replay_R/bins_L.csv', 1661282, 'ea1a3613808ca8f57189be7435f521289d471931eb9b406f2e0b0c2454881843'),
    ('S07_sha_hourly_S', 'data/hourly_S.csv', 10164240, '24a793c5676cfbb21467dcaf31762190ace079b7c389f16fc2406dc03b86d73f'),
    ('S08_sha_hourly_R', 'data/hourly_R.csv', 10164409, 'ae1997951c031e34b22d9dc30a6957e599179d07fe18a3e2323fc4fdf2b91634'),
    ('S09_sha_fidelity', 'data/fidelity_S_vs_log.csv', 126077, '6345c0262a365b872752d3059d5c80e6f8dda6995682e2d9b49370991362fbb1'),
    ('S10_sha_tick_log', 'data/raw/supabase/tick_log.json', 1060176, '931341e89c8603c94398896a0bb0bea38348a6ebf7c8eec3ecf310ed0955874b'),
]

HOURLY_HEADER = 'timestamp,por_now,por_lagged,ef_stage,lf_discharge,lf_stage,water_temp_c,monocacy,goose,broad_run,seneca,travel_time_h'
SHADOW_NAMES = ['predTs', 'predictedCFS', 'rawUnc', 'corrUsed', 'lfCap', 'porQ']
LEARN_NAMES = ['valHourTs', 'cell', 'outcome']
BINS_NAMES = ['ts', 'cell', 'emaMeanError', 'count']
FID_NAMES = ['run_hour', 'log_out', 'log_in_lf_q', 'log_in_por_q', 'log_raw_cfs', 'log_corr_c', 'log_final_cfs',
             'replay_predTs', 'replay_rawUnc', 'replay_corrUsed', 'replay_predictedCFS', 'replay_lfCap', 'replay_porQ']

CELLS = ['0-3000_rising', '0-3000_steady', '0-3000_falling', '3000-6000_rising', '3000-6000_steady',
         '3000-6000_falling', '6000-12000_rising', '6000-12000_steady', '6000-12000_falling',
         '12000-25000_rising', '12000-25000_steady', '12000-25000_falling', '25000-50000_steady',
         '25000-50000_falling']

PRED_RE = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00\.000Z$')


def sha_bytes(path):
    h = hashlib.sha256()
    n = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


def header_index(header_line, names):
    h = header_line.split(',')
    idx = {}
    viol = 0
    for nm in names:
        c = 0
        pos = -1
        for i, x in enumerate(h):
            if x == nm:
                c += 1
                pos = i
        if c != 1:
            viol += 1
        idx[nm] = pos
    return idx, viol, h


def read_shadow(path, shname):
    text = read_text(path)
    lines = split_lines(text)
    del text
    hdr = lines[0]
    idx, viol, h = header_index(hdr, SHADOW_NAMES)
    nfield_viol = 0
    if len(h) != 87:
        nfield_viol += 1
    data = lines[1:]
    rows = []
    ip, ipc, ir, ic, il, ipo = (idx['predTs'], idx['predictedCFS'], idx['rawUnc'], idx['corrUsed'],
                                idx['lfCap'], idx['porQ'])
    for l in data:
        f = l.split(',')
        if len(f) != 87:
            nfield_viol += 1
        rows.append((f[ip], f[ipc], f[ir], f[ic], f[il], f[ipo]))
    return lines, rows, viol, nfield_viol


def read_csv_cols(path, names):
    lines = split_lines(read_text(path))
    idx, viol, h = header_index(lines[0], names)
    rows = []
    for l in lines[1:]:
        f = l.split(',')
        rows.append(f)
    return idx, viol, rows, lines[0]


def main():
    run_units()

    # S01..S10
    for cid, rel, nbytes, sha in INPUTS:
        p = os.path.join(BASE, rel)
        h, n = sha_bytes(p)
        add_check(cid, '%s:%d' % (sha, nbytes), '%s:%d' % (h, n))

    # read files
    shadow = {}
    shadow_lines = {}
    s11 = 0
    for r in ('S', 'R'):
        lines, rows, viol, nviol = read_shadow(os.path.join(BASE, 'replay_%s/shadow_L.csv' % r), r)
        shadow_lines[r] = lines
        shadow[r] = rows
        s11 += viol + nviol
    learn = {}
    bins = {}
    lidx = {}
    bidx = {}
    for r in ('S', 'R'):
        idx, viol, rows, hdr = read_csv_cols(os.path.join(BASE, 'replay_%s/learn_L.csv' % r), LEARN_NAMES)
        s11 += viol
        lidx[r] = idx
        learn[r] = rows
        idx, viol, rows, hdr = read_csv_cols(os.path.join(BASE, 'replay_%s/bins_L.csv' % r), BINS_NAMES)
        s11 += viol
        bidx[r] = idx
        bins[r] = rows
    hourly = {}
    hourly_lines = {}
    for r in ('S', 'R'):
        t = read_text(os.path.join(BASE, 'data/hourly_%s.csv' % r)).strip()
        lines = t.split('\n')
        if lines[0] != HOURLY_HEADER:
            s11 += 1
        hourly_lines[r] = lines[1:]
    fidx, viol, frows, fhdr = read_csv_cols(os.path.join(BASE, 'data/fidelity_S_vs_log.csv'), FID_NAMES)
    s11 += viol
    add_check('S11_headers', 0, s11)

    # S12
    v = 0
    for r, n in (('S', 131431), ('R', 131431)):
        if len(shadow[r]) != n:
            v += 1
    if len(learn['S']) != 23722:
        v += 1
    if len(learn['R']) != 23728:
        v += 1
    if len(bins['S']) != 23685:
        v += 1
    if len(bins['R']) != 23691:
        v += 1
    for r in ('S', 'R'):
        if len(hourly_lines[r]) != 130860:
            v += 1
    if len(frows) != 452:
        v += 1
    add_check('S12_rows', 0, v)

    # S13
    v = 0
    for r in ('S', 'R'):
        prev = None
        first = None
        last = None
        for row in shadow[r]:
            ts = row[0]
            if not PRED_RE.match(ts):
                v += 1
                prev = None
                continue
            k = key_of_predts(ts)
            if first is None and prev is None:
                first = k
            if prev is not None and k != prev + 1:
                v += 1
            prev = k
            last = k
        if shadow[r][0][0] and PRED_RE.match(shadow[r][0][0]):
            if key_of_predts(shadow[r][0][0]) != 367421:
                v += 1
        else:
            v += 1
        if shadow[r][-1][0] and PRED_RE.match(shadow[r][-1][0]):
            if key_of_predts(shadow[r][-1][0]) != 498851:
                v += 1
        else:
            v += 1
    for r in ('S', 'R'):
        it = bidx[r]['ts']
        ic = bidx[r]['cell']
        seen = {}
        prev = None
        for f in bins[r]:
            ts = f[it]
            if prev is not None and ts < prev:
                v += 1
            prev = ts
            kk = (ts, f[ic])
            seen[kk] = seen.get(kk, 0) + 1
        for kk in seen:
            if seen[kk] > 1:
                v += 1
    add_check('S13_grid', 0, v)

    # hourly maps and S14
    v = 0
    hmap = {}
    odd_minutes = 0
    odd_fields = 0
    nblank_lf = 0
    for r in ('S', 'R'):
        pass
    HS = hourly_lines['S']
    HR = hourly_lines['R']
    for i in range(min(len(HS), len(HR))):
        a = HS[i].split(',')
        b = HR[i].split(',')
        if a[0] != b[0] or a[4] != b[4]:
            v += 1
    if len(HS) != len(HR):
        v += 1
    for l in HS:
        f = l.split(',')
        if len(f) != 12:
            odd_fields += 1
        if f[0][14:16] != '00':
            odd_minutes += 1
        if f[4] != '':
            hmap[key_of_hourly(f[0]) * 3600000] = float(f[4])
        else:
            nblank_lf += 1
    add_check('S14_hourly_lf_equal', 0, v)

    # B01, B02
    SS = shadow['S']
    SR = shadow['R']
    est = {}
    for r in ('S', 'R'):
        e = []
        for row in shadow[r]:
            e.append(row[1] != '' and row[2] != '' and row[3] != '')
        est[r] = e
    v = 0
    for i in range(len(SS)):
        if est['S'][i] != est['R'][i]:
            v += 1
        elif est['S'][i]:
            if SS[i][4] != SR[i][4]:
                v += 1
    add_check('B01_est_sets_equal', 0, v)

    v = 0
    for r in ('S', 'R'):
        for i, row in enumerate(shadow[r]):
            if est[r][i]:
                u = float(row[2]) - float(row[3])
                L = float(row[4])
                c, sh = capped_and_shown(u, L)
                if float(sh) != float(row[1]):
                    v += 1
    add_check('B02_shown_rule', 0, v)

    # B03
    ts_index = {}
    for i, row in enumerate(SS):
        ts_index[row[0]] = i
    v = 0
    ird = fidx
    hdr_all = fhdr.split(',')
    ix_rpt = hdr_all.index('replay_predTs')
    for f in frows:
        rh = f[fidx['run_hour']]
        rp = f[ix_rpt]
        if rp != '':
            want = rh.replace(' ', 'T') + ':00.000Z'
            if rp != want:
                v += 1
                continue
            i = ts_index.get(rp)
            if i is None:
                v += 1
                continue
            row = SS[i]
            bad = False
            if f[fidx['replay_rawUnc']] != row[2]:
                bad = True
            if f[fidx['replay_corrUsed']] != row[3]:
                bad = True
            if f[fidx['replay_predictedCFS']] != row[1]:
                bad = True
            if f[fidx['replay_lfCap']] != row[4]:
                bad = True
            if f[fidx['replay_porQ']] != row[5]:
                bad = True
            if bad:
                v += 1
        else:
            pt = rh.replace(' ', 'T') + ':00.000Z'
            i = ts_index.get(pt)
            if i is not None and est['S'][i]:
                v += 1
    add_check('B03_fidelity_join', 0, v)

    # E01, E02
    v = 0
    first_diff = ''
    LS = shadow_lines['S']
    LR = shadow_lines['R']
    for i in range(1, len(LS)):
        if LS[i] != LR[i]:
            if first_diff == '':
                first_diff = SS[i - 1][0]
            if SS[i - 1][0] < '2026-10-08T21:00:00.000Z':
                v += 1
    add_check('E01_equal_before_change', 0, v)
    add_check('E02_first_differing_hour', '', first_diff, info=True)
    del LS, LR
    del shadow_lines

    # ---------------------------------------------------------- yardsticks and Table 1
    def new_acc():
        return {'n': 0, 'ncap': 0, 'corr': [],
                's1r': [], 's1e': [], 'r1r': [], 'r1e': [],
                's2r': [], 's2e': [], 'r2r': [], 'r2e': []}

    acc_day = {'S': {}, 'R': {}}
    acc_str = {'S': {'1': new_acc(), '2': new_acc(), '3': new_acc()},
               'R': {'1': new_acc(), '2': new_acc(), '3': new_acc()}}
    acct = {}   # row accounting for shadow/y1/y2
    est_by_stretch = {'S': {'1': 0, '2': 0, '3': 0}, 'R': {'1': 0, '2': 0, '3': 0}}
    est_oct1_7 = {'S': 0, 'R': 0}
    for r in ('S', 'R'):
        rows = shadow[r]
        n_read = len(rows)
        n_noest = 0
        n_before = 0
        n_y1_miss = 0
        n_y1_oor = 0
        n_y2_lfb = 0
        n_y2_miss = 0
        n_y2_oor = 0
        n_est_all = 0
        for i, row in enumerate(rows):
            if not est[r][i]:
                n_noest += 1
                continue
            ts = row[0]
            if ts < '2026-10-01T00:00:00.000Z':
                n_before += 1
                continue
            n_est_all += 1
            day = ts[0:10]
            st = stretch_of(day)
            if day <= '2026-10-07':
                est_oct1_7[r] += 1
            if st != '':
                est_by_stretch[r][st] += 1
            a = acc_day[r].get(day)
            if a is None:
                a = new_acc()
                acc_day[r][day] = a
            accs = [a]
            if st != '':
                accs.append(acc_str[r][st])
            pred = float(row[1])
            raw = float(row[2])
            corr = float(row[3])
            u = raw - corr
            L = float(row[4])
            capd = u > (1.2 * L)
            k = key_of_predts(ts)
            t_ms = float(k * 3600000)
            # yardstick 1
            y1 = hmap.get(k * 3600000)
            y1ok = False
            if y1 is None:
                n_y1_miss += 1
            elif not in_range(y1):
                n_y1_oor += 1
            else:
                y1ok = True
            # yardstick 2
            y2ok = False
            y2 = None
            if row[4] == '':
                n_y2_lfb += 1
            else:
                Qc = min(max(L, 1400.0), 20000.0)
                clock = 98.2 * (Qc ** -0.3935)
                tau = t_ms + clock * 3600000.0
                y2 = truth(hmap, tau)
                if y2 is None:
                    n_y2_miss += 1
                elif not in_range(y2):
                    n_y2_oor += 1
                else:
                    y2ok = True
            if y1ok:
                rs, es = ratio_err(pred, y1)
                rr, er = ratio_err(raw, y1)
            if y2ok:
                rs2, es2 = ratio_err(pred, y2)
                rr2, er2 = ratio_err(raw, y2)
            for ac in accs:
                ac['n'] += 1
                if capd:
                    ac['ncap'] += 1
                ac['corr'].append(corr)
                if y1ok:
                    ac['s1r'].append(rs)
                    ac['s1e'].append(abs(es))
                    ac['r1r'].append(rr)
                    ac['r1e'].append(abs(er))
                if y2ok:
                    ac['s2r'].append(rs2)
                    ac['s2e'].append(abs(es2))
                    ac['r2r'].append(rr2)
                    ac['r2e'].append(abs(er2))
        left2 = n_read - n_noest - n_before
        y1_left = left2 - n_y1_miss - n_y1_oor
        y2_left = left2 - n_y2_lfb - n_y2_miss - n_y2_oor
        acct[r] = dict(n_read=n_read, n_noest=n_noest, n_before=n_before, left2=left2,
                       y1m=n_y1_miss, y1o=n_y1_oor, y1l=y1_left,
                       y2b=n_y2_lfb, y2m=n_y2_miss, y2o=n_y2_oor, y2l=y2_left)

    add_check('G01_hours_s1', '888:888', '%d:%d' % (est_by_stretch['S']['1'], est_by_stretch['R']['1']))
    add_check('G02_hours_s2', '312:312', '%d:%d' % (est_by_stretch['S']['2'], est_by_stretch['R']['2']))
    add_check('G03_hours_s3', '36:36', '%d:%d' % (est_by_stretch['S']['3'], est_by_stretch['R']['3']))
    add_check('G04_hours_oct1_7', '168:168', '%d:%d' % (est_oct1_7['S'], est_oct1_7['R']))

    # cells (G05)
    union = {}
    for r in ('S', 'R'):
        it = bidx[r]['ts']
        ic = bidx[r]['cell']
        for f in bins[r]:
            if f[it] >= '2026-10-08T00:00:00.000Z':
                union[f[ic]] = 1
    add_check('G05_cells', 14, len(union))

    # Table 1 rows
    T1_COLS = ['scope', 'key', 'stretch', 'run', 'n_hours', 'n_y1', 'shown_y1_ratio_median', 'shown_y1_ratio_mean',
               'shown_y1_mape', 'raw_y1_ratio_median', 'raw_y1_ratio_mean', 'raw_y1_mape', 'n_y2',
               'shown_y2_ratio_median', 'shown_y2_ratio_mean', 'shown_y2_mape', 'raw_y2_ratio_median',
               'raw_y2_ratio_mean', 'raw_y2_mape', 'n_capped', 'cap_share', 'corr_mean']

    def t1_row(scope, key, stretch, run, a):
        n = a['n']
        vals = [scope, key, stretch, run, fmt_int(n), fmt_int(len(a['s1r']))]
        for rk, ek in (('s1r', 's1e'), ('r1r', 'r1e')):
            vals.append(fmt6(median_of(a[rk])))
            vals.append(fmt6(mean_of(a[rk])))
            vals.append(fmt6(mean_of(a[ek])))
        vals.append(fmt_int(len(a['s2r'])))
        for rk, ek in (('s2r', 's2e'), ('r2r', 'r2e')):
            vals.append(fmt6(median_of(a[rk])))
            vals.append(fmt6(mean_of(a[rk])))
            vals.append(fmt6(mean_of(a[ek])))
        vals.append(fmt_int(a['ncap']))
        vals.append(fmt6(a['ncap'] / n) if n > 0 else '')
        vals.append(fmt6(mean_of(a['corr'])))
        return vals

    days = []
    for d in range(1, 32):
        days.append('2026-10-%02d' % d)
    for d in range(1, 29):
        days.append('2026-11-%02d' % d)
    t1 = []
    t1_day_rows = {}
    for d in days:
        for r in ('S', 'R'):
            a = acc_day[r].get(d)
            if a is None:
                a = new_acc()
            row = t1_row('day', d, stretch_of(d), r, a)
            t1.append(row)
            t1_day_rows[(d, r)] = row
    t1_str_rows = {}
    for s in ('1', '2', '3'):
        for r in ('S', 'R'):
            row = t1_row('stretch', s, s, r, acc_str[r][s])
            t1.append(row)
            t1_str_rows[(s, r)] = row
    if len(t1) != 124:
        stop('table 1 row count %d' % len(t1))

    # Table 4 (before Table 2)
    VARS = [('model_before_correction', 'replay_rawUnc', 'log_raw_cfs', False),
            ('little_falls_held', 'replay_lfCap', 'log_in_lf_q', False),
            ('point_of_rocks', 'replay_porQ', 'log_in_por_q', False),
            ('number_shown', 'replay_predictedCFS', 'log_final_cfs', False),
            ('correction_cfs', 'replay_corrUsed', 'log_corr_c', True)]
    hdr_all = fhdr.split(',')
    fi = {}
    for nm in hdr_all:
        fi[nm] = hdr_all.index(nm)
    fid_n_read = len(frows)
    fid_before = 0
    fid_notpred = 0
    fid_norep = 0
    base = []
    for f in frows:
        if len(f) != len(hdr_all):
            stop('fidelity row with wrong field count')
        if f[fi['run_hour']] < '2026-11-10 21:00':
            fid_before += 1
            continue
        if f[fi['log_out']] != 'predicted' or f[fi['log_final_cfs']] == '':
            fid_notpred += 1
            continue
        if f[fi['replay_predictedCFS']] == '' or f[fi['replay_rawUnc']] == '' or f[fi['replay_corrUsed']] == '':
            fid_norep += 1
            continue
        base.append(f)
    SPLITS = [('all', lambda h: True),
              ('before_switch', lambda h: h <= '2026-11-13 19:00'),
              ('switch_to_nov26', lambda h: h > '2026-11-13 19:00' and h < '2026-11-27 00:00'),
              ('nov27_28', lambda h: h >= '2026-11-27 00:00')]
    t4 = []
    fid_pass = '0'
    for sname, fn in SPLITS:
        for vname, rc, lc, absdiff in VARS:
            ds = []
            for f in base:
                if not fn(f[fi['run_hour']]):
                    continue
                a = f[fi[rc]]
                b = f[fi[lc]]
                if a == '' or b == '':
                    continue
                af = float(a)
                bf = float(b)
                if absdiff:
                    d = abs(af - bf)
                else:
                    if bf == 0.0:
                        continue
                    d = (abs(af - bf) / abs(bf)) * 100.0
                ds.append(d)
            n = len(ds)
            med = median_of(ds)
            p90 = percentile_of(ds, 0.9)
            mx = None
            if n > 0:
                mx = ds[0]
                for d in ds:
                    if d > mx:
                        mx = d
            medw = fmt6(med)
            passv = ''
            if sname == 'all' and vname == 'model_before_correction':
                passv = '1' if (n >= 1 and mic(medw) <= 3000000) else '0'
                fid_pass = passv
            t4.append([sname, vname, fmt_int(n), medw, fmt6(p90), fmt6(mx), passv])
    if len(t4) != 20:
        stop('table 4 row count')
    f_n = t4[0][2]
    f_med = t4[0][3]

    # Table 2
    def stats(run, which):
        a = acc_str[run]['2']
        return a[which]

    t2 = []
    for measure, yard, ek, rk in (('shown', 'y1', 's1e', 's1r'), ('shown', 'y2', 's2e', 's2r'),
                                  ('raw', 'y1', 'r1e', 'r1r'), ('raw', 'y2', 'r2e', 'r2r')):
        eS = stats('S', ek)
        eR = stats('R', ek)
        mS = mean_of(eS)
        mR = mean_of(eR)
        if mS is None or mR is None or mS == 0.0:
            ratio = ''
        else:
            ratio = fmt6(mR / mS)
        t2.append([measure, yard, fmt_int(len(eS)), fmt_int(len(eR)), fmt6(mS), fmt6(mR), ratio, fid_pass, ''])
    t2[0][8] = label_rule(t2[0][6], fid_pass)

    # Table 5
    runs = 0
    failed = 0
    predicted = 0
    pred_hours = {}
    for f in frows:
        h = f[fi['run_hour']]
        if h >= '2026-11-16 18:00' and h <= '2026-11-17 16:00':
            runs += 1
            o = f[fi['log_out']]
            if o == 'error':
                failed += 1
            if o == 'predicted':
                predicted += 1
                pred_hours[h] = 1
    win_hours = []
    for hh in range(18, 24):
        win_hours.append('2026-11-16 %02d:00' % hh)
    for hh in range(0, 17):
        win_hours.append('2026-11-17 %02d:00' % hh)
    nohr = 0
    for h in win_hours:
        if h not in pred_hours:
            nohr += 1
    lv = lidx['S']
    sc_win = 0
    hs_win = 0
    for f in learn['S']:
        vt = f[lv['valHourTs']]
        if vt >= '2026-11-16T18:00:00.000Z' and vt <= '2026-11-17T16:00:00.000Z':
            if f[lv['outcome']] == 'learned':
                sc_win += 1
            elif f[lv['outcome']] == 'hard_skipped':
                hs_win += 1
    t5 = [['runs', fmt_int(runs)], ['runs_failed', fmt_int(failed)], ['runs_predicted', fmt_int(predicted)],
          ['hours_in_window', '23'], ['hours_without_predicted_run', fmt_int(nohr)],
          ['scored_in_window_S', fmt_int(sc_win)], ['hard_skipped_in_window_S', fmt_int(hs_win)]]
    if len(win_hours) != 23:
        stop('window hours')

    # Table 3
    day52 = days[7:]
    if len(day52) != 52:
        stop('day52')
    cellset = {}
    for c in CELLS:
        cellset[c] = 1
    nsc = {}
    nhs = {}
    other_outcome = 0
    learned_in_range = {'S': 0, 'R': 0}
    learn_acc = {}
    str_sc = {}
    str_hs = {}
    for r in ('S', 'R'):
        iv = lidx[r]['valHourTs']
        ic = lidx[r]['cell']
        io = lidx[r]['outcome']
        before = 0
        after = 0
        for f in learn[r]:
            vt = f[iv]
            oc = f[io]
            if oc != 'learned' and oc != 'hard_skipped':
                other_outcome += 1
            if vt < '2026-10-08T00:00:00.000Z':
                before += 1
                continue
            if vt[0:10] > '2026-11-28':
                after += 1
                continue
            day = vt[0:10]
            if oc == 'learned':
                learned_in_range[r] += 1
            c = f[ic]
            key = (r, c, day)
            if oc == 'learned':
                nsc[key] = nsc.get(key, 0) + 1
            elif oc == 'hard_skipped':
                nhs[key] = nhs.get(key, 0) + 1
            st = stretch_of(day)
            k2 = (r, c, st)
            if oc == 'learned':
                str_sc[k2] = str_sc.get(k2, 0) + 1
            elif oc == 'hard_skipped':
                str_hs[k2] = str_hs.get(k2, 0) + 1
        learn_acc[r] = (len(learn[r]), before, after)

    # bins state per run, cell: list of (date, ema float, count text)
    bstate = {}
    for r in ('S', 'R'):
        it = bidx[r]['ts']
        ic = bidx[r]['cell']
        ie = bidx[r]['emaMeanError']
        icn = bidx[r]['count']
        d = {}
        for f in bins[r]:
            c = f[ic]
            if c not in d:
                d[c] = []
            d[c].append((f[it][0:10], float(f[ie]), int(f[icn])))
        bstate[r] = d
    t3 = []
    for day in day52:
        for c in CELLS:
            for r in ('S', 'R'):
                lst = bstate[r].get(c)
                ema = ''
                cnt = ''
                if lst is not None:
                    found = None
                    for ent in lst:
                        if ent[0] <= day:
                            found = ent
                        else:
                            break
                    if found is not None:
                        ema = fmt6(found[1])
                        cnt = fmt_int(found[2])
                t3.append([day, c, r, ema, cnt, fmt_int(nsc.get((r, c, day), 0)), fmt_int(nhs.get((r, c, day), 0))])
    if len(t3) != 1456:
        stop('table 3 rows')
    t3s = []
    for c in CELLS:
        for s in ('1', '2', '3'):
            for r in ('S', 'R'):
                t3s.append([c, s, r, fmt_int(str_sc.get((r, c, s), 0)), fmt_int(str_hs.get((r, c, s), 0))])
    if len(t3s) != 84:
        stop('table 3 totals rows')

    # Row accounting
    ra = []

    def add_ra(scope, steps):
        prev_left = None
        for k, (cond, n_in, n_drop, n_left) in enumerate(steps):
            ra.append([scope, str(k), cond, fmt_int(n_in), fmt_int(n_drop), fmt_int(n_left)])

    for r in ('S', 'R'):
        a = acct[r]
        add_ra('shadow_' + r, [('read', a['n_read'], 0, a['n_read']),
                               ('no_estimate', a['n_read'], a['n_noest'], a['n_read'] - a['n_noest']),
                               ('before_2026-10-01', a['n_read'] - a['n_noest'], a['n_before'], a['left2'])])
    for r in ('S', 'R'):
        a = acct[r]
        add_ra('y1_' + r, [('start', a['left2'], 0, a['left2']),
                           ('y1_missing', a['left2'], a['y1m'], a['left2'] - a['y1m']),
                           ('y1_out_of_range', a['left2'] - a['y1m'], a['y1o'], a['y1l'])])
    for r in ('S', 'R'):
        a = acct[r]
        l1 = a['left2'] - a['y2b']
        l2 = l1 - a['y2m']
        add_ra('y2_' + r, [('start', a['left2'], 0, a['left2']),
                           ('lfcap_blank', a['left2'], a['y2b'], l1),
                           ('y2_missing', l1, a['y2m'], l2),
                           ('y2_out_of_range', l2, a['y2o'], a['y2l'])])
    for r in ('S', 'R'):
        n_read, before, after = learn_acc[r]
        add_ra('learn_' + r, [('read', n_read, 0, n_read),
                              ('before_2026-10-08', n_read, before, n_read - before),
                              ('after_2026-11-28', n_read - before, after, n_read - before - after)])
    add_ra('fidelity', [('read', fid_n_read, 0, fid_n_read),
                        ('before_2026-11-10_21:00', fid_n_read, fid_before, fid_n_read - fid_before),
                        ('log_not_predicted', fid_n_read - fid_before, fid_notpred,
                         fid_n_read - fid_before - fid_notpred),
                        ('no_replay_estimate', fid_n_read - fid_before - fid_notpred, fid_norep, len(base))])
    if len(ra) != 30:
        stop('row accounting count')
    for r in ('S', 'R'):
        s1 = 0
        s2 = 0
        for d in days:
            row = t1_day_rows[(d, r)]
            s1 += int(row[5])
            s2 += int(row[12])
        if s1 != acct[r]['y1l'] or s2 != acct[r]['y2l']:
            stop('row accounting n_y1/n_y2 reconcile failed for ' + r)

    # T checks
    v = other_outcome
    for r in ('S', 'R'):
        s = 0
        for row in t3:
            if row[2] == r:
                s += int(row[5])
        v += abs(s - learned_in_range[r])
    add_check('T01_learn_scored', 0, v)

    v = 0
    for r in ('S', 'R'):
        it = bidx[r]['ts']
        nb = 0
        for f in bins[r]:
            d = f[it][0:10]
            if d >= '2026-10-08' and d <= '2026-11-28':
                nb += 1
        s = 0
        for row in t3:
            if row[2] == r:
                s += int(row[5])
        v += abs(nb - s)
    add_check('T02_bins_reconcile', 0, v)

    v = 0
    for d in days[0:7]:
        a = t1_day_rows[(d, 'S')]
        b = t1_day_rows[(d, 'R')]
        for j in range(len(T1_COLS)):
            if T1_COLS[j] == 'run':
                continue
            if a[j] != b[j]:
                v += 1
    add_check('T03_equal_oct1_7', 0, v)

    ok = (len(union) == 14)
    for c in CELLS:
        if c not in union:
            ok = False
    add_check('T04_cells_rule', 0, 0 if ok else 1)

    add_check('T05_outage_sum', 0, runs - failed - predicted)

    v = 0
    for r in ('S', 'R'):
        s_tot = 0
        for row in t3s:
            if row[2] == r:
                s_tot += int(row[3])
        s_path = 0
        for row in t3:
            if row[2] == r:
                s_path += int(row[5])
        v += abs(s_tot - s_path)
    add_check('T06_totals_reconcile', 0, v)

    add_check('F01_fidelity_base_n', '', f_n, info=True)
    add_check('F02_fidelity_median', '', f_med, info=True)
    add_check('F03_fidelity_pass', '', fid_pass, info=True)
    add_check('F04_runs_failed', '', fmt_int(failed), info=True)
    add_check('F05_label', '', t2[0][8], info=True)

    if len(CHECKS) != 43:
        stop('check count %d' % len(CHECKS))

    # ---------------------------------------------------------- write outputs
    def write_table(name, header, rows):
        lines = [','.join(header)]
        for row in rows:
            lines.append(','.join(row))
        write_text(os.path.join(OUT, name), '\n'.join(lines) + '\n')

    write_table('table1_daily_stretch.csv', T1_COLS, t1)
    write_table('table2_reading.csv', ['measure', 'yardstick', 'n_S', 'n_R', 'mape_S', 'mape_R', 'ratio_R_over_S',
                                       'fidelity_pass', 'label'], t2)
    write_table('table3_learning_path.csv', ['day', 'cell', 'run', 'ema_end', 'count_end', 'n_scored',
                                             'n_hard_skipped'], t3)
    write_table('table3_stretch_totals.csv', ['cell', 'stretch', 'run', 'n_scored', 'n_hard_skipped'], t3s)
    write_table('table4_fidelity.csv', ['split', 'variable', 'n', 'median', 'p90', 'max', 'pass'], t4)
    write_table('table5_outage.csv', ['item', 'value'], t5)
    write_checks()
    write_table('row_accounting.csv', ['scope', 'step', 'condition', 'rows_in', 'rows_dropped', 'rows_left'], ra)
    sys.stderr.write('oddities: hourly_odd_fields=%d hourly_odd_minutes=%d hourly_blank_lf=%d\n' %
                     (odd_fields, odd_minutes, nblank_lf))
    sys.stderr.write('done in %.1f s\n' % (time.time() - T0))


main()
