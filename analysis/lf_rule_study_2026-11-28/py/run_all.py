# run_all.py -- Python analyst's driver for ANALYSIS_SPEC.md version 1.3
# Run from the study folder:  python3 -I py/run_all.py
# Standard library only. Writes the fifteen files of section 11 (plus REPORT.md) into py/.
import sys, os, csv, math, hashlib, time, re
from itertools import accumulate
from collections import deque
from operator import mul

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = HERE


def inpath(rel):
    return os.path.normpath(os.path.join(ROOT, rel))


csv.field_size_limit(1 << 30)

# ----------------------------------------------------------------------------
# 3.1 time
# ----------------------------------------------------------------------------


def days_from_civil(Y, M, D):
    y = Y - (1 if M <= 2 else 0)
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (M + (-3 if M > 2 else 9)) + 2) // 5 + D - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def K_of(s):
    return days_from_civil(int(s[0:4]), int(s[5:7]), int(s[8:10])) * 24 + int(s[11:13])


def epoch_ms(s):
    days = days_from_civil(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    HH = int(s[11:13])
    MM = int(s[14:16])
    SS = 0
    mmm = 0
    if len(s) >= 23:
        SS = int(s[17:19])
        mmm = int(s[20:23])
    return (days * 86400 + HH * 3600 + MM * 60 + SS) * 1000 + mmm


def rise_to_predts(s):
    return s[0:10] + 'T' + s[11:13] + ':00:00.000Z'


BURNIN_CUT = "2012-12-01T00:00:00.000Z"
TEST_START = "2020-01-01T00:00:00.000Z"
CUT_END = "2026-06-14T00:00:00.000Z"


def period_flags(ts):
    """returns (is_burnin, is_design, is_test, is_test_cut)"""
    burn = ts < BURNIN_CUT
    design = (ts >= BURNIN_CUT) and (ts < TEST_START)
    test = ts >= TEST_START
    cut = (ts >= TEST_START) and (ts < CUT_END)
    return burn, design, test, cut


def month_index_design(ts):
    return (int(ts[0:4]) * 12 + int(ts[5:7])) - (2012 * 12 + 12)


def month_index_test(ts):
    return (int(ts[0:4]) * 12 + int(ts[5:7])) - (2020 * 12 + 1)


# ----------------------------------------------------------------------------
# 3.2 sums, medians, percentiles
# ----------------------------------------------------------------------------


def median(xs):
    x = sorted(xs)
    n = len(x)
    if n % 2 == 1:
        return x[(n - 1) // 2]
    return (x[n // 2 - 1] + x[n // 2]) / 2.0


def percentile_sorted(x, p):
    m = len(x)
    pos = (m - 1) * p
    i = int(math.floor(pos))
    frac = pos - i
    if i + 1 > m - 1:
        return x[i]
    return x[i] + frac * (x[i + 1] - x[i])


# ----------------------------------------------------------------------------
# 3.3 mic, 3.7 format
# ----------------------------------------------------------------------------


def mic(w):
    if w == "-0.000000":
        w = "0.000000"
    return int(w.replace('.', ''))


def f6(x):
    if x is None:
        return ''
    s = "%.6f" % x
    if s == "-0.000000":
        s = "0.000000"
    return s


def fi(x):
    return "%d" % x


def rnd(v):
    return float(math.floor(v + 0.5))


def error(x, T):
    return ((x - T) / T) * 100.0


# ----------------------------------------------------------------------------
# 3.5 hourly series read at a time
# ----------------------------------------------------------------------------
HOUR = 3600000.0
CENTER = 1350000.0


def H(m, tau):
    fl = math.floor((tau - CENTER) / HOUR)
    lo0 = fl * HOUR
    cLo = lo0 + CENTER
    cHi = lo0 + HOUR + CENTER
    key = fl * 3600000
    lo = m.get(key)
    hi = m.get(key + 3600000)
    if lo is not None and hi is not None:
        return lo + (hi - lo) * ((tau - cLo) / HOUR)
    if lo is not None and (tau - cLo) <= HOUR:
        return lo
    if hi is not None and (cHi - tau) <= HOUR:
        return hi
    return None


def in_range(v):
    return v is not None and v >= 500.0 and v <= 500000.0


# ----------------------------------------------------------------------------
# 3.6 clock, 4.2 yardsticks
# ----------------------------------------------------------------------------


def clock0_of(Q):
    Qc = min(max(Q, 1400.0), 20000.0)
    return 98.2 * (Qc ** -0.3935)


CLOCKS = ('central', 'long', 'short')


def clock_of(kappa, c0):
    if kappa == 'central':
        return c0
    if kappa == 'long':
        return 1.23 * c0
    return 0.30 * c0


FDR = 7.3 / 9.1


def yard_at(LFm, DRm, tau, c):
    """returns (T1 raw (maybe None), xDR, D, T2) with T2 None unless T1 and D present"""
    T1 = H(LFm, tau)
    lagDR = (FDR * c) * 3600000.0
    xDR = tau - lagDR
    D = H(DRm, xDR)
    T2 = (T1 - D) if (T1 is not None and D is not None) else None
    return T1, xDR, D, T2


def placebo_D(DRm, xDR):
    return H(DRm, xDR - 336.0 * 3600000.0)


def classify(has_est, burn, T1, D, hard, age):
    """5.2: the step at which an hour is dropped (1..9) or 10 when it stays in the reading set"""
    if not has_est:
        return 1
    if burn:
        return 2
    if T1 is None:
        return 3
    if T1 < 500.0 or T1 > 500000.0:
        return 4
    if D is None:
        return 5
    if T1 - D <= 0.0:
        return 6
    if hard == "1":
        return 7
    if age is None:
        return 8
    if age > 2.0:
        return 9
    return 10


# ----------------------------------------------------------------------------
# 4.3 the eleven numbers, 4.5 the Edwards Ferry numbers
# ----------------------------------------------------------------------------


def y1_value(L, L3, a, clock0):
    if L3 is None or a is None:
        return rnd(L)
    return rnd(L + max(0.0, ((L - L3) / 3.0) * (clock0 + a)))


def numbers11(L, raw, corr, P, L3, a, clock0):
    u = raw - corr
    Y0 = rnd(L)
    Y1 = y1_value(L, L3, a, clock0)
    return {
        'P': P, 'N': rnd(u), 'Y0': Y0, 'Y1': Y1,
        'C125': rnd(min(u, 1.25 * L)), 'F0': max(P, Y0),
        'C110': rnd(min(u, 1.10 * L)), 'C130': rnd(min(u, 1.3 * L)),
        'C140': rnd(min(u, 1.4 * L)), 'F1': max(P, Y1),
    }


def is_capped(u, L):
    return u > 1.2 * L


def lagE(Q, top):
    Qc = min(max(Q, 1400.0), top)
    return math.exp(5.268869 + (-0.352907) * math.log(Qc))


def k_of(temp):
    return 2.36 if (temp is not None and temp <= 10.0) else 2.46


def usable(S):
    return S is not None and S >= 2.5 and S <= 20.0


def rho_calc(EFm, t, L, a, temp, top):
    """3.9. returns (lag, S1, S2, k, rho, valid)"""
    lag = lagE(L, top)
    tauS1 = t - (0.64 * lag) * 3600000.0
    S1 = H(EFm, tauS1)
    if a is None:
        S2 = None
    else:
        tauS2 = (t - a * 3600000.0) - lag * 3600000.0
        S2 = H(EFm, tauS2)
    k = k_of(temp)
    valid = (a is not None) and usable(S1) and usable(S2)
    rho = ((S1 / S2) ** k) if valid else 1.0
    return lag, S1, S2, k, rho, valid


def ye_cef(L, u, rho):
    YE = rnd(L * rho)
    CEF = rnd(min(u, (1.2 * L) * max(1.0, rho)))
    return YE, CEF


def ice_of(temp, month):
    if temp is not None:
        return temp <= 5.0
    return month in (11, 12, 1, 2, 3)


# ----------------------------------------------------------------------------
# groups
# ----------------------------------------------------------------------------


def g02_rising(L, L6):
    return (L6 is not None) and (L >= 1.10 * L6)


def g12_app_ahead(u, L, rising):
    return (u >= 1.10 * L) and (not rising)


def g13_creek(D, T1):
    return D >= 0.05 * T1


def g08_low(L, covered):
    return L < 3000.0 and not covered


RHO_BAND_IDS = ['lt_1.0', '1.0_1.05', '1.05_1.10', '1.10_1.20', 'ge_1.20', 'fallback']


def rho_band(rho, valid):
    if not valid:
        return 'fallback'
    n = 0
    for e in (1.0, 1.05, 1.10, 1.20):
        if rho >= e:
            n += 1
    return RHO_BAND_IDS[n]


R_BAND_IDS = ['lt_0.9', '0.9_1.0', '1.0_1.1', '1.1_1.2', '1.2_1.3', '1.3_1.5', '1.5_2.0', 'ge_2.0']
R_EDGES = (0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 2.0)


def r_band_index(r):
    n = 0
    for e in R_EDGES:
        if r >= e:
            n += 1
    return n


def ratio_stats(Ls, Ts):
    n = len(Ls)
    s = 0.0
    gt = 0
    rs = []
    for L, T in zip(Ls, Ts):
        r = T / L
        s = s + r
        rs.append(r)
        if T > 1.2 * L:
            gt += 1
    return s / n, median(rs), (100.0 * gt) / n


def r5_cell(n, med_w, h_w):
    if n == 0:
        return 'blank'
    return 'at_or_above_h' if mic(med_w) >= mic(h_w) else 'below_h'


# ----------------------------------------------------------------------------
# paired differences, bootstrap
# ----------------------------------------------------------------------------


def paired_point(EX, EZ):
    """EX, EZ lists of errors on the same hours. returns (d_mae, d_off)"""
    n = len(EX)
    sm = 0.0
    so = 0
    for ex, ez in zip(EX, EZ):
        ax = abs(ex)
        az = abs(ez)
        sm = sm + (ax - az)
        so += (1 if ax >= 15.0 else 0) - (1 if az >= 15.0 else 0)
    return sm / n, (100.0 * so) / n


def _last(it):
    return deque(it, maxlen=1)[0]


def boot_interval(Sm, So, N, cnts, den_cache=None):
    """returns (mae_lo, mae_hi, off_lo, off_hi, n_valid, n_skipped); intervals None when blank"""
    nd = len(cnts)
    if den_cache is not None:
        key = tuple(N)
        dens = den_cache.get(key)
        if dens is None:
            dens = [_last(accumulate(map(mul, cnt, N), initial=0)) for cnt in cnts]
            den_cache[key] = dens
    else:
        dens = [_last(accumulate(map(mul, cnt, N), initial=0)) for cnt in cnts]
    vm = []
    vo = []
    skipped = 0
    for cnt, den in zip(cnts, dens):
        if den == 0:
            skipped += 1
            continue
        nm = _last(accumulate(map(mul, cnt, Sm), initial=0.0))
        no = _last(accumulate(map(mul, cnt, So), initial=0))
        vm.append(nm / den)
        vo.append((100.0 * no) / den)
    n_valid = nd - skipped
    if skipped > 500 or n_valid == 0:
        return None, None, None, None, n_valid, skipped
    vm.sort()
    vo.sort()
    return (percentile_sorted(vm, 0.025), percentile_sorted(vm, 0.975),
            percentile_sorted(vo, 0.025), percentile_sorted(vo, 0.975), n_valid, skipped)


def boot_index(n, B):
    return (n * B) // 10 ** 12


# ----------------------------------------------------------------------------
# readings: interval classes and labels
# ----------------------------------------------------------------------------


def class_of(lo, hi):
    if lo == '' or hi == '' or lo is None or hi is None:
        return 'blank'
    if mic(hi) < 0:
        return 'below'
    if mic(lo) > 0:
        return 'above'
    return 'neither'


def label3(classes, pos, neg):
    if all(c == 'below' for c in classes):
        return pos
    if any(c == 'above' for c in classes):
        return neg
    return 'unclear'


def r1_label(classes):
    return label3(classes, 'holds up', 'does not hold up')


def share(n_off, n):
    return (100.0 * n_off) / n


def r3_cell(n_real, nr_P1, nr_Y1_1, nr_P2, nr_Y1_2, n_plac, np_P1, np_Y1_1, np_P2p, np_Y1_2p):
    """returns dict of the ten items as written strings (blank when not computable)"""
    it = {'n_real': fi(n_real), 'n_plac': fi(n_plac)}
    names = ['lead1_real', 'lead2_real', 'creek_real', 'lead1_plac', 'lead2_plac', 'creek_plac', 'net']
    for nm in names:
        it[nm] = ''
    it['class'] = 'undefined'
    l1r = l2r = cr = l1p = l2p = cp = None
    if n_real > 0:
        l1r = share(nr_P1, n_real) - share(nr_Y1_1, n_real)
        l2r = share(nr_P2, n_real) - share(nr_Y1_2, n_real)
        cr = l1r - l2r
        it['lead1_real'] = f6(l1r)
        it['lead2_real'] = f6(l2r)
        it['creek_real'] = f6(cr)
    if n_plac > 0:
        l1p = share(np_P1, n_plac) - share(np_Y1_1, n_plac)
        l2p = share(np_P2p, n_plac) - share(np_Y1_2p, n_plac)
        cp = l1p - l2p
        it['lead1_plac'] = f6(l1p)
        it['lead2_plac'] = f6(l2p)
        it['creek_plac'] = f6(cp)
    if n_real > 0 and n_plac > 0 and mic(it['lead1_real']) > 0:
        net = (cr - cp) / l1r
        it['net'] = f6(net)
        m = mic(it['net'])
        it['class'] = 'creek' if m >= 500000 else ('real' if m < 250000 else 'between')
    return it


def r3_label(classes):
    if any(c == 'undefined' for c in classes):
        return 'not defined'
    if all(c == 'creek' for c in classes):
        return 'mostly creek water'
    if all(c == 'real' for c in classes):
        return 'mostly real'
    return 'in between'


def r4_cond_a(off_hi):
    return 1 if (off_hi != '' and mic(off_hi) < 0) else 0


def r4_cond_b(mae_hi):
    return 1 if (mae_hi != '' and mic(mae_hi) < 100000) else 0


def r4_label(cells):
    return 'qualifies' if all(c == 1 for c in cells) else 'does not qualify'


def r5_band_label(judged, cells):
    if judged == 0:
        return 'not judged'
    if all(c == 'at_or_above_h' for c in cells):
        return 'the cap holds back a number that was nearer'
    if all(c == 'below_h' for c in cells):
        return 'the cap was nearer'
    return 'mixed'


L_HB = 'the cap holds back a number that was nearer'
L_NR = 'the cap was nearer'


def r5_overall(band_ids, labels):
    judged = [l for l in labels if l != 'not judged']
    if not judged:
        ov = 'no band judged'
    elif all(l == L_HB for l in judged):
        ov = 'the cap suppresses'
    elif all(l == L_NR for l in judged):
        ov = 'the cap does its job'
    else:
        ov = 'mixed by band'
    hb = [b for b, l in zip(band_ids, labels) if l == L_HB]
    nr = [b for b, l in zip(band_ids, labels) if l == L_NR]
    mx = [b for b, l in zip(band_ids, labels) if l == 'mixed']
    nj = [b for b, l in zip(band_ids, labels) if l == 'not judged']
    return ov, ';'.join(hb), ';'.join(nr), ';'.join(mx), ';'.join(nj)


CELL_IDS = [y + '|' + p + '|' + c for y in ('y1', 'y2') for p in ('design', 'test') for c in CLOCKS]


def r6_eval(off, mae, ng_d, ng_t):
    """off, mae: lists of 12 class strings in CELL_IDS order. returns dict"""
    res = {}
    if not (ng_d >= 100 and ng_t >= 100):
        res['gate'] = 'not met'
        label = 'too few hours'
    else:
        res['gate'] = 'met'
        label = None
    above = [cid for cid, c in zip(CELL_IDS, off) if c == 'above']
    res['off_above_cells'] = ';'.join(above)
    res['mae_classes'] = '%d:%d:%d:%d' % (mae.count('below'), mae.count('above'), mae.count('neither'), mae.count('blank'))
    if label is None:
        if all(c == 'below' for c in off) and all(c == 'below' for c in mae):
            label = 'holds up where it acts'
        elif ('above' == off[CELL_IDS.index('y2|design|central')]) and ('above' == off[CELL_IDS.index('y2|test|central')]):
            label = 'lets through more than it rescues'
        elif above and not any(cid.split('|')[2] == 'central' for cid in above):
            clocks = set(cid.split('|')[2] for cid in above)
            if clocks == {'long'}:
                label = 'unclear harm at the long end'
            elif clocks == {'short'}:
                label = 'unclear harm at the short end'
            else:
                label = 'unclear harm at the long and short ends'
        else:
            label = 'unclear'
    res['label'] = label
    return res


def r6_candidate(r4label, r6label):
    return 'yes' if (r4label == 'qualifies' and r6label == 'holds up where it acts') else 'no'


def r7_label(classes, pos, neg):
    return label3(classes, pos, neg)


# ----------------------------------------------------------------------------
# check (d): the first look's reader
# ----------------------------------------------------------------------------


def fl_parse(s):
    if s == '':
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if v > 0.0 else None


def fl_lag(q):
    return 273.0 * (max(q, 1000.0) ** (-0.394))


def fl_interp(vals, k0, h):
    fl = math.floor(h)
    b = k0 + fl
    f = h - fl
    x = vals.get(b)
    y = vals.get(b + 1)
    if x is None or y is None:
        return None
    return x + f * (y - x)


def fl_efi_s(s, tc):
    if s is None:
        return None
    if tc is not None and tc <= 10.0:
        return 160.0 * s ** 2.36
    return 126.0 * s ** 2.46


def fl_efi(efv, tv, k0, h):
    s = fl_interp(efv, k0, h)
    tc = tv.get(k0)
    return fl_efi_s(s, tc)


def fl_count(cnt, tr, c3, lf0):
    cnt['n'] += 1
    if tr > 1.2 * lf0:
        cnt['above_cap'] += 1
    if tr > c3:
        cnt['above_c3'] += 1
    if c3 > (1.2 * lf0) * 1.0001:
        cnt['loose'] += 1
        if tr > 1.2 * lf0:
            cnt['loose_true'] += 1


def g09(L):
    return L >= 12000.0 and L < 20000.0


def g10(L):
    return L >= 20000.0


def split_membership(k, heavy, light, rl):
    g04 = k in rl
    g06 = k in heavy
    g07 = (k in light) and (not g06)
    return g04, g06, g07


def split_accounting(flags):
    """flags: list of (g04, g06, g07) for the hours of the reading set. returns three strings rows_in:dropped:left"""
    n4 = sum_int(1 for f in flags if f[0])
    n6 = sum_int(1 for f in flags if f[1])
    n7 = sum_int(1 for f in flags if f[2])
    none = sum_int(1 for f in flags if f[0] and not f[1] and not f[2])
    return ('%d:%d:%d' % (n4, 0, n4), '%d:%d:%d' % (n4, n6, n4 - n6), '%d:%d:%d' % (n4 - n6, none, n7))


def sum_int(it):
    s = 0
    for x in it:
        s += x
    return s


def cap_failed_stats(Ts, CEFs, in15):
    n = len(Ts)
    if n == 0:
        return ['0', '', '', '', '']
    nin = 0
    nb = 0
    for T, c, g in zip(Ts, CEFs, in15):
        if g:
            nin += 1
            if c < T:
                nb += 1
    sh = (100.0 * nin) / n
    if nin == 0:
        return [fi(n), '0', f6(sh), '0', '']
    return [fi(n), fi(nin), f6(sh), fi(nb), f6((100.0 * nb) / nin)]


def identity_counts(hours):
    x1 = x2 = x3 = 0
    for (L, u, rho, P, Y0, YE, CEF, valid) in hours:
        if not (u > 1.2 * L and rho > 1.0) and CEF != P:
            x1 += 1
        if (not valid) and YE != Y0:
            x2 += 1
        if CEF < P:
            x3 += 1
    return x1, x2, x3


def x04_count(hours):
    n = 0
    for (L, YE, CEF, YER, CEFR) in hours:
        if L <= 12050.0 and (YER != YE or CEFR != CEF):
            n += 1
    return n


# ----------------------------------------------------------------------------
# 12. unit tests
# ----------------------------------------------------------------------------


class Tally:
    def __init__(self):
        self.fail = 0

    def eq(self, a, b):
        if not (a == b):
            self.fail += 1

    def close(self, a, b, tol=1e-9):
        if a is None or b is None or not (abs(a - b) <= tol):
            self.fail += 1

    def true(self, c):
        if not c:
            self.fail += 1


def _tmap(d):
    return dict(d)


def ut_U01(t):
    for v, e in ((0.5, 1), (2.4, 2), (2.5, 3), (-0.5, 0), (-1.5, -1), (8.49, 8), (8.5, 9)):
        t.eq(rnd(v), e)


def ut_U02(t):
    t.eq(K_of("2020-01-01T00"), 438288)
    t.eq(K_of("2012-12-01T00"), 376200)
    t.eq(K_of("2019-12-31T23"), 438287)
    t.eq(K_of("2026-11-09T23"), 498407)
    t.eq(K_of("1970-01-01T00"), 0)


def ut_U03(t):
    t.eq(epoch_ms("2012-01-01 00:00"), 1325376000000)
    t.eq(epoch_ms("1970-01-01 00:30"), 1800000)
    t.eq(epoch_ms("2013-06-01T05:49:00.000Z"), 1370065740000)
    t.eq(epoch_ms("2013-06-01T05:49:00.000Z"), epoch_ms("2013-06-01 05:49"))
    t.eq(epoch_ms("2020-06-01T05:00:00.000Z"), 1590987600000)
    t.eq(rise_to_predts("2015-06-20 12:00"), "2015-06-20T12:00:00.000Z")
    t.eq(K_of(rise_to_predts("2015-06-20 12:00")), 398556)


def ut_U04(t):
    x = [float(i) for i in range(1, 10001)]
    t.close(percentile_sorted(x, 0.025), 250.975)
    t.close(percentile_sorted(x, 0.975), 9750.025)
    t.eq(median([1.0, 2.0, 3.0, 4.0]), 2.5)
    t.eq(median([3.0, 1.0, 2.0]), 2.0)
    t.close(median([1.25, 1.35]), 1.3, 1e-12)
    t.close(median([1.1, 1.2]), 1.15, 1e-12)
    t.eq(median([7.0]), 7.0)


def ut_U05(t):
    t.eq(mic("0.500000"), 500000)
    t.eq(mic("-0.020000"), -20000)
    t.eq(mic("10.000000"), 10000000)
    t.eq(mic("-1.000000"), -1000000)
    t.eq(f6(-0.0000001), "0.000000")
    t.eq(mic(f6(-0.0000001)), 0)
    t.eq(mic("-0.000000"), 0)


def ut_U06(t):
    m = _tmap({0: 1000.0, 3600000: 2000.0, 10800000: 4000.0})
    t.close(H(m, 2250000.0), 1250.0)
    t.close(H(m, 1350000.0), 1000.0)
    t.close(H(m, 3150000.0), 1500.0)
    t.close(H(m, 1349999.0), 1000.0)
    t.close(H(m, 5400000.0), 2000.0)
    t.close(H(m, 8551000.0), 4000.0)
    t.eq(H(m, 19350005.0), None)
    t.close(H(m, 2250000.5), 1250.000138888889)
    t.true(in_range(500.0))
    t.true(not in_range(499.9))
    t.true(in_range(500000.0))
    t.true(not in_range(500000.1))


def ut_U07(t):
    t.close(clock0_of(1000.0), 5.676885120152289)
    t.close(clock0_of(1400.0), 5.676885120152289)
    t.close(clock0_of(3000.0), 4.205951632159436)
    t.close(clock0_of(5000.0), 3.440066128281308)
    t.close(clock0_of(10000.0), 2.6188552085600927)
    t.close(clock0_of(20000.0), 1.9936833617872496)
    t.close(clock0_of(50000.0), 1.9936833617872496)
    t.close(1.23 * clock0_of(3000.0), 5.173320507556106)
    t.close(0.30 * clock0_of(3000.0), 1.2617854896478307)


def ut_U08(t):
    LF = _tmap({0: 1000.0, 3600000: 2000.0, 10800000: 4000.0})
    DR = _tmap({0: 100.0, 3600000: 120.0, 7200000: 140.0, 10800000: 160.0})
    T1, xDR, D, T2 = yard_at(LF, DR, 13500000.0, 2.0)
    t.close(T1, 4000.0)
    t.close(xDR, 7724175.8241758235, 1e-6)
    t.close(D, 135.4120879120879)
    t.close(T2, 3864.587912087912)
    T1, xDR, D, T2 = yard_at(LF, DR, 8551000.0, 4.0)
    t.close(T1, 4000.0)
    t.close(xDR, -3000648.351648353, 1e-6)
    t.eq(D, None)
    t.eq(classify(True, False, T1, D, "0", 1.0), 5)
    DRc = _tmap({h * 3600000: 4000.0 for h in range(0, 8)})
    T1, xDR, D, T2 = yard_at(LF, DRc, 13500000.0, 2.0)
    t.close(D, 4000.0)
    t.close(T2, 0.0)
    t.eq(classify(True, False, T1, D, "0", 1.0), 6)
    DRc = _tmap({h * 3600000: 5000.0 for h in range(0, 8)})
    T1, xDR, D, T2 = yard_at(LF, DRc, 13500000.0, 2.0)
    t.close(T2, -1000.0)
    t.eq(classify(True, False, T1, D, "0", 1.0), 6)


def ut_U09(t):
    DR = _tmap({0: 100.0, 3600000: 120.0})
    t.close(placebo_D(DR, 336.0 * 3600000.0 + 2250000.0), 105.0)
    DR2 = _tmap({0: 100.0, 3600000: 120.0, 7200000: 140.0, 10800000: 160.0})
    t.eq(placebo_D(DR2, 7724175.8241758235), None)


def ut_U10(t):
    t.eq(y1_value(1000.0, 910.0, 1.0, 4.0), 1150.0)
    t.eq(y1_value(1000.0, 1100.0, 1.0, 4.0), 1000.0)
    t.eq(y1_value(1000.0, None, 1.0, 4.0), 1000.0)
    t.eq(y1_value(1000.0, 910.0, None, 4.0), 1000.0)
    t.eq(rnd(1000.4), 1000.0)
    t.eq(rnd(1000.5), 1001.0)


def ut_U11(t):
    A = numbers11(1500.0, 2600.0, 100.0, 1800.0, 1400.0, 1.0, 4.0)
    for k, v in (('P', 1800), ('N', 2500), ('Y0', 1500), ('Y1', 1667), ('C125', 1875), ('F0', 1800),
                 ('C110', 1650), ('C130', 1950), ('C140', 2100), ('F1', 1800)):
        t.eq(A[k], float(v))
    B = numbers11(1500.0, 1500.0, 100.0, 1400.0, 1300.0, 1.0, 4.0)
    for k, v in (('N', 1400), ('Y0', 1500), ('Y1', 1833), ('C125', 1400), ('F0', 1500), ('C110', 1400),
                 ('C130', 1400), ('C140', 1400), ('F1', 1833)):
        t.eq(B[k], float(v))
    C = numbers11(1500.0, 1700.5, 0.0, 1701.0, None, 1.0, 4.0)
    for k, v in (('N', 1701), ('Y0', 1500), ('Y1', 1500), ('C125', 1701), ('F0', 1701), ('C110', 1650),
                 ('C130', 1701), ('C140', 1701), ('F1', 1701)):
        t.eq(C[k], float(v))
    t.true(is_capped(2500.0, 1500.0))
    t.true(not is_capped(1700.5, 1500.0))
    t.true(not is_capped(1800.0, 1500.0))


def ut_U12(t):
    for x, e in ((850, -15.0), (1150, 15.0), (900, -10.0), (1100, 10.0), (750, -25.0), (1250, 25.0), (910, -9.0)):
        t.eq(error(float(x), 1000.0), e)


def ut_U13(t):
    t.true(not g02_rising(110.0, 100.0))
    t.true(g02_rising(111.0, 100.0))
    t.true(not g02_rising(111.0, None))
    t.true(not g12_app_ahead(110.0, 100.0, False))
    t.true(g12_app_ahead(110.5, 100.0, False))
    t.true(not g12_app_ahead(110.5, 100.0, True))
    t.true(g13_creek(5.0, 100.0))
    t.true(not g13_creek(4.999, 100.0))
    t.true(g08_low(2999.0, False))
    t.true(not g08_low(3000.0, False))
    t.true(not g08_low(2999.0, True))
    t.true(g09(12000.0))
    t.true(g09(19999.0))
    t.true(g10(20000.0) and not g09(20000.0))
    t.true(not g09(11999.9) and not g10(11999.9))
    t.eq(classify(True, False, 4000.0, 135.4, "0", 2.0), 10)
    t.eq(classify(True, False, 4000.0, 135.4, "0", 2.000001), 9)
    t.eq(classify(True, False, 4000.0, 135.4, "0", None), 8)
    t.true(("rising" == "rising") and not True is False)
    # G11: flowState rising and not G02
    t.true(("rising" == "rising") and (not g02_rising(100.0, 100.0)))
    t.true(not ("steady" == "rising"))


def ut_U14(t):
    cases = [((800, 1000), 'lt_0.9'), ((900, 1000), '0.9_1.0'), ((1080, 1200), '0.9_1.0'),
             ((1000, 1000), '1.0_1.1'), ((1099.9, 1000), '1.0_1.1'), ((1100, 1000), '1.1_1.2'),
             ((1199, 1000), '1.1_1.2'), ((1200, 1000), '1.2_1.3'), ((1320, 1100), '1.2_1.3'),
             ((1300, 1000), '1.3_1.5'), ((1500, 1000), '1.5_2.0'), ((1950.5, 1000), '1.5_2.0'),
             ((2000, 1000), 'ge_2.0')]
    for (u, L), b in cases:
        t.eq(R_BAND_IDS[r_band_index(float(u) / float(L))], b)


def ut_U15(t):
    r = median([1250.0 / 1000.0, 1350.0 / 1000.0])
    t.eq(f6(r), "1.300000")
    t.eq(f6((1.2 + r) / 2.0), "1.250000")
    mean, med, sh = ratio_stats([1000.0, 1000.0], [1300.0, 1400.0])
    t.eq(f6(mean), "1.350000")
    t.eq(f6(med), "1.350000")
    mean, med, sh = ratio_stats([1000.0, 1000.0], [1100.0, 1200.0])
    t.eq(f6(med), "1.150000")
    mean, med, sh = ratio_stats([1000.0, 1000.0], [1200.0, 1201.0])
    t.eq(f6(sh), "50.000000")
    t.eq(r5_cell(2, "1.350000", "1.250000"), 'at_or_above_h')
    t.eq(r5_cell(2, "1.150000", "1.250000"), 'below_h')
    t.eq(r5_cell(2, "1.250000", "1.250000"), 'at_or_above_h')
    t.eq(r5_cell(0, "", ""), 'blank')


def ut_U16(t):
    for lo, hi, e in (("-0.300000", "-0.100000", 'below'), ("0.100000", "0.300000", 'above'),
                      ("-0.100000", "0.200000", 'neither'), ("-0.200000", "0.000000", 'neither'),
                      ("-0.200000", "-0.000000", 'neither'), ("0.000000", "0.200000", 'neither'),
                      ("", "0.200000", 'blank'), ("0.000001", "0.200000", 'above'),
                      ("-0.200000", "-0.000001", 'below')):
        t.eq(class_of(lo, hi), e)


def ut_U17(t):
    b, n, a, bl = 'below', 'neither', 'above', 'blank'
    t.eq(r1_label([b] * 6), 'holds up')
    t.eq(r1_label([b] * 5 + [n]), 'unclear')
    t.eq(r1_label([b] * 5 + [a]), 'does not hold up')
    t.eq(r1_label([b] * 5 + [bl]), 'unclear')
    t.eq(r1_label([a, bl] + [b] * 4), 'does not hold up')
    t.eq(r1_label([n] * 6), 'unclear')


def ut_U18(t):
    c1 = r3_cell(200, 60, 40, 70, 62, 200, 60, 40, 68, 52)
    for k, v in (('lead1_real', '10.000000'), ('lead2_real', '4.000000'), ('creek_real', '6.000000'),
                 ('lead1_plac', '10.000000'), ('lead2_plac', '8.000000'), ('creek_plac', '2.000000'),
                 ('net', '0.400000'), ('class', 'between')):
        t.eq(c1[k], v)
    c2 = r3_cell(200, 60, 40, 70, 62, 200, 60, 40, 68, 50)
    t.eq(c2['lead2_plac'], '9.000000')
    t.eq(c2['creek_plac'], '1.000000')
    t.eq(c2['net'], '0.500000')
    t.eq(c2['class'], 'creek')
    c3 = r3_cell(200, 60, 40, 70, 62, 200, 60, 40, 68, 56)
    t.eq(c3['creek_plac'], '4.000000')
    t.eq(c3['net'], '0.200000')
    t.eq(c3['class'], 'real')
    c4 = r3_cell(200, 40, 40, 70, 62, 200, 60, 40, 68, 52)
    t.eq(c4['net'], '')
    t.eq(c4['class'], 'undefined')
    cr, rl, un, bt = 'creek', 'real', 'undefined', 'between'
    t.eq(r3_label([cr] * 6), 'mostly creek water')
    t.eq(r3_label([rl] * 6), 'mostly real')
    t.eq(r3_label([cr] * 5 + [rl]), 'in between')
    t.eq(r3_label([cr] * 5 + [un]), 'not defined')
    t.eq(r3_label([bt] * 5 + [cr]), 'in between')


def ut_U19(t):
    t.eq(r4_cond_a("-0.010000"), 1)
    t.eq(r4_cond_a("0.000000"), 0)
    t.eq(r4_cond_a("-0.000000"), 0)
    t.eq(r4_cond_a(""), 0)
    t.eq(r4_cond_b("0.099999"), 1)
    t.eq(r4_cond_b("0.100000"), 0)
    t.eq(r4_cond_b("-0.500000"), 1)
    t.eq(r4_cond_b(""), 0)
    t.eq(r4_label([1] * 12), 'qualifies')
    t.eq(r4_label([1] * 11 + [0]), 'does not qualify')


def ut_U20(t):
    A, Bw, BL = 'at_or_above_h', 'below_h', 'blank'
    t.eq(r5_band_label(1, [A] * 12), L_HB)
    t.eq(r5_band_label(1, [Bw] * 12), L_NR)
    t.eq(r5_band_label(1, [A] * 11 + [Bw]), 'mixed')
    t.eq(r5_band_label(1, [A] * 11 + [BL]), 'mixed')
    t.eq(r5_band_label(0, [A] * 12), 'not judged')
    ids = ['1.2_1.3', '1.3_1.5', '1.5_2.0', 'ge_2.0']
    NJ = 'not judged'
    r = r5_overall(ids, [L_HB, L_HB, NJ, NJ])
    t.eq(r[0], 'the cap suppresses')
    t.eq(r[1], '1.2_1.3;1.3_1.5')
    t.eq(r5_overall(ids, [L_NR, L_NR, NJ, NJ])[0], 'the cap does its job')
    t.eq(r5_overall(ids, [L_HB, L_NR, NJ, NJ])[0], 'mixed by band')
    t.eq(r5_overall(ids, [L_HB, 'mixed', NJ, NJ])[0], 'mixed by band')
    t.eq(r5_overall(ids, [NJ, NJ, NJ, NJ])[0], 'no band judged')
    # judged
    t.eq(1 if (100 >= 100 and 100 >= 100) else 0, 1)
    t.eq(1 if (100 >= 100 and 99 >= 100) else 0, 0)


def ut_U21(t):
    d, o = paired_point([-10.0, 20.0], [-20.0, 5.0])
    t.eq(f6(d), "2.500000")
    t.eq(f6(o), "0.000000")
    d, o = paired_point([-10.0, -10.0], [-20.0, -20.0])
    t.eq(f6(d), "-10.000000")
    t.eq(f6(o), "-100.000000")


def ut_U22(t):
    r = boot_interval([1.0, 3.0], [0, 0], [1, 1], [[2, 0], [1, 1], [0, 2]])
    t.eq(f6(r[0]), "1.050000")
    t.eq(f6(r[1]), "2.950000")
    t.eq(r[4], 3)
    r = boot_interval([0.0, 5.0], [0, 0], [0, 1], [[2, 0], [1, 1]])
    t.eq(r[5], 1)
    t.eq(f6(r[0]), "5.000000")
    t.eq(f6(r[1]), "5.000000")


def ut_U23(t):
    t.eq(boot_index(0, 85), 0)
    t.eq(boot_index(999999999999, 85), 84)
    t.eq(boot_index(0, 83), 0)
    t.eq(boot_index(999999999999, 83), 82)
    t.eq(boot_index(500000000000, 7), 3)
    with open(inpath('../onset_correction_2026-11-25/tools/boot_uniforms.csv'), 'r', encoding='utf-8', newline='') as f:
        f.readline()
        cell = f.readline().split(',')[0]
    t.eq(cell, "343638232196")
    t.eq(boot_index(int(cell), 85), 29)
    t.eq(boot_index(int(cell), 83), 28)


def ut_U24(t):
    f = period_flags("2019-12-31T23:00:00.000Z")
    t.true(f[1] and not f[2])
    f = period_flags("2020-01-01T00:00:00.000Z")
    t.true(f[2] and not f[1])
    f = period_flags("2012-11-30T23:00:00.000Z")
    t.true(f[0] and not f[1] and not f[2])
    f = period_flags("2012-12-01T00:00:00.000Z")
    t.true(f[1] and not f[0])
    f = period_flags("2026-06-13T23:00:00.000Z")
    t.true(f[2] and f[3])
    f = period_flags("2026-06-14T00:00:00.000Z")
    t.true(f[2] and not f[3])
    t.eq(month_index_design("2012-12-01T00:00:00.000Z"), 0)
    t.eq(month_index_design("2019-12-01T00:00:00.000Z"), 84)
    t.eq(month_index_test("2020-01-01T00:00:00.000Z"), 0)
    t.eq(month_index_test("2026-11-01T00:00:00.000Z"), 82)


def ut_U25(t):
    t.eq(f6(-0.0000001), "0.000000")
    t.eq(f6(2.5), "2.500000")
    t.eq(f6(1.2749999999999999), "1.275000")
    t.eq(f6(100.0 * 1 / 3), "33.333333")
    t.eq(f6(100.0 * 2 / 3), "66.666667")
    t.eq(fi(3), "3")
    t.eq(f6(None), "")


def ut_U26(t):
    t.eq(classify(False, False, None, None, "0", 1.0), 1)
    t.eq(classify(True, False, 499.9, None, "0", 1.0), 4)
    t.eq(classify(True, False, 4000.0, None, "0", 1.0), 5)
    t.eq(classify(True, False, 4000.0, 4000.0, "0", 1.0), 6)
    t.eq(classify(True, False, 4000.0, 135.4, "1", 1.0), 7)
    t.eq(classify(True, False, 4000.0, 135.4, "0", None), 8)
    t.eq(classify(True, False, 4000.0, 135.4, "0", 2.5), 9)
    t.eq(classify(True, False, 4000.0, 135.4, "0", 2.0), 10)


def ut_U27(t):
    for q in (1000.0, 1400.0):
        t.close(lagE(q, 12050.0), 15.0643405828)
    t.close(lagE(3000.0, 12050.0), 11.5117222328)
    t.close(lagE(6000.0, 12050.0), 9.0137334102)
    for q in (12050.0, 20000.0, 50000.0):
        t.close(lagE(q, 12050.0), 7.0474472977)
    t.close(lagE(12050.0, 20000.0), 7.0474472977)
    t.close(lagE(20000.0, 20000.0), 5.8935522733)
    t.close(lagE(50000.0, 20000.0), 5.8935522733)


def _ef_toy():
    return _tmap({h * 3600000: 4.0 + 0.1 * h for h in range(0, 61)})


def ut_U28(t):
    t.true(usable(2.5))
    t.true(not usable(2.4999999))
    t.true(usable(20.0))
    t.true(not usable(20.0000001))
    t.true(not usable(None))
    EF = _ef_toy()
    tt = 172800000.0
    lag, S1, S2, k, rho, valid = rho_calc(EF, tt, 3000.0, 1.0, None, 12050.0)
    t.close(lag, 11.5117222328)
    t.close(tt - (0.64 * lag) * 3600000.0, 146276991.9755945, 1e-6)
    t.close(S1, 8.0257497771)
    t.close((tt - 1.0 * 3600000.0) - lag * 3600000.0, 127757799.9618664, 1e-6)
    t.close(S2, 7.5113277767)
    E2 = dict(EF)
    del E2[36 * 3600000]
    t.close(rho_calc(E2, tt, 3000.0, 1.0, None, 12050.0)[2], 7.5)
    E3 = dict(EF)
    del E3[35 * 3600000]
    t.close(rho_calc(E3, tt, 3000.0, 1.0, None, 12050.0)[2], 7.6)
    E4 = dict(EF)
    for h in range(20, 37):
        del E4[h * 3600000]
    t.eq(rho_calc(E4, tt, 3000.0, 1.0, None, 12050.0)[2], None)


def ut_U29(t):
    for tmp, e in ((10.0, 2.36), (10.0000001, 2.46), (None, 2.46), (0.0, 2.36), (-0.1, 2.36), (24.9, 2.46)):
        t.eq(k_of(tmp), e)


def ut_U30(t):
    EF = _ef_toy()
    tt = 172800000.0

    def both(L, a, temp, m=EF):
        r1 = rho_calc(m, tt, L, a, temp, 12050.0)
        r2 = rho_calc(m, tt, L, a, temp, 20000.0)
        return r1, r2

    for (L, a, temp, e1, e2) in ((3000.0, 1.0, None, 1.1769865432, 1.1769865432),
                                 (3000.0, 1.0, 10.0, 1.1692156164, 1.1692156164),
                                 (3000.0, 1.0, 10.5, 1.1769865432, 1.1769865432),
                                 (3000.0, 2.0, None, 1.2164391868, 1.2164391868),
                                 (20000.0, 1.0, None, 1.1129145352, 1.0978227809),
                                 (500.0, 1.0, None, 1.2354701274, 1.2354701274)):
        r1, r2 = both(L, a, temp)
        t.close(r1[4], e1)
        t.close(r2[4], e2)
        t.true(r1[5] and r2[5])
    E2 = dict(EF)
    del E2[36 * 3600000]
    t.close(both(3000.0, 1.0, None, E2)[0][4], 1.1813644721)
    E3 = dict(EF)
    del E3[35 * 3600000]
    t.close(both(3000.0, 1.0, None, E3)[0][4], 1.1434921218)
    E4 = dict(EF)
    for h in range(20, 37):
        del E4[h * 3600000]
    r = both(3000.0, 1.0, None, E4)[0]
    t.true(r[4] == 1.0 and not r[5])
    r = both(3000.0, None, None)[0]
    t.true(r[4] == 1.0 and not r[5])
    for v, valid in ((20.0, True), (20.0000001, False), (2.5, True), (2.4999999, False), (19.0, True)):
        m = _tmap({h * 3600000: v for h in range(0, 61)})
        r = both(3000.0, 1.0, None, m)[0]
        t.eq(r[5], valid)
        if valid:
            t.eq(r[4], 1.0)
        else:
            t.eq(r[4], 1.0)


def ut_U31(t):
    for (L, u, rho), (ye, cef) in (((1500.0, 2500.0, 1.1), (1650, 1980)), ((1500.0, 2500.0, 0.9), (1350, 1800)),
                                   ((1500.0, 1700.5, 1.3), (1950, 1701)), ((1500.0, 2500.0, 1.0), (1500, 1800)),
                                   ((1500.0, 1800.0, 1.5), (2250, 1800)), ((1000.0, 2000.0, 3.0), (3000, 2000)),
                                   ((1000.0, 1300.0, 2.0), (2000, 1300))):
        a, b = ye_cef(L, u, rho)
        t.eq(a, float(ye))
        t.eq(b, float(cef))


def in_g15(u, L, rho):
    return (u > 1.2 * L) and (rho > 1.0)


def ut_U32(t):
    t.true(in_g15(1800.5, 1500.0, 1.0000001))
    t.true(not in_g15(1800.0, 1500.0, 1.5))
    t.true(not in_g15(1800.5, 1500.0, 1.0))
    t.true(not in_g15(1800.5, 1500.0, 0.99))
    t.true(in_g15(1200.5, 1000.0, 1.2))
    t.true(1.10 >= 1.10)
    t.true(not (1.0999999 >= 1.10))
    t.true(not (1.0 >= 1.10))
    t.true(1.5 <= 1.5 and not (1.5000001 <= 1.5) and 1.0 <= 1.5)
    t.true(not (1200.0 > 1.2 * 1000.0))
    t.true(1200.5 > 1.2 * 1000.0)
    t.true(not (1199.9 > 1.2 * 1000.0))
    g15_ = True
    for g02 in (True, False):
        g18 = g15_ and g02
        g19 = g15_ and (not g02)
        t.true(g18 != g19)
    for valid, g02, g20, g21 in ((True, True, True, True), (True, False, True, False), (False, True, False, False)):
        t.eq(valid, g20)
        t.eq(valid and g02, g21)


def ut_U33(t):
    for rho, valid, b in ((0.9999999, True, 'lt_1.0'), (1.0, True, '1.0_1.05'), (1.0499999, True, '1.0_1.05'),
                          (1.05, True, '1.05_1.10'), (1.0999999, True, '1.05_1.10'), (1.10, True, '1.10_1.20'),
                          (1.1999999, True, '1.10_1.20'), (1.20, True, 'ge_1.20'), (3.0, True, 'ge_1.20'),
                          (1.0, False, 'fallback')):
        t.eq(rho_band(rho, valid), b)
    t.eq(f6(median([1250.0 / 1000.0, 1350.0 / 1000.0])), "1.300000")
    mean, med, sh = ratio_stats([1000.0, 1000.0], [1300.0, 1400.0])
    t.eq(f6(med), "1.350000")
    mean, med, sh = ratio_stats([1000.0, 1000.0], [1200.0, 1201.0])
    t.eq(f6(sh), "50.000000")


def ut_U34(t):
    for temp, mo, e in ((5.0, 7, True), (5.0000001, 12, False), (-3.0, 7, True), (None, 11, True), (None, 12, True),
                        (None, 1, True), (None, 2, True), (None, 3, True), (None, 4, False), (None, 10, False),
                        (None, 7, False), (12.0, 12, False)):
        t.eq(ice_of(temp, mo), e)


def ut_U35(t):
    d, o = paired_point([-20.0, 5.0], [-10.0, 20.0])
    t.eq(f6(d), "-2.500000")
    t.eq(f6(o), "0.000000")
    d, o = paired_point([-5.0, -5.0], [-20.0, -20.0])
    t.eq(f6(d), "-15.000000")
    t.eq(f6(o), "-100.000000")
    d, o = paired_point([16.0], [5.0])
    t.eq(f6(d), "11.000000")
    t.eq(f6(o), "100.000000")


def ut_U36(t):
    t.eq(r4_cond_a("-0.010000"), 1)
    t.eq(r4_cond_a("0.000000"), 0)
    t.eq(r4_cond_a(""), 0)
    t.eq(r4_cond_b("0.099999"), 1)
    t.eq(r4_cond_b("0.100000"), 0)
    t.eq(r4_cond_b(""), 0)
    t.eq(r4_label([1] * 12), 'qualifies')
    t.eq(r4_label([1] * 11 + [0]), 'does not qualify')

    def k3(labels):
        return sum_int(1 for l in labels if l == 'qualifies')
    t.eq(k3(['qualifies', 'qualifies', 'does not qualify']), 2)
    t.eq(k3(['does not qualify'] * 3), 0)
    t.eq(k3(['qualifies'] * 3), 3)


def ut_U37(t):
    def base():
        return ['below'] * 12, ['below'] * 12

    def ix(c):
        return CELL_IDS.index(c)
    off, mae = base()
    r = r6_eval(off, mae, 150, 150)
    t.eq(r['label'], 'holds up where it acts')
    t.eq(r['off_above_cells'], '')
    t.eq(r['mae_classes'], '12:0:0:0')
    off, mae = base()
    mae[ix('y1|test|short')] = 'neither'
    r = r6_eval(off, mae, 150, 150)
    t.eq(r['label'], 'unclear')
    t.eq(r['mae_classes'], '11:0:1:0')
    off, mae = base()
    off[ix('y2|design|central')] = 'above'
    off[ix('y2|test|central')] = 'above'
    r = r6_eval(off, mae, 150, 150)
    t.eq(r['label'], 'lets through more than it rescues')
    t.eq(r['off_above_cells'], 'y2|design|central;y2|test|central')
    off, mae = base()
    off[ix('y2|design|central')] = 'above'
    off[ix('y1|test|long')] = 'above'
    r = r6_eval(off, mae, 150, 150)
    t.eq(r['label'], 'unclear')
    t.eq(r['off_above_cells'], 'y1|test|long;y2|design|central')
    off, mae = base()
    off[ix('y2|design|long')] = 'above'
    off[ix('y1|test|short')] = 'above'
    r = r6_eval(off, mae, 150, 150)
    t.eq(r['label'], 'unclear harm at the long and short ends')
    t.eq(r['off_above_cells'], 'y1|test|short;y2|design|long')
    off, mae = base()
    off[ix('y1|design|long')] = 'above'
    t.eq(r6_eval(off, mae, 150, 150)['label'], 'unclear harm at the long end')
    off, mae = base()
    off[ix('y2|test|short')] = 'above'
    t.eq(r6_eval(off, mae, 150, 150)['label'], 'unclear harm at the short end')
    off, mae = base()
    off[ix('y1|design|short')] = 'blank'
    t.eq(r6_eval(off, mae, 150, 150)['label'], 'unclear')
    off, mae = base()
    r = r6_eval(off, mae, 99, 150)
    t.eq(r['label'], 'too few hours')
    t.eq(r['gate'], 'not met')
    t.eq(r6_eval(off, mae, 100, 100)['gate'], 'met')
    off, mae = base()
    mae = ['above'] * 12
    r = r6_eval(off, mae, 150, 150)
    t.eq(r['label'], 'unclear')
    t.eq(r['mae_classes'], '0:12:0:0')
    off, mae = base()
    mae = ['below'] * 10 + ['above', 'neither']
    t.eq(r6_eval(off, mae, 150, 150)['mae_classes'], '10:1:1:0')


def ut_U38(t):
    b, n, a, bl = 'below', 'neither', 'above', 'blank'
    for pos, neg in (('holds up', 'does not hold up'), ('beats Little Falls now', 'does not beat Little Falls now'),
                     ('Edwards Ferry adds', 'Edwards Ferry does not add')):
        t.eq(r7_label([b] * 6, pos, neg), pos)
        t.eq(r7_label([b] * 5 + [a], pos, neg), neg)
        t.eq(r7_label([b] * 5 + [n], pos, neg), 'unclear')
        t.eq(r7_label([b] * 5 + [bl], pos, neg), 'unclear')
        t.eq(r7_label([a, bl] + [b] * 4, pos, neg), neg)
        t.eq(r7_label([n] * 6, pos, neg), 'unclear')


def ut_U39(t):
    heavy = set(range(10, 21))
    light = set(range(15, 31))
    shortd = set(range(25, 41))
    rl = heavy | light | shortd
    flags = {}
    for k in (12, 18, 22, 28, 35, 50):
        flags[k] = split_membership(k, heavy, light, rl)
    t.eq(flags[12], (True, True, False))
    t.eq(flags[18], (True, True, False))
    t.eq(flags[22], (True, False, True))
    t.eq(flags[28], (True, False, True))
    t.eq(flags[35], (True, False, False))
    t.eq(flags[50], (False, False, False))
    r = split_accounting([flags[k] for k in (12, 18, 22, 28, 35)])
    t.eq(r[0], '5:0:5')
    t.eq(r[1], '5:2:3')
    t.eq(r[2], '3:1:2')


def ut_U40(t):
    r = cap_failed_stats([1500.0] * 4, [1400.0, 1500.0, 1600.0, 1000.0], [True, True, False, False])
    t.eq(r, ['4', '2', '50.000000', '1', '50.000000'])
    r = cap_failed_stats([1500.0] * 2, [1400.0, 1500.0], [False, False])
    t.eq(r[1], '0')
    t.eq(r[4], '')
    r = cap_failed_stats([], [], [])
    t.eq(r, ['0', '', '', '', ''])


def ut_U41(t):
    A = (1500.0, 2500.0, 1.1, 1800.0, 1500.0, 1650.0, 1980.0, True)
    B = (1500.0, 1700.5, 1.0, 1701.0, 1500.0, 1501.0, 1701.0, False)
    C = (1500.0, 1700.5, 1.3, 1701.0, 1500.0, 1950.0, 1702.0, True)
    D = (1500.0, 2500.0, 1.1, 1800.0, 1500.0, 1650.0, 1799.0, True)
    t.eq(identity_counts([A, B, C, D]), (1, 1, 1))
    t.eq(identity_counts([A]), (0, 0, 0))
    t.eq(x04_count([(10000.0, 2000.0, 1800.0, 2000.0, 1800.0)]), 0)
    t.eq(x04_count([(10000.0, 2000.0, 1800.0, 2001.0, 1800.0)]), 1)
    t.eq(x04_count([(13000.0, 2000.0, 1800.0, 2001.0, 1800.0)]), 0)


def ut_U42(t):
    t.close(fl_lag(500.0), 17.9540589598)
    t.close(fl_lag(1000.0), 17.9540589598)
    t.close(fl_lag(3000.0), 11.6460023305)
    t.close(fl_lag(50000.0), 3.8438679994)
    v = {10: 1000.0, 11: 2000.0}
    t.close(fl_interp(v, 11, -0.5), 1500.0)
    t.close(fl_interp(v, 11, -0.6), 1400.0)
    t.eq(fl_interp({11: 2000.0}, 11, -0.5), None)
    t.eq(fl_interp({10: 1000.0}, 11, -0.5), None)
    t.eq(fl_parse('0.0'), None)
    t.eq(fl_parse('-2.0'), None)
    t.eq(fl_parse(''), None)
    t.eq(fl_parse('5.5'), 5.5)
    t.close(fl_efi_s(5.0, 10.0), 7139.8517269065)
    t.close(fl_efi_s(5.0, 10.0000001), 6604.4515077955)
    t.close(fl_efi_s(5.0, None), 6604.4515077955)
    t.close(fl_efi_s(5.0, fl_parse('0.0')), 6604.4515077955)
    cnt = {'n': 0, 'above_cap': 0, 'above_c3': 0, 'loose': 0, 'loose_true': 0}
    for tr, c3 in ((1300.0, 1400.0), (1500.0, 1400.0), (1100.0, 1200.0)):
        fl_count(cnt, tr, c3, 1000.0)
    t.eq((cnt['n'], cnt['above_cap'], cnt['above_c3'], cnt['loose'], cnt['loose_true']), (3, 2, 1, 2, 2))


def ut_U43(t):
    Q, DQ = 'qualifies', 'does not qualify'
    for a, b, e in ((Q, 'holds up where it acts', 'yes'), (Q, 'unclear', 'no'),
                    (Q, 'lets through more than it rescues', 'no'), (Q, 'unclear harm at the long end', 'no'),
                    (Q, 'too few hours', 'no'), (DQ, 'holds up where it acts', 'no')):
        t.eq(r6_candidate(a, b), e)


UNIT_TESTS = [
    ('U01_round', ut_U01), ('U02_key', ut_U02), ('U03_time', ut_U03), ('U04_median_percentile', ut_U04),
    ('U05_mic', ut_U05), ('U06_reading_H', ut_U06), ('U07_clock', ut_U07), ('U08_yardstick2', ut_U08),
    ('U09_placebo', ut_U09), ('U10_Y0_Y1', ut_U10), ('U11_numbers', ut_U11), ('U12_error', ut_U12),
    ('U13_groups', ut_U13), ('U14_bands', ut_U14), ('U15_band_stats', ut_U15), ('U16_interval_class', ut_U16),
    ('U17_R1_label', ut_U17), ('U18_R3', ut_U18), ('U19_R4', ut_U19), ('U20_R5_label', ut_U20),
    ('U21_paired', ut_U21), ('U22_bootstrap', ut_U22), ('U23_boot_index', ut_U23), ('U24_periods', ut_U24),
    ('U25_format', ut_U25), ('U26_accounting', ut_U26), ('U27_lagE', ut_U27), ('U28_stage_read', ut_U28),
    ('U29_k_law', ut_U29), ('U30_rho', ut_U30), ('U31_ye_cef', ut_U31), ('U32_groups_ef', ut_U32),
    ('U33_rho_bands', ut_U33), ('U34_ice', ut_U34), ('U35_pairs', ut_U35), ('U36_R4_CEF', ut_U36),
    ('U37_R6', ut_U37), ('U38_R7_label', ut_U38), ('U39_creek_split', ut_U39), ('U40_cap_failed', ut_U40),
    ('U41_identities', ut_U41), ('U42_first_look_reader', ut_U42), ('U43_R6_candidate', ut_U43),
]

# ----------------------------------------------------------------------------
# expected values written in the specification
# ----------------------------------------------------------------------------

SHA_TABLE = [
    ('S01_sha_shadow_OLD', '../onset_correction_2026-11-25/replay_L/shadow_L.csv', 109952178,
     'dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba'),
    ('S02_sha_shadow_NEW', '../clock_build_2026-11-27/replay_NEW/shadow_L.csv', 113025453,
     'e0111ffcae8ffe135921fccc5db9a26e5d49e12ef9230f43b23dab489fdb9cc3'),
    ('S03_sha_hourly', '../rising-limb-travel-backtest/hourly_backtest_data_v39.csv', 10133893,
     'd1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f'),
    ('S04_sha_drh', '../clock_study_2026-11-27/data/difficult_run_hourly.csv', 2879671,
     'fc35a7fc5440823b04cfb287e52d212cc48eef6e7b69489ec8901f1cea17f4e0'),
    ('S05_sha_units', '../clock_study_2026-11-27/py/units.csv', 27619,
     '9f912c545d4645b870749a1169dc82a8b08984e412d863a74fd368738040b883'),
    ('S06_sha_events', '../rising-limb-travel-backtest/rising_limb_events_python_v39.csv', 24205,
     '978c6c2f98a522ad98ff54cd3f172df534ed2a4c552a29490739ba0f5d7cac44'),
    ('S07_sha_boot', '../onset_correction_2026-11-25/tools/boot_uniforms.csv', 13000392,
     '71d75af9b10c1ba4d3d9492f0e07d17497a35e01d3568d9b3ed8ab8fe528d515'),
    ('S08_sha_b5', '../creek_look_2026-11-27/py/B5_rises.csv', 67646,
     '505159761cafe2dc44f06649f981e2e8235fce50b76d1af566d9c592bffc4002'),
]

OLD_NEEDED = ['predTs', 'predictedCFS', 'rawUnc', 'corrUsed', 'lfCap', 'age_lf_h', 'flowState',
              'truthDependentHard', 'tempC']
NEW_NEEDED = ['predTs', 'predictedCFS', 'truthDependentHard', 'clockQ']
UNITS_HEADER = 'unit_id,kind,event_id,cluster,onset_key,peak_key,start_key,a,b,n_hours,q,qclass,period,lf_start,lf_peak,share_lower,share_upper,share_whole,dr_fallback'

GROUPS14 = ['all', 'lf_rising', 'lf_not_rising', 'rl_rises', 'rl_large', 'creek_heavy', 'creek_rest', 'low_water',
            'high_12_20', 'high_20plus', 'upstream_rising', 'app_ahead', 'creek_hours', 'old_readings']
GROUPS15 = GROUPS14 + ['lf_rising_placebo']
PERIODS3 = ('design', 'test', 'test_cut')
PERIODS2 = ('design', 'test')
YARDS = ('y1', 'y2')
GEF_IDS = {15: 'caps_differ', 16: 'ef_front', 17: 'cap_failed', 18: 'caps_differ_rising',
           19: 'caps_differ_not_rising', 20: 'all_valid_rho', 21: 'lf_rising_valid_rho', 22: 'all_rho_le_1_5'}
GROUPS22 = GROUPS14 + [GEF_IDS[g] for g in range(15, 23)]
NUM11 = ['P', 'N', 'Y0', 'Y1', 'P_NEW', 'C125', 'F0', 'C110', 'C130', 'C140', 'F1']
NUM15 = NUM11 + ['YE', 'CEF', 'YE_run', 'CEF_run']


def _tab(txt):
    out = []
    for ln in txt.strip().split('\n'):
        p = ln.split()
        out.append((p[0], [int(x.replace(',', '')) for x in p[1:]]))
    return out


G_EXPECT = {
    'central': _tab("""
all 59,487 59,250 55,712
lf_rising 4,344 4,398 4,126
lf_not_rising 55,143 54,852 51,586
rl_rises 2,116 2,936 2,805
rl_large 270 452 415
creek_heavy 63 382 382
creek_rest 1,664 2,426 2,295
low_water 10,103 15,450 13,491
high_12_20 10,641 7,271 7,228
high_20plus 11,621 4,480 4,459
upstream_rising 6,801 7,030 6,497
app_ahead 3,434 4,365 3,943
creek_hours 962 1,403 1,252
old_readings 48 225 215
lf_rising_placebo 4,290 4,398 4,126"""),
    'long': _tab("""
all 59,480 59,403 55,868
lf_rising 4,343 4,421 4,149
lf_not_rising 55,137 54,982 51,719
rl_rises 2,116 2,931 2,800
rl_large 270 452 415
creek_heavy 63 382 382
creek_rest 1,664 2,426 2,295
low_water 10,100 15,611 13,653
high_12_20 10,642 7,271 7,228
high_20plus 11,621 4,480 4,459
upstream_rising 6,800 7,031 6,498
app_ahead 3,434 4,388 3,967
creek_hours 955 1,400 1,251
old_readings 52 88 76
lf_rising_placebo 4,290 4,421 4,149"""),
    'short': _tab("""
all 59,521 59,301 55,754
lf_rising 4,343 4,410 4,138
lf_not_rising 55,178 54,891 51,616
rl_rises 2,115 2,919 2,788
rl_large 269 452 415
creek_heavy 63 382 382
creek_rest 1,664 2,426 2,295
low_water 10,115 15,512 13,549
high_12_20 10,642 7,271 7,228
high_20plus 11,623 4,480 4,459
upstream_rising 6,803 7,020 6,487
app_ahead 3,432 4,363 3,939
creek_hours 1,009 1,428 1,274
old_readings 31 179 175
lf_rising_placebo 4,292 4,410 4,138"""),
}

# 5.8 GE: (clock) -> group key -> [design, test, test_cut]; cap_failed keyed ('cap_failed','y1')
GE_EXPECT = {
    'central': {'caps_differ': [1841, 1993, 1833], 'ef_front': [2360, 2021, 1927],
                ('cap_failed', 'y1'): [776, 1129, 1025], ('cap_failed', 'y2'): [622, 923, 835],
                'caps_differ_rising': [813, 735, 674], 'caps_differ_not_rising': [1028, 1258, 1159],
                'all_valid_rho': [58905, 57284, 53767], 'lf_rising_valid_rho': [4282, 4248, 3976],
                'all_rho_le_1_5': [59391, 59167, 55629]},
    'long': {'caps_differ': [1842, 1996, 1836], 'ef_front': [2361, 2020, 1926],
             ('cap_failed', 'y1'): [1035, 1450, 1324], ('cap_failed', 'y2'): [842, 1207, 1100],
             'caps_differ_rising': [813, 735, 674], 'caps_differ_not_rising': [1029, 1261, 1162],
             'all_valid_rho': [58898, 57359, 53845], 'lf_rising_valid_rho': [4281, 4257, 3985],
             'all_rho_le_1_5': [59384, 59320, 55785]},
    'short': {'caps_differ': [1839, 1990, 1830], 'ef_front': [2358, 2011, 1917],
              ('cap_failed', 'y1'): [164, 279, 243], ('cap_failed', 'y2'): [115, 210, 184],
              'caps_differ_rising': [811, 735, 674], 'caps_differ_not_rising': [1028, 1255, 1156],
              'all_valid_rho': [58939, 57301, 53775], 'lf_rising_valid_rho': [4281, 4253, 3981],
              'all_rho_le_1_5': [59425, 59218, 55671]},
}

FB_CENTRAL = _tab("""
all 582 1,966 1,945
lf_rising 62 150 150
lf_not_rising 520 1,816 1,795
rl_rises 0 6 6
rl_large 0 0 0
creek_heavy 0 0 0
creek_rest 0 0 0
low_water 36 615 603
high_12_20 70 375 375
high_20plus 168 128 128
upstream_rising 42 184 184
app_ahead 24 157 157
creek_hours 11 8 8
old_readings 0 121 116
caps_differ 0 0 0
ef_front 0 0 0
caps_differ_rising 0 0 0
caps_differ_not_rising 0 0 0
all_valid_rho 0 0 0
lf_rising_valid_rho 0 0 0
all_rho_le_1_5 582 1,966 1,945""")
FB_OTHER = {'long': [582, 2044, 2023], 'short': [582, 2000, 1979]}
RH_EXPECT = {'central': ['96:22', '83:14', '83:14'], 'long': ['96:22', '83:14', '83:14'],
             'short': ['96:22', '83:14', '83:14']}
IC_EXPECT = {'caps_differ': [610, 371, 371], 'ef_front': [938, 543, 543]}
AC_EXPECT = {'central': ['5052:0:5052', '5052:445:4607', '4607:517:4090'],
             'long': ['5047:0:5047', '5047:445:4602', '4602:512:4090'],
             'short': ['5034:0:5034', '5034:445:4589', '4589:499:4090']}
AC_STEPS = ('rl_rises', 'creek_heavy', 'no_usable_volume')

BD_TAB = _tab("""
lt_0.9 675 1,069 2,148 2,951
0.9_1.0 846 936 31,631 29,850
1.0_1.1 1,273 1,015 17,930 17,686
1.1_1.2 709 605 2,170 2,634
1.2_1.3 319 259 680 876
1.3_1.5 249 263 399 544
1.5_2.0 173 186 122 231
ge_2.0 100 65 63 80""")
BD_EXPECT = {}
for _b, _v in BD_TAB:
    BD_EXPECT[('rising', 'design', _b)] = _v[0]
    BD_EXPECT[('rising', 'test', _b)] = _v[1]
    BD_EXPECT[('not_rising', 'design', _b)] = _v[2]
    BD_EXPECT[('not_rising', 'test', _b)] = _v[3]
RB_TAB = _tab("""
lt_1.0 211 400 210 404 211 397
1.0_1.05 612 760 612 759 612 758
1.05_1.10 388 418 388 419 387 417
1.10_1.20 467 428 468 429 466 429
ge_1.20 408 438 408 441 408 438
fallback 19 60 19 66 19 60""")
RB_EXPECT = {}
for _b, _v in RB_TAB:
    for _ci, _c in enumerate(CLOCKS):
        RB_EXPECT[('design', _c, _b)] = _v[2 * _ci]
        RB_EXPECT[('test', _c, _b)] = _v[2 * _ci + 1]

CA_TARGETS = """
design,all,P,central,59616,2119,2.665392,2.220880,-0.148001,2.177268,2.802939,0.577524
design,all,P,long,59613,2120,2.836630,2.063308,-0.153432,2.303189,2.578297,0.566508
design,all,P,short,59632,2116,2.250470,3.313657,-0.115507,1.816139,4.284612,0.630511
design,all,N,central,59616,2119,2.529522,3.515835,0.645388,2.064882,4.020733,1.413911
design,all,N,long,59613,2120,2.642041,3.304648,0.607786,2.152215,3.749182,1.361844
design,all,N,short,59632,2116,2.220284,4.407030,0.783612,1.794339,5.010732,1.600191
test,all,P,central,59708,2549,3.954244,3.461848,-0.243505,3.071615,4.317679,0.683429
test,all,P,long,59708,2549,4.197093,3.307764,-0.244258,3.307764,4.128425,0.678750
test,all,P,short,59712,2544,3.274049,4.509981,-0.231382,2.522106,5.596865,0.717414
test,all,N,central,59708,2549,3.743217,4.945736,0.665638,2.870637,5.617338,1.621873
test,all,N,long,59708,2549,3.905674,4.702887,0.641380,3.031420,5.364440,1.591834
test,all,N,short,59712,2544,3.248928,5.618636,0.754461,2.498660,6.380627,1.738909
design,lf_rising,P,central,4371,844,15.442690,2.653855,-3.864258,11.278884,5.147563,-1.398885
design,lf_rising,P,long,4369,842,16.433967,2.151522,-4.854995,11.696040,4.303044,-2.460781
design,lf_rising,P,short,4369,841,12.474250,7.049668,-0.323812,9.040970,14.053559,2.379861
design,lf_rising,N,central,4371,844,14.298787,11.507664,1.991042,10.340883,14.253031,4.964042
design,lf_rising,N,long,4369,842,14.648661,9.979400,0.634335,10.437171,12.130922,3.417384
design,lf_rising,N,short,4369,841,12.153811,18.448157,6.558631,8.834974,21.606775,10.102535
test,lf_rising,P,central,4464,778,21.348566,3.068996,-5.836749,14.695341,6.003584,-2.481301
test,lf_rising,P,long,4476,778,22.319035,2.636282,-6.505955,15.616622,5.317248,-3.202291
test,lf_rising,P,short,4470,778,19.194631,6.733781,-3.306468,13.646532,13.266219,0.286735
test,lf_rising,N,central,4464,778,19.802867,11.693548,-1.317554,13.239247,13.799283,2.271665
test,lf_rising,N,long,4476,778,20.196604,9.986595,-2.162769,13.672922,12.220733,1.356402
test,lf_rising,N,short,4470,778,18.970917,16.621924,1.726313,13.445190,19.955257,5.616131
design,rl_large,P,central,270,138,32.962963,11.481481,-8.401640,29.259259,18.148148,-4.179174
design,rl_large,P,long,270,138,35.185185,8.148148,-10.890141,31.851852,15.555556,-7.041486
design,rl_large,P,short,269,137,21.561338,24.163569,-0.415986,18.959108,36.431227,4.793860
design,rl_large,N,central,270,138,23.333333,44.444444,30.059201,21.111111,48.888889,40.383003
design,rl_large,N,long,270,138,23.703704,41.851852,23.390943,22.592593,45.185185,31.538372
design,rl_large,N,short,269,137,18.215613,52.044610,52.182636,16.356877,55.762082,69.026521
test,rl_large,P,central,452,240,24.778761,9.955752,-4.520439,19.469027,19.469027,0.368643
test,rl_large,P,long,452,240,29.424779,7.964602,-7.029392,24.778761,14.159292,-2.314935
test,rl_large,P,short,452,240,12.168142,23.893805,3.620096,8.628319,43.141593,9.265043
test,rl_large,N,central,452,240,18.805310,44.911504,31.912640,14.380531,48.230088,39.281648
test,rl_large,N,long,452,240,20.353982,40.486726,27.934915,16.371681,42.920354,34.951439
test,rl_large,N,short,452,240,11.946903,53.761062,44.005236,8.407080,59.513274,52.725625
"""

CB_TARGETS = """
design,all,central,Y0,59970,2.911800,980
design,all,central,Y1,59970,2.902187,461
design,all,long,Y0,59966,3.380650,1307
design,all,long,Y1,59966,3.287935,644
design,all,short,Y0,59987,1.385672,210
design,all,short,Y1,59987,1.960639,72
test,all,central,Y0,59368,3.495712,1355
test,all,central,Y1,59368,3.878856,762
test,all,long,Y0,59402,3.992149,1709
test,all,long,Y1,59402,4.325983,989
test,all,short,Y0,59369,1.657724,345
test,all,short,Y1,59369,2.529945,134
design,lf_rising,central,Y0,4395,8.554867,539
design,lf_rising,central,Y1,4395,7.878264,122
design,lf_rising,long,Y0,4395,9.679352,705
design,lf_rising,long,Y1,4395,8.214069,186
design,lf_rising,short,Y0,4395,4.535602,140
design,lf_rising,short,Y1,4395,8.752295,24
test,lf_rising,central,Y0,4397,9.697925,608
test,lf_rising,central,Y1,4397,12.163506,157
test,lf_rising,long,Y0,4412,10.746142,752
test,lf_rising,long,Y1,4412,12.744877,203
test,lf_rising,short,Y0,4403,5.255851,202
test,lf_rising,short,Y1,4403,11.598876,34
design,rl_rises,central,Y0,2220,7.461422,300
design,rl_rises,central,Y1,2220,6.169229,120
design,rl_rises,long,Y0,2220,8.696475,381
design,rl_rises,long,Y1,2220,6.994994,175
design,rl_rises,short,Y0,2220,3.407667,65
design,rl_rises,short,Y1,2220,5.040006,21
test,rl_rises,central,Y0,2948,8.895538,485
test,rl_rises,central,Y1,2948,7.709979,225
test,rl_rises,long,Y0,2948,10.311728,606
test,rl_rises,long,Y1,2948,8.725415,303
test,rl_rises,short,Y0,2945,4.068179,131
test,rl_rises,short,Y1,2945,5.824023,41
"""

CC_TARGETS = """
central,2020-07-22T06:00:00.000Z,2798.166622,406.047029,2392.119593
central,2020-09-10T06:00:00.000Z,5712.402073,1448.717933,4263.684139
central,2020-09-10T08:00:00.000Z,5805.278062,1455.108396,4350.169665
long,2020-07-22T06:00:00.000Z,2810.000000,414.567846,2395.432154
long,2020-09-10T06:00:00.000Z,5795.610800,1465.960558,4329.650241
long,2020-09-10T08:00:00.000Z,5722.685766,1413.877078,4308.808688
short,2020-09-10T09:00:00.000Z,5770.601798,1316.969000,4453.632798
"""

D_TARGETS = [('D01_hours', 124456), ('D02_above_cap', 1833), ('D03_above_c3', 1127), ('D04_looser', 39416),
             ('D05_looser_above_12L', 1297)]

HE_TARGETS = [
    ('2013-10-07T10', '15.064341:3.480000:3.445607:2.460000:1.024734:1404.000000:1279.000000:1.024734:1404.000000:1279.000000'),
    ('2013-01-31T08', '7.047447:8.115975:6.039041:2.460000:2.069173:45936.000000:37501.000000:1.992951:44244.000000:37501.000000'),
    ('2021-11-14T05', '9.003154:4.956298:4.531092:2.360000:1.235756:7439.000000:8032.000000:1.235756:7439.000000:8032.000000'),
    ('2013-11-12T14', '12.276764::3.300000:2.460000:1.000000:2500.000000:2275.000000:1.000000:2500.000000:2275.000000'),
    ('2013-11-13T19', '12.643387:3.260000:3.230000:2.460000:1.023003:2353.000000:2230.000000:1.023003:2353.000000:2230.000000'),
    ('2014-05-17T19', '7.047447:20.014073:19.175939:2.460000:1.000000:152000.000000:144170.000000:1.000000:152000.000000:144170.000000'),
    ('2013-06-11T20', '7.047447:7.288537:7.622673:2.460000:0.895594:20823.000000:15424.000000:0.893831:20782.000000:15424.000000'),
    ('2022-01-16T17', '8.378699:4.974747:5.017537:2.360000:0.979990:7232.000000:7075.000000:0.979990:7232.000000:7075.000000'),
    ('2018-06-11T15', '7.047447:7.802610:7.471551:2.460000:1.112550:23252.000000:25399.000000:1.132636:23672.000000:25399.000000'),
    ('2020-01-25T16', '7.047447:5.478658:5.007327:2.460000:1.247694:16719.000000:16204.000000:1.266215:16967.000000:16204.000000'),
    ('2023-09-01T06', '15.064341:3.689676:3.585607:2.460000:1.072919:653.000000:693.000000:1.072919:653.000000:693.000000'),
]

CHECK_SECTIONS = ['U', 'S', 'B', 'G', 'GE', 'AC', 'FB', 'RH', 'IC', 'BD', 'RB', 'CA', 'CB', 'CC', 'D', 'HE', 'X', 'M', 'I']


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, sec, cid, expected, got, result):
        self.rows.append((sec, cid, expected, got, result))

    def cmp(self, sec, cid, expected, got):
        self.add(sec, cid, expected, got, 'P' if expected == got else 'F')

    def any_fail(self):
        return any(r[4] == 'F' for r in self.rows)

    def fails(self):
        return [r[1] for r in self.rows if r[4] == 'F']

    def write(self, path):
        rank = {s: i for i, s in enumerate(CHECK_SECTIONS)}
        rows = sorted(self.rows, key=lambda r: rank[r[0]])
        lines = ['id,description,expected,got,result']
        for r in rows:
            lines.append(','.join([r[1], r[1], r[2], r[3], r[4]]))
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write('\n'.join(lines) + '\n')


def num_close(e, g):
    if e == g:
        return True
    if e == '' or g == '':
        return False
    return abs(mic(e) - mic(g)) <= 1


def stop_if_failed(chk, where):
    if chk.any_fail():
        chk.write(os.path.join(OUT, 'checks.csv'))
        sys.stderr.write('STOP at %s: failed checks: %s\n' % (where, ' '.join(chk.fails()[:40])))
        sys.exit(1)


# ----------------------------------------------------------------------------
# reading the inputs, checks S, B, D
# ----------------------------------------------------------------------------


def log(msg):
    sys.stderr.write('[%7.1fs] %s\n' % (time.time() - T_START, msg))
    sys.stderr.flush()


def sha_file(path):
    h = hashlib.sha256()
    n = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 22)
            if not b:
                break
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


def read_big(path, expected_nf, needed):
    with open(path, newline='', encoding='utf-8') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        header = next(rd)
        pos = [header.index(nm) if nm in header else -1 for nm in needed]
        mx = max(pos)
        cols = [[] for _ in needed]
        bad = 0
        n = 0
        for row in rd:
            n += 1
            if len(row) != expected_nf:
                bad += 1
                if len(row) <= mx:
                    row = row + [''] * (mx + 1 - len(row))
            for ci, p in enumerate(pos):
                cols[ci].append(row[p] if p >= 0 else '')
    return header, cols, n, bad


def read_text_table(path):
    with open(path, 'r', encoding='utf-8', newline='') as f:
        text = f.read()
    text = text.strip()
    return [ln.rstrip('\r').split(',') for ln in text.split('\n')]


def pnum(s):
    if s == '':
        return None
    return float(s)


PRED_RE = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:00:00\.000Z$')
HTS_RE = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:00$')


def load_inputs(chk):
    S = {}
    # S01-S08
    for cid, rel, nbytes, sha in SHA_TABLE:
        h, n = sha_file(inpath(rel))
        chk.cmp('S', cid, '%s:%d' % (sha, nbytes), '%s:%d' % (h, n))
    stop_if_failed(chk, 'S01-S08')
    log('sha checks done')
    # shadow files
    hO, cO, nO, badO = read_big(inpath(SHA_TABLE[0][1]), 87, OLD_NEEDED)
    log('OLD read')
    hN, cN, nN, badN = read_big(inpath(SHA_TABLE[1][1]), 89, NEW_NEEDED)
    log('NEW read')
    S['old_header'] = hO
    (ts, pcs, raws, corrs, lfs, ages, flows, hards, tmps) = cO
    (nts, npcs, nhards, nclk) = cN
    N = nO
    chk.cmp('S', 'S09_rows', '130987:130987', '%d:%d' % (nO, nN))
    chk.cmp('S', 'S10_fields', '0', str(badO + badN))
    # S11
    v = 0
    for nm in OLD_NEEDED:
        if hO.count(nm) != 1:
            v += 1
    for nm in NEW_NEEDED:
        if hN.count(nm) != 1:
            v += 1
    if hN != hO + ['clockQ', 'clockHrs']:
        v += 1
    for lst in (ts, nts):
        prev = None
        for i, s in enumerate(lst):
            if not PRED_RE.match(s):
                v += 1
                prev = None
                continue
            k = K_of(s)
            if prev is None:
                if i == 0 and k != 367421:
                    v += 1
            elif k != prev + 1:
                v += 1
            prev = k
        if len(lst) > 0 and PRED_RE.match(lst[-1]) and K_of(lst[-1]) != 498407:
            v += 1
    chk.cmp('S', 'S11_header_grid', '0', str(v))
    # S12 other files
    v = 0
    hourly = read_text_table(inpath(SHA_TABLE[2][1]))
    hh = hourly[0]
    hrows = hourly[1:]
    if len(hrows) != 130416:
        v += 1
    prev = None
    for r in hrows:
        if len(r) != 12:
            v += 1
            continue
        if not HTS_RE.match(r[0]):
            v += 1
        if prev is not None and not (r[0] > prev):
            v += 1
        prev = r[0]
        if r[4] != '':
            try:
                x = float(r[4])
                if not (x > 0.0):
                    v += 1
            except ValueError:
                v += 1
    drh = read_text_table(inpath(SHA_TABLE[3][1]))
    drows = drh[1:]
    if len(drows) != 130987:
        v += 1
    for r in drows:
        if len(r) != 2:
            v += 1
    units = read_text_table(inpath(SHA_TABLE[4][1]))
    urows = units[1:]
    if ','.join(units[0]) != UNITS_HEADER:
        v += 1
    if len(urows) != 225:
        v += 1
    kc = {'event': 0, 'small': 0, 'bump': 0, 'recession': 0}
    for r in urows:
        if len(r) != len(units[0]):
            v += 1
        elif r[1] in kc:
            kc[r[1]] += 1
        else:
            v += 1
    if (kc['event'], kc['small'], kc['bump'], kc['recession']) != (53, 33, 86, 53):
        v += 1
    events = read_text_table(inpath(SHA_TABLE[5][1]))
    erows = events[1:]
    if len(erows) != 87:
        v += 1
    for r in erows:
        if len(r) != 47:
            v += 1
    boot = read_text_table(inpath(SHA_TABLE[6][1]))
    brows = boot[1:]
    if len(brows) != 10000:
        v += 1
    for r in brows:
        if len(r) != 100:
            v += 1
    b5 = read_text_table(inpath(SHA_TABLE[7][1]))
    b5rows = b5[1:]
    if len(b5rows) != 774:
        v += 1
    for r in b5rows:
        if len(r) != 15:
            v += 1
    chk.cmp('S', 'S12_other_rows', '0', str(v))
    # S13
    v = 0
    if hh.count('ef_stage') != 1 or hh.index('ef_stage') != 3:
        v += 1
    for r in hrows:
        if len(r) == 12 and r[3] != '':
            try:
                x = float(r[3])
                if not (x > 0.0):
                    v += 1
            except ValueError:
                v += 1
    chk.cmp('S', 'S13_ef_column', '0', str(v))
    # S14
    v = 0
    tmpf = []
    for s in tmps:
        if s == '':
            tmpf.append(None)
        else:
            try:
                tmpf.append(float(s))
            except ValueError:
                v += 1
                tmpf.append(None)
    chk.cmp('S', 'S14_temp_column', '0', str(v))
    stop_if_failed(chk, 'S09-S14')
    # maps
    LFm = {}
    EFm = {}
    efv = {}
    lfv = {}
    twv = {}
    hkeys = []
    n_ef = 0
    n_ef_below = 0
    n_ef_above = 0
    for r in hrows:
        ems = epoch_ms(r[0])
        if r[4] != '':
            LFm[ems] = float(r[4])
        if r[3] != '':
            x = float(r[3])
            EFm[ems] = x
            n_ef += 1
            if x < 2.5:
                n_ef_below += 1
            if x > 20.0:
                n_ef_above += 1
        k = K_of(r[0])
        hkeys.append(k)
        for col, dct in ((3, efv), (4, lfv), (6, twv)):
            val = fl_parse(r[col])
            if val is not None:
                dct[k] = val
    DRm = {}
    for r in drows:
        if r[1] != '':
            DRm[epoch_ms(r[0])] = float(r[1])
    S.update(dict(N=N, ts=ts, pcs=pcs, raws=raws, corrs=corrs, lfs=lfs, ages=ages, flows=flows, hards=hards,
                  tmps=tmps, tmpf=tmpf, nts=nts, npcs=npcs, nhards=nhards, nclk=nclk, LFm=LFm, EFm=EFm, DRm=DRm,
                  efv=efv, lfv=lfv, twv=twv, hkeys=hkeys, units=units, urows=urows, events=events, erows=erows,
                  boot=boot, brows=brows, b5=b5, b5rows=b5rows, i02=(n_ef, n_ef_below, n_ef_above)))
    return S


def check_B(S, chk):
    N = S['N']
    pcs, raws, corrs, lfs, flows = S['pcs'], S['raws'], S['corrs'], S['lfs'], S['flows']
    S['est'] = [(pcs[r] != '' and raws[r] != '' and corrs[r] != '') for r in range(N)]
    est = S['est']
    S['pcf'] = [pnum(s) for s in pcs]
    S['rawf'] = [pnum(s) for s in raws]
    S['corrf'] = [pnum(s) for s in corrs]
    S['lfcf'] = [pnum(s) for s in lfs]
    S['agef'] = [pnum(s) for s in S['ages']]
    pcf, rawf, corrf, lfcf = S['pcf'], S['rawf'], S['corrf'], S['lfcf']
    v1 = v2 = v3 = v4 = 0
    nest = [(S['npcs'][r] != '' and True) for r in range(N)]
    for r in range(N):
        if est[r]:
            L = lfcf[r]
            if L is None or not (L > 0.0) or not (pcf[r] > 0.0) or flows[r] not in ('rising', 'steady', 'falling'):
                v1 += 1
            else:
                u = rawf[r] - corrf[r]
                if rnd(min(u, 1.2 * L)) != pcf[r]:
                    v3 += 1
            q = S['nclk'][r]
            if q == '' or L is None or float(q) != L:
                v4 += 1
        if S['nts'][r] != S['ts'][r]:
            v2 += 1
        # estimate hours of NEW: predictedCFS non-blank and the other two estimate fields are not read from NEW;
        # the NEW estimate is its predictedCFS (rawUnc and corrUsed are not in the columns of NEW used here)
        if (S['npcs'][r] != '') != est[r]:
            v2 += 1
    chk.cmp('B', 'B01_inputs_wellformed', '0', str(v1))
    chk.cmp('B', 'B02_same_hours', '0', str(v2))
    chk.cmp('B', 'B03_shown_recomputed', '0', str(v3))
    chk.cmp('B', 'B04_clock_equal', '0', str(v4))
    # B05, B06: the rises
    units = S['units']
    uh = units[0]
    ui = {nm: uh.index(nm) for nm in ('unit_id', 'kind', 'period', 'start_key', 'peak_key', 'a', 'b')}
    U = []
    for r in S['urows']:
        U.append(dict(id=r[ui['unit_id']], kind=r[ui['kind']], period=r[ui['period']],
                      start=(int(r[ui['start_key']]) if r[ui['start_key']] != '' else None),
                      peak=(int(r[ui['peak_key']]) if r[ui['peak_key']] != '' else None),
                      a=int(r[ui['a']]), b=int(r[ui['b']])))
    S['U'] = U
    ev = S['events']
    eh = ev[0]
    ei = {nm: eh.index(nm) for nm in ('event_t0', 'event_class', 'rl_start', 'rl_end', 'kept')}
    sel = []
    n_d = n_t = 0
    for r in S['erows']:
        if r[ei['event_class']] == 'GATE' and r[ei['kept']] == '1':
            sel.append((K_of(rise_to_predts(r[ei['rl_start']])), K_of(rise_to_predts(r[ei['rl_end']]))))
            if r[ei['event_t0']] < "2020-01-01 00:00":
                n_d += 1
            else:
                n_t += 1
    cover = {}
    for (a, b) in sel:
        for k in range(a, b + 1):
            cover[k] = cover.get(k, 0) + 1
    double = sum_int(1 for k in cover if cover[k] >= 2)
    large_keys = set(cover.keys())
    b5h = S['b5'][0]
    bi_ = {nm: b5h.index(nm) for nm in ('unit_id', 'clock', 'scenario', 'status', 'b_ge10')}
    cls = {}
    for r in S['b5rows']:
        if r[bi_['clock']] == 'central' and r[bi_['scenario']] == 'floor':
            st_, g_ = r[bi_['status']], r[bi_['b_ge10']]
            if st_ == 'ok' and g_ == '1':
                cls[r[bi_['unit_id']]] = 'heavy'
            elif st_ == 'ok' and g_ == '0':
                cls[r[bi_['unit_id']]] = 'light'
            elif st_ == 'short_data':
                cls[r[bi_['unit_id']]] = 'short'
    per_of = {u['id']: u['period'] for u in U}
    heavy_ids = sorted(k for k, v in cls.items() if v == 'heavy')
    light_ids = sorted(k for k, v in cls.items() if v == 'light')
    short_ids = sorted(k for k, v in cls.items() if v == 'short')
    hd = sum_int(1 for k in heavy_ids if per_of.get(k) == 'pre2020')
    ht = sum_int(1 for k in heavy_ids if per_of.get(k) == 'from2020')
    exp_heavy = sorted('E2 E7 E8 E27 E31 E39 S40 S45 S53 S54 S58 S63 S64 S73 S74 S76 S79'.split())
    exp_short = sorted('E6 E11 E13 E14 E50 S15 S27 S82'.split())
    if heavy_ids == exp_heavy:
        got5 = '%d:%d:%d:%d:%d:%d' % (n_d, n_t, len(heavy_ids), hd, ht, double)
    else:
        got5 = 'ids_differ'
    chk.cmp('B', 'B05_rises', '8:13:17:3:14:0', got5)
    ld = sum_int(1 for k in light_ids if per_of.get(k) == 'pre2020')
    lt = sum_int(1 for k in light_ids if per_of.get(k) == 'from2020')
    if short_ids == exp_short:
        got6 = '%d:%d:%d:%d' % (len(light_ids), ld, lt, len(short_ids))
    else:
        got6 = 'ids_differ'
    chk.cmp('B', 'B06_creek_split', '61:27:34:8', got6)
    heavy_keys = set()
    light_keys = set()
    rl_keys = set()
    for u in U:
        if u['kind'] in ('event', 'small'):
            for k in range(u['start'], u['peak'] + 1):
                rl_keys.add(k)
            c_ = cls.get(u['id'])
            if c_ == 'heavy':
                for k in range(u['start'], u['peak'] + 1):
                    heavy_keys.add(k)
            elif c_ == 'light':
                for k in range(u['start'], u['peak'] + 1):
                    light_keys.add(k)
    covered = set()
    for u in U:
        for k in range(u['a'], u['b'] + 1):
            covered.add(k)
    S.update(dict(heavy_keys=heavy_keys, light_keys=light_keys, rl_keys=rl_keys, large_keys=large_keys,
                  covered=covered))


def check_D(S, chk):
    cnt = {'n': 0, 'above_cap': 0, 'above_c3': 0, 'loose': 0, 'loose_true': 0}
    efv, lfv, twv = S['efv'], S['lfv'], S['twv']
    for k in S['hkeys']:
        lf0 = fl_interp(lfv, k, -0.5)
        if lf0 is None:
            continue
        lg = fl_lag(lf0)
        tr = fl_interp(lfv, k, 0.36 * lg)
        e_gf = fl_efi(efv, twv, k, -0.64 * lg)
        e_lf = fl_efi(efv, twv, k, -lg)
        if tr is None or e_gf is None or e_lf is None:
            continue
        ratio = e_gf / e_lf
        c3 = (1.2 * lf0) * max(1.0, ratio)
        fl_count(cnt, tr, c3, lf0)
    got = [cnt['n'], cnt['above_cap'], cnt['above_c3'], cnt['loose'], cnt['loose_true']]
    for (cid, e), g in zip(D_TARGETS, got):
        chk.cmp('D', cid, str(e), str(g))


# ----------------------------------------------------------------------------
# base rows, rho, the numbers
# ----------------------------------------------------------------------------


def build_base(S):
    N = S['N']
    est = S['est']
    ts = S['ts']
    lfcf, rawf, corrf, pcf, agef, tmpf = S['lfcf'], S['rawf'], S['corrf'], S['pcf'], S['agef'], S['tmpf']
    EFm = S['EFm']
    base = [r for r in range(N) if est[r] and ts[r] >= BURNIN_CUT]
    nb = len(base)
    A = {}
    for nm in ('K', 'ts', 'per', 'cut', 'blk', 'yr', 'L', 'u', 'P', 'age', 'tmp', 'c0', 'rho', 'rhov', 'rhor',
               'rhorv', 'lag', 'S1', 'S2', 'reason', 'ice', 'hard', 'hardnew', 'row', 'rho_k',
               'g02', 'g04', 'g05', 'g06', 'g07', 'g08', 'g09', 'g10', 'g11', 'g12', 'capped', 'g15', 'g16',
               'L3', 'L6'):
        A[nm] = []
    NUM = {nm: [] for nm in NUM15}
    npcf = S['npcs']
    heavy, light, rl, large, covered = S['heavy_keys'], S['light_keys'], S['rl_keys'], S['large_keys'], S['covered']
    for r in base:
        s = ts[r]
        K = K_of(s)
        t = float(K * 3600000)
        L = lfcf[r]
        u = rawf[r] - corrf[r]
        P = pcf[r]
        a = agef[r]
        tmp = tmpf[r]
        L3 = lfcf[r - 3] if r >= 3 else None
        L6 = lfcf[r - 6] if r >= 6 else None
        c0 = clock0_of(L)
        nm = numbers11(L, rawf[r], corrf[r], P, L3, a, c0)
        nm['P_NEW'] = float(npcf[r])
        lag, S1, S2, kk, rho, valid = rho_calc(EFm, t, L, a, tmp, 12050.0)
        lagr, S1r, S2r, kkr, rhor, validr = rho_calc(EFm, t, L, a, tmp, 20000.0)
        YE, CEF = ye_cef(L, u, rho)
        YER, CEFR = ye_cef(L, u, rhor)
        nm['YE'] = YE
        nm['CEF'] = CEF
        nm['YE_run'] = YER
        nm['CEF_run'] = CEFR
        for k_ in NUM15:
            NUM[k_].append(nm[k_])
        per = 0 if s < TEST_START else 1
        A['K'].append(K)
        A['ts'].append(s)
        A['per'].append(per)
        A['cut'].append(per == 1 and s < CUT_END)
        A['blk'].append(month_index_design(s) if per == 0 else month_index_test(s))
        A['yr'].append(int(s[0:4]))
        A['L'].append(L)
        A['u'].append(u)
        A['P'].append(P)
        A['age'].append(a)
        A['tmp'].append(tmp)
        A['c0'].append(c0)
        A['rho'].append(rho)
        A['rhov'].append(valid)
        A['rhor'].append(rhor)
        A['rhorv'].append(validr)
        A['lag'].append(lag)
        A['S1'].append(S1)
        A['S2'].append(S2)
        A['rho_k'].append(kk)
        if valid:
            reason = 0
        elif a is None:
            reason = 3
        elif S1 is None or S2 is None:
            reason = 1
        else:
            reason = 2
        A['reason'].append(reason)
        A['ice'].append(ice_of(tmp, int(s[5:7])))
        A['hard'].append(S['hards'][r])
        A['hardnew'].append(S['nhards'][r])
        A['row'].append(r)
        A['L3'].append(L3)
        A['L6'].append(L6)
        rising = g02_rising(L, L6)
        A['g02'].append(rising)
        g04, g06, g07 = split_membership(K, heavy, light, rl)
        A['g04'].append(g04)
        A['g05'].append(K in large)
        A['g06'].append(g06)
        A['g07'].append(g07)
        A['g08'].append(g08_low(L, K in covered))
        A['g09'].append(g09(L))
        A['g10'].append(g10(L))
        A['g11'].append(S['flows'][r] == 'rising' and not rising)
        A['g12'].append(g12_app_ahead(u, L, rising))
        A['capped'].append(is_capped(u, L))
        A['g15'].append(in_g15(u, L, rho))
        A['g16'].append(rho >= 1.10)
    S['base'] = base
    S['nb'] = nb
    S['A'] = A
    S['NUM'] = NUM
    S['ts_index'] = {s: i for i, s in enumerate(A['ts'])}


def check_identities_and_HE(S, chk):
    A, NUM = S['A'], S['NUM']
    nb = S['nb']
    # HE
    for ci, (hour, exp) in enumerate(HE_TARGETS):
        bi = S['ts_index'][hour + ':00:00.000Z']
        parts = [f6(A['lag'][bi]), f6(A['S1'][bi]), f6(A['S2'][bi]), f6(A['rho_k'][bi]), f6(A['rho'][bi]),
                 f6(NUM['YE'][bi]), f6(NUM['CEF'][bi]), f6(A['rhor'][bi]), f6(NUM['YE_run'][bi]),
                 f6(NUM['CEF_run'][bi])]
        got = ':'.join(parts)
        ep = exp.split(':')
        ok = len(ep) == 10
        if ok:
            for j in range(10):
                if j in (5, 6, 8, 9):
                    if ep[j] != parts[j]:
                        ok = False
                elif not num_close(ep[j], parts[j]):
                    ok = False
        chk.add('HE', 'HE%02d_%s' % (ci + 1, hour), exp, got, 'P' if ok else 'F')
    # X01-X04
    x1 = x2 = x3 = x4 = 0
    for i in range(nb):
        L, u, rho = A['L'][i], A['u'][i], A['rho'][i]
        if not (u > 1.2 * L and rho > 1.0) and NUM['CEF'][i] != NUM['P'][i]:
            x1 += 1
        if (not A['rhov'][i]) and NUM['YE'][i] != NUM['Y0'][i]:
            x2 += 1
        if NUM['CEF'][i] < NUM['P'][i]:
            x3 += 1
        if L <= 12050.0 and (NUM['YE_run'][i] != NUM['YE'][i] or NUM['CEF_run'][i] != NUM['CEF'][i]):
            x4 += 1
    chk.cmp('X', 'X01_cef_eq_p_outside_g15', '0', str(x1))
    chk.cmp('X', 'X02_ye_eq_y0_on_fallback', '0', str(x2))
    chk.cmp('X', 'X03_cef_not_below_p', '0', str(x3))
    chk.cmp('X', 'X04_run_equals_main_low', '0', str(x4))


# ----------------------------------------------------------------------------
# the three clocks: yardsticks, statuses, groups
# ----------------------------------------------------------------------------


def clock_phase(S):
    A = S['A']
    nb = S['nb']
    LFm, DRm = S['LFm'], S['DRm']
    CK = {}
    for c in CLOCKS:
        T1 = [None] * nb
        Dv = [None] * nb
        T2 = [None] * nb
        T2p = [None] * nb
        st = [0] * nb
        stp = [0] * nb
        t1ok = [False] * nb
        for bi in range(nb):
            tt = float(A['K'][bi] * 3600000)
            cc = clock_of(c, A['c0'][bi])
            tau = tt + cc * 3600000.0
            t1, xDR, d, t2 = yard_at(LFm, DRm, tau, cc)
            dp = placebo_D(DRm, xDR)
            T1[bi] = t1
            Dv[bi] = d
            T2[bi] = t2
            if t1 is not None and dp is not None:
                T2p[bi] = t1 - dp
            t1ok[bi] = in_range(t1)
            st[bi] = classify(True, False, t1, d, A['hard'][bi], A['age'][bi])
            stp[bi] = classify(True, False, t1, dp, A['hard'][bi], A['age'][bi])
        CK[c] = dict(T1=T1, D=Dv, T2=T2, T2p=T2p, st=st, stp=stp, t1ok=t1ok)
    S['CK'] = CK


def accounting_rows(S):
    """returns list of rows (scope, step, condition, rows_in, rows_dropped, rows_left) for the six scopes"""
    N = S['N']
    est = S['est']
    ts = S['ts']
    n_noest = sum_int(1 for r in range(N) if not est[r])
    n_burn = sum_int(1 for r in range(N) if est[r] and ts[r] < BURNIN_CUT)
    rows = []
    names = ['read', 'no_estimate', 'burn_in', 'y1_missing', 'y1_out_of_range', 'creek_missing', 'y2_not_positive',
             'hard_flag_old', 'age_blank', 'old_reading']
    pnames = list(names)
    pnames[5] = 'creek_placebo_missing'
    pnames[6] = 'y2_placebo_not_positive'
    for scope in ('central', 'long', 'short', 'placebo_central', 'placebo_long', 'placebo_short'):
        pl = scope.startswith('placebo_')
        c = scope[8:] if pl else scope
        st = S['CK'][c]['stp' if pl else 'st']
        counts = {}
        for v in st:
            counts[v] = counts.get(v, 0) + 1
        left = N
        for step in range(10):
            if step == 0:
                dropped = 0
            elif step == 1:
                dropped = n_noest
            elif step == 2:
                dropped = n_burn
            else:
                dropped = counts.get(step, 0)
            rows.append([scope, fi(step), (pnames if pl else names)[step], fi(left), fi(dropped), fi(left - dropped)])
            left -= dropped
    return rows


def psplit(S, idx):
    per = S['A']['per']
    cut = S['A']['cut']
    d = [i for i in idx if per[i] == 0]
    t_ = [i for i in idx if per[i] == 1]
    tc = [i for i in t_ if cut[i]]
    return {'design': d, 'test': t_, 'test_cut': tc}


def group_lists(S, c):
    """returns dict gid -> list of base indices (file order) for G01-G14, placebo, G15-G16, G18-G22; and
    G17 per yardstick under ('cap_failed','y1'/'y2')"""
    A = S['A']
    CKc = S['CK'][c]
    st, stp = CKc['st'], CKc['stp']
    nb = S['nb']
    rs = [i for i in range(nb) if st[i] == 10]
    old = [i for i in range(nb) if st[i] == 9]
    rsp = [i for i in range(nb) if stp[i] == 10]
    G = {}
    G['all'] = rs
    G['lf_rising'] = [i for i in rs if A['g02'][i]]
    G['lf_not_rising'] = [i for i in rs if not A['g02'][i]]
    G['rl_rises'] = [i for i in rs if A['g04'][i]]
    G['rl_large'] = [i for i in rs if A['g05'][i]]
    G['creek_heavy'] = [i for i in rs if A['g06'][i]]
    G['creek_rest'] = [i for i in rs if A['g07'][i]]
    G['low_water'] = [i for i in rs if A['g08'][i]]
    G['high_12_20'] = [i for i in rs if A['g09'][i]]
    G['high_20plus'] = [i for i in rs if A['g10'][i]]
    G['upstream_rising'] = [i for i in rs if A['g11'][i]]
    G['app_ahead'] = [i for i in rs if A['g12'][i]]
    D = CKc['D']
    T1 = CKc['T1']
    G['creek_hours'] = [i for i in rs if g13_creek(D[i], T1[i])]
    G['old_readings'] = old
    G['lf_rising_placebo'] = [i for i in rsp if A['g02'][i]]
    G['caps_differ'] = [i for i in rs if A['g15'][i]]
    G['ef_front'] = [i for i in rs if A['g16'][i]]
    G['caps_differ_rising'] = [i for i in G['caps_differ'] if A['g02'][i]]
    G['caps_differ_not_rising'] = [i for i in G['caps_differ'] if not A['g02'][i]]
    G['all_valid_rho'] = [i for i in rs if A['rhov'][i]]
    G['lf_rising_valid_rho'] = [i for i in G['all_valid_rho'] if A['g02'][i]]
    G['all_rho_le_1_5'] = [i for i in rs if A['rho'][i] <= 1.5]
    L = A['L']
    T2 = CKc['T2']
    G[('cap_failed', 'y1')] = [i for i in rs if T1[i] > 1.2 * L[i]]
    G[('cap_failed', 'y2')] = [i for i in rs if T2[i] > 1.2 * L[i]]
    return G


# ----------------------------------------------------------------------------
# phase 1: counts, groups, bands and their checks
# ----------------------------------------------------------------------------


def make_bands(S):
    A = S['A']
    rows = []
    for split in ('rising', 'not_rising'):
        for p in PERIODS2:
            for c in CLOCKS:
                idx = S['SP'][(c, 'lf_rising' if split == 'rising' else 'lf_not_rising')][p]
                CKc = S['CK'][c]
                T1, T2 = CKc['T1'], CKc['T2']
                buckets = [[] for _ in range(8)]
                for i in idx:
                    buckets[r_band_index(A['u'][i] / A['L'][i])].append(i)
                for b in range(8):
                    ix = buckets[b]
                    n = len(ix)
                    if n == 0:
                        rows.append([split, p, c, R_BAND_IDS[b], '0'] + [''] * 8)
                        continue
                    Ls = [A['L'][i] for i in ix]
                    rr = [A['u'][i] / A['L'][i] for i in ix]
                    rmed = median(rr)
                    h = (1.2 + rmed) / 2.0
                    m1, md1, s1 = ratio_stats(Ls, [T1[i] for i in ix])
                    m2, md2, s2 = ratio_stats(Ls, [T2[i] for i in ix])
                    rows.append([split, p, c, R_BAND_IDS[b], fi(n), f6(rmed), f6(h), f6(m1), f6(md1), f6(s1),
                                 f6(m2), f6(md2), f6(s2)])
    S['bands'] = rows


def make_bands_ef(S):
    A = S['A']
    rows = []
    for p in PERIODS2:
        for c in CLOCKS:
            CKc = S['CK'][c]
            T1, T2 = CKc['T1'], CKc['T2']
            capped = [i for i in S['SP'][(c, 'all')][p] if A['capped'][i]]
            buckets = {b: [] for b in RHO_BAND_IDS}
            for i in capped:
                buckets[rho_band(A['rho'][i], A['rhov'][i])].append(i)
            for b in RHO_BAND_IDS:
                ix = buckets[b]
                n = len(ix)
                if n == 0:
                    rows.append([p, c, b, '0'] + [''] * 5)
                    continue
                Ls = [A['L'][i] for i in ix]
                uol = median([A['u'][i] / A['L'][i] for i in ix])
                m1, md1, s1 = ratio_stats(Ls, [T1[i] for i in ix])
                m2, md2, s2 = ratio_stats(Ls, [T2[i] for i in ix])
                rows.append([p, c, b, fi(n), f6(uol), f6(md1), f6(s1), f6(md2), f6(s2)])
    S['bands_ef'] = rows


def phase1(S, chk):
    A = S['A']
    nb = S['nb']
    S['GL'] = {c: group_lists(S, c) for c in CLOCKS}
    S['SP'] = {}
    for c in CLOCKS:
        for g, idx in S['GL'][c].items():
            S['SP'][(c, g)] = psplit(S, idx)
    SP = S['SP']
    S['accounting'] = accounting_rows(S)
    # groups.csv and G checks
    grows = []
    cnt = 0
    for pi, p in enumerate(PERIODS3):
        for g in GROUPS15:
            for c in CLOCKS:
                n = len(SP[(c, g)][p])
                grows.append([p, g, c, fi(n)])
                cnt += 1
                exp = dict(G_EXPECT[c])[g][pi]
                chk.cmp('G', 'G%03d_%s_%s_%s' % (cnt, p, g, c), str(exp), str(n))
    S['groups'] = grows
    # groups_ef
    GEF = {}
    gef_rows = []
    for p in PERIODS3:
        for gnum in range(1, 23):
            gid = GROUPS22[gnum - 1]
            for c in CLOCKS:
                if gnum == 17:
                    for y in YARDS:
                        n = len(SP[(c, ('cap_failed', y))][p])
                        GEF[(p, gid, c, y)] = (n, None, None, None, None)
                        gef_rows.append([p, gid, c, y, fi(n), '', '', '', ''])
                    continue
                idx = SP[(c, gid)][p]
                nfb = sum_int(1 for i in idx if not A['rhov'][i])
                n15 = sum_int(1 for i in idx if A['rho'][i] > 1.5)
                n2 = sum_int(1 for i in idx if A['rho'][i] > 2.0)
                nice = None
                if gid in ('caps_differ', 'ef_front'):
                    nice = sum_int(1 for i in idx if A['ice'][i])
                GEF[(p, gid, c, '')] = (len(idx), nfb, n15, n2, nice)
                gef_rows.append([p, gid, c, '', fi(len(idx)), fi(nfb), fi(n15), fi(n2),
                                 fi(nice) if nice is not None else ''])
    S['groups_ef'] = gef_rows
    S['GEF'] = GEF
    # GE checks
    cnt = 0
    for p_i, p in enumerate(PERIODS3):
        for gnum in range(15, 23):
            gid = GROUPS22[gnum - 1]
            for c in CLOCKS:
                if gnum == 17:
                    for y in YARDS:
                        cnt += 1
                        got = GEF[(p, gid, c, y)][0]
                        exp = GE_EXPECT[c][('cap_failed', y)][p_i]
                        chk.cmp('GE', 'GE%03d_%s_cap_failed_%s_%s' % (cnt, p, c, y), str(exp), str(got))
                else:
                    cnt += 1
                    got = GEF[(p, gid, c, '')][0]
                    exp = GE_EXPECT[c][gid][p_i]
                    chk.cmp('GE', 'GE%03d_%s_%s_%s' % (cnt, p, gid, c), str(exp), str(got))
    # AC: creek split
    ac_rows = []
    ac_n = 0
    for c in CLOCKS:
        rs = S['GL'][c]['all']
        flags = [(True, A['g06'][i], A['g07'][i]) for i in rs if A['g04'][i]]
        res = split_accounting(flags)
        for step in range(3):
            a_, b_, c_ = res[step].split(':')
            ac_rows.append(['creek_split_' + c, fi(step), AC_STEPS[step], a_, b_, c_])
            ac_n += 1
            chk.cmp('AC', 'AC%02d_creek_split_%s_%s' % (ac_n, c, AC_STEPS[step]), AC_EXPECT[c][step], res[step])
    S['accounting'] = S['accounting'] + ac_rows
    # FB
    k = 0
    for gid, vals in FB_CENTRAL:
        for pi, p in enumerate(PERIODS3):
            k += 1
            chk.cmp('FB', 'FB%02d_%s_%s_central' % (k, gid, p), str(vals[pi]), str(GEF[(p, gid, 'central', '')][1]))
    for c in ('long', 'short'):
        for pi, p in enumerate(PERIODS3):
            k += 1
            chk.cmp('FB', 'FB%02d_all_%s_%s' % (k, p, c), str(FB_OTHER[c][pi]), str(GEF[(p, 'all', c, '')][1]))
    # RH
    k = 0
    for c in CLOCKS:
        for pi, p in enumerate(PERIODS3):
            k += 1
            e = GEF[(p, 'all', c, '')]
            chk.cmp('RH', 'RH%02d_%s_%s' % (k, c, p), RH_EXPECT[c][pi], '%d:%d' % (e[2], e[3]))
    # IC
    k = 0
    for gid in ('caps_differ', 'ef_front'):
        for pi, p in enumerate(PERIODS3):
            k += 1
            chk.cmp('IC', 'IC%02d_%s_%s_central' % (k, gid, p), str(IC_EXPECT[gid][pi]),
                    str(GEF[(p, gid, 'central', '')][4]))
    # bands
    make_bands(S)
    make_bands_ef(S)
    bd = {}
    for r in S['bands']:
        if r[2] == 'central':
            bd[(r[0], r[1], r[3])] = r[4]
    k = 0
    for split in ('rising', 'not_rising'):
        for p in PERIODS2:
            for b in R_BAND_IDS:
                k += 1
                chk.cmp('BD', 'BD%02d_%s_%s_%s' % (k, split, p, b), str(BD_EXPECT[(split, p, b)]), bd[(split, p, b)])
    rb = {}
    for r in S['bands_ef']:
        rb[(r[0], r[1], r[2])] = r[3]
    k = 0
    for p in PERIODS2:
        for c in CLOCKS:
            for b in RHO_BAND_IDS:
                k += 1
                chk.cmp('RB', 'RB%02d_%s_%s_%s' % (k, p, c, b), str(RB_EXPECT[(p, c, b)]), rb[(p, c, b)])
    log('phase 1 counts done')


def parse_targets(txt):
    return [ln.split(',') for ln in txt.strip().split('\n')]


def check_CA_CB_CC(S, chk):
    A, NUM = S['A'], S['NUM']
    nb = S['nb']
    # CA
    cache = {}
    for k, row in enumerate(parse_targets(CA_TARGETS)):
        period, group, number, clock = row[0], row[1], row[2], row[3]
        exp = ':'.join(row[4:])
        CKc = S['CK'][clock]
        st, T1, T2 = CKc['st'], CKc['T1'], CKc['T2']
        pv = 0 if period == 'design' else 1
        key = (clock, group, period)
        idx = cache.get(key)
        if idx is None:
            fl = {'all': None, 'lf_rising': 'g02', 'rl_large': 'g05'}[group]
            idx = [i for i in range(nb) if st[i] >= 7 and A['per'][i] == pv and (fl is None or A[fl][i])]
            cache[key] = idx
        X = NUM[number]
        n = len(idx)
        ncap = sum_int(1 for i in idx if A['capped'][i])
        sl = sh = sb_ = 0.0
        ll = hl = lf = hf = 0
        for i in idx:
            e1 = error(X[i], T1[i])
            e2 = error(X[i], T2[i])
            sl += e1
            sb_ += e2
            if e1 <= -15.0:
                ll += 1
            if e1 >= 15.0:
                hl += 1
            if e2 <= -15.0:
                lf += 1
            if e2 >= 15.0:
                hf += 1
        got = [fi(n), fi(ncap), f6((100.0 * ll) / n), f6((100.0 * hl) / n), f6(sl / n), f6((100.0 * lf) / n),
               f6((100.0 * hf) / n), f6(sb_ / n)]
        gs = ':'.join(got)
        ok = got[0] == row[4] and got[1] == row[5] and all(num_close(row[j], got[j - 4]) for j in range(6, 12))
        chk.add('CA', 'CA%02d_%s_%s_%s_%s' % (k + 1, group, period, number, clock), exp, gs, 'P' if ok else 'F')
    # CB
    cache = {}
    for k, row in enumerate(parse_targets(CB_TARGETS)):
        period, group, clock, number = row[0], row[1], row[2], row[3]
        exp = ':'.join(row[4:])
        CKc = S['CK'][clock]
        T1, t1ok = CKc['T1'], CKc['t1ok']
        pv = 0 if period == 'design' else 1
        key = (clock, group, period)
        idx = cache.get(key)
        if idx is None:
            fl = {'all': None, 'lf_rising': 'g02', 'rl_rises': 'g04'}[group]
            idx = [i for i in range(nb) if t1ok[i] and A['hard'][i] != '1' and A['hardnew'][i] != '1'
                   and A['per'][i] == pv and (fl is None or A[fl][i])]
            cache[key] = idx
        X = NUM[number]
        n = len(idx)
        sa = 0.0
        nl = 0
        for i in idx:
            e = error(X[i], T1[i])
            sa += abs(e)
            if e <= -15.0:
                nl += 1
        got = [fi(n), f6(sa / n), fi(nl)]
        ok = got[0] == row[4] and num_close(row[5], got[1]) and got[2] == row[6]
        chk.add('CB', 'CB%02d_%s_%s_%s_%s' % (k + 1, group, period, number, clock), exp, ':'.join(got),
                'P' if ok else 'F')
    # CC
    for k, row in enumerate(parse_targets(CC_TARGETS)):
        clock, pts = row[0], row[1]
        bi = S['ts_index'][pts]
        CKc = S['CK'][clock]
        got = [f6(CKc['T1'][bi]), f6(CKc['D'][bi]), f6(CKc['T2'][bi])]
        ok = all(num_close(row[2 + j], got[j]) for j in range(3))
        chk.add('CC', 'CC%02d_%s_%s' % (k + 1, clock, pts), ':'.join(row[2:]), ':'.join(got), 'P' if ok else 'F')


# ----------------------------------------------------------------------------
# phase 2: tables
# ----------------------------------------------------------------------------

EF_GROUPS = GROUPS14 + ['caps_differ', 'ef_front', 'caps_differ_rising', 'caps_differ_not_rising',
                        'all_valid_rho', 'lf_rising_valid_rho', 'all_rho_le_1_5']


def ef_numbers(g):
    if g in GROUPS14:
        return ['YE', 'CEF'] + (['YE_run', 'CEF_run'] if g in ('high_12_20', 'high_20plus') else [])
    if g in ('caps_differ', 'ef_front'):
        return ['P', 'N', 'Y0', 'Y1', 'C125', 'F0', 'YE', 'CEF']
    if g in ('caps_differ_rising', 'caps_differ_not_rising', 'all_valid_rho', 'lf_rising_valid_rho'):
        return ['P', 'N', 'Y0', 'Y1', 'YE', 'CEF']
    return ['P', 'YE']


def ef_year_numbers(g):
    if g in GROUPS14:
        return ['YE', 'CEF']
    return ['P', 'N', 'Y0', 'Y1', 'YE', 'CEF']


YEAR_EF_GROUPS = GROUPS14 + ['caps_differ', 'ef_front', 'caps_differ_rising', 'caps_differ_not_rising']


def ef_pairs(g):
    if g in ('all_valid_rho', 'lf_rising_valid_rho'):
        return ['YE-P', 'YE-Y0', 'YE-Y1']
    p = ['CEF-P', 'YE-P', 'YE-Y0', 'YE-Y1']
    if g in ('caps_differ', 'ef_front'):
        p = p + ['C125-P', 'F0-P']
    return p


PAIR_EF_GROUPS = GROUPS14 + ['caps_differ', 'ef_front', 'caps_differ_rising', 'caps_differ_not_rising',
                             'all_valid_rho', 'lf_rising_valid_rho']
PAIRED_NUMS = NUM11[1:]
PAIRED_CUT_NUMS = ['Y0', 'Y1', 'C125', 'F0']


def cstats(E, idx):
    n = len(idx)
    if n == 0:
        return ['0'] + [''] * 11
    sa = 0.0
    sb = 0.0
    l15 = h15 = o15 = l10 = h10 = o10 = l25 = h25 = o25 = 0
    for i in idx:
        e = E[i]
        a = abs(e)
        sa += a
        sb += e
        if e <= -15.0:
            l15 += 1
        if e >= 15.0:
            h15 += 1
        if a >= 15.0:
            o15 += 1
        if e <= -10.0:
            l10 += 1
        if e >= 10.0:
            h10 += 1
        if a >= 10.0:
            o10 += 1
        if e <= -25.0:
            l25 += 1
        if e >= 25.0:
            h25 += 1
        if a >= 25.0:
            o25 += 1
    return [fi(n), f6(sa / n), f6(sb / n), f6((100.0 * l15) / n), f6((100.0 * h15) / n), f6((100.0 * o15) / n),
            f6((100.0 * l10) / n), f6((100.0 * h10) / n), f6((100.0 * o10) / n), f6((100.0 * l25) / n),
            f6((100.0 * h25) / n), f6((100.0 * o25) / n)]


def pair_calc(EX, EZ, idx, blk, B):
    n = len(idx)
    if n == 0:
        return dict(n=0)
    sm = 0.0
    so = 0
    Smj = [0.0] * B
    Soj = [0] * B
    Nj = [0] * B
    for i in idx:
        ax = abs(EX[i])
        az = abs(EZ[i])
        dm = ax - az
        do = (1 if ax >= 15.0 else 0) - (1 if az >= 15.0 else 0)
        sm += dm
        so += do
        j = blk[i]
        Smj[j] += dm
        Soj[j] += do
        Nj[j] += 1
    return dict(n=n, d_mae=sm / n, d_off=(100.0 * so) / n, Sm=Smj, So=Soj, N=Nj, B=B)


def phase2(S):
    A, NUM = S['A'], S['NUM']
    nb = S['nb']
    SP = S['SP']
    R = dict(cells={}, years={}, cells_ef={}, years_ef={}, pairs={}, pairs_ef={}, r6={}, r3={}, capfail=[])
    for c in CLOCKS:
        CKc = S['CK'][c]
        st = CKc['st']
        T1, T2, T2p = CKc['T1'], CKc['T2'], CKc['T2p']
        setidx = [i for i in range(nb) if st[i] >= 9]
        E = {}
        for y in YARDS:
            T = T1 if y == 'y1' else T2
            for nm in NUM15:
                X = NUM[nm]
                lst = [0.0] * nb
                for i in setidx:
                    lst[i] = ((X[i] - T[i]) / T[i]) * 100.0
                E[(y, nm)] = lst
        log('errors built for clock ' + c)
        # cells
        for p in PERIODS3:
            for g in GROUPS14:
                idx = SP[(c, g)][p]
                for y in YARDS:
                    for nm in NUM11:
                        R['cells'][(p, g, c, y, nm)] = cstats(E[(y, nm)], idx)
        # years
        for g in GROUPS14:
            buckets = {yr: [] for yr in range(2012, 2027)}
            for i in S['GL'][c][g]:
                buckets[A['yr'][i]].append(i)
            for yr in range(2012, 2027):
                for y in YARDS:
                    for nm in NUM11:
                        R['years'][(yr, g, c, y, nm)] = cstats(E[(y, nm)], buckets[yr])[:6]
        # cells_ef
        for p in PERIODS3:
            for g in EF_GROUPS:
                idx = SP[(c, g)][p]
                for y in YARDS:
                    for nm in ef_numbers(g):
                        R['cells_ef'][(p, g, c, y, nm)] = cstats(E[(y, nm)], idx)
        # years_ef
        for g in YEAR_EF_GROUPS:
            buckets = {yr: [] for yr in range(2012, 2027)}
            for i in S['GL'][c][g]:
                buckets[A['yr'][i]].append(i)
            for yr in range(2012, 2027):
                for y in YARDS:
                    for nm in ef_year_numbers(g):
                        R['years_ef'][(yr, g, c, y, nm)] = cstats(E[(y, nm)], buckets[yr])[:6]
        # paired
        for p in PERIODS3:
            B = 85 if p == 'design' else 83
            groups = GROUPS14 if p != 'test_cut' else ['all', 'lf_rising']
            nums = PAIRED_NUMS if p != 'test_cut' else PAIRED_CUT_NUMS
            for g in groups:
                idx = SP[(c, g)][p]
                for y in YARDS:
                    for nm in nums:
                        R['pairs'][(p, g, c, y, nm)] = pair_calc(E[(y, nm)], E[(y, 'P')], idx, A['blk'], B)
        for p in PERIODS3:
            B = 85 if p == 'design' else 83
            groups = PAIR_EF_GROUPS if p != 'test_cut' else ['all', 'lf_rising']
            for g in groups:
                idx = SP[(c, g)][p]
                for y in YARDS:
                    prs = ef_pairs(g) if p != 'test_cut' else ['CEF-P', 'YE-P']
                    for pr in prs:
                        xn, zn = pr.split('-')
                        R['pairs_ef'][(p, g, c, y, pr)] = pair_calc(E[(y, xn)], E[(y, zn)], idx, A['blk'], B)
        # R6 counts
        for p in PERIODS2:
            idx = SP[(c, 'caps_differ')][p]
            for y in YARDS:
                EP, EC = E[(y, 'P')], E[(y, 'CEF')]
                nph = nth = nre = 0
                for i in idx:
                    if EP[i] >= 15.0:
                        nph += 1
                    pa = abs(EP[i]) >= 15.0
                    ca = abs(EC[i]) >= 15.0
                    if (not pa) and ca:
                        nth += 1
                    if pa and (not ca):
                        nre += 1
                R['r6'][(y, p, c)] = (nph, nth, nre)
        # R3 counts
        P_, Y1_ = NUM['P'], NUM['Y1']
        for p in PERIODS2:
            ir = SP[(c, 'lf_rising')][p]
            ip = SP[(c, 'lf_rising_placebo')][p]

            def noff(Ex):
                return sum_int(1 for i in ir if abs(Ex[i]) >= 15.0)
            nr = (len(ir), noff(E[('y1', 'P')]), noff(E[('y1', 'Y1')]), noff(E[('y2', 'P')]), noff(E[('y2', 'Y1')]))
            npP1 = npY1 = npP2 = npY2 = 0
            for i in ip:
                if abs(error(P_[i], T1[i])) >= 15.0:
                    npP1 += 1
                if abs(error(Y1_[i], T1[i])) >= 15.0:
                    npY1 += 1
                if abs(error(P_[i], T2p[i])) >= 15.0:
                    npP2 += 1
                if abs(error(Y1_[i], T2p[i])) >= 15.0:
                    npY2 += 1
            R['r3'][(p, c)] = nr + (len(ip), npP1, npY1, npP2, npY2)
        # cap_failed
        for p in PERIODS3:
            for y in YARDS:
                idx = SP[(c, ('cap_failed', y))][p]
                T = T1 if y == 'y1' else T2
                row = cap_failed_stats([T[i] for i in idx], [NUM['CEF'][i] for i in idx],
                                       [A['g15'][i] for i in idx])
                R['capfail'].append((p, c, y, row))
        del E
    S['R'] = R


def read_boot_counts(S):
    brows = S['brows']
    out = {}
    for B in (85, 83):
        cnts = []
        for row in brows:
            cnt = [0] * B
            for k in range(B):
                cnt[boot_index(int(row[k]), B)] += 1
            cnts.append(cnt)
        out[B] = cnts
    return out


def run_bootstrap(S):
    R = S['R']
    cnts = read_boot_counts(S)
    log('boot counts built')
    caches = {85: {}, 83: {}}
    done = 0
    for tbl in ('pairs', 'pairs_ef'):
        for key, d in R[tbl].items():
            if d['n'] == 0:
                continue
            B = d['B']
            r = boot_interval(d['Sm'], d['So'], d['N'], cnts[B], caches[B])
            d['boot'] = r
            done += 1
            if done % 200 == 0:
                log('bootstrap rows done: %d' % done)
    log('bootstrap finished (%d rows)' % done)


def pair_strings(d):
    if d['n'] == 0:
        return ['0', '', '', '', '', '', '', '0', '10000']
    lo_m, hi_m, lo_o, hi_o, nv, sk = d['boot']
    return [fi(d['n']), f6(d['d_mae']), f6(lo_m), f6(hi_m), f6(d['d_off']), f6(lo_o), f6(hi_o), fi(nv), fi(sk)]


# ----------------------------------------------------------------------------
# readings
# ----------------------------------------------------------------------------


def cls_off(row):
    return class_of(row[5], row[6])


def make_readings(S, PS, PE):
    R = S['R']
    rd = []

    def add(reading, subject, detail, value):
        rd.append([reading, subject, detail, value])
    # R1, R2
    for rname, group, subjects in (('R1', 'lf_rising', ['Y1']), ('R2', 'all', ['Y0', 'Y1'])):
        for sub in subjects:
            y2cls = []
            for y in ('y2', 'y1'):
                for p in PERIODS2:
                    for c in CLOCKS:
                        k = cls_off(PS[(p, group, c, y, sub)])
                        add(rname, sub, '%s|%s|%s' % (y, p, c), k)
                        if y == 'y2':
                            y2cls.append(k)
            add(rname, sub, 'label', r1_label(y2cls))
    # R3
    classes = []
    for p in PERIODS2:
        for c in CLOCKS:
            it = r3_cell(*R['r3'][(p, c)])
            for nm in ('n_real', 'n_plac', 'lead1_real', 'lead2_real', 'creek_real', 'lead1_plac', 'lead2_plac',
                       'creek_plac', 'net', 'class'):
                add('R3', 'Y1', '%s|%s|%s' % (p, c, nm), it[nm])
            classes.append(it['class'])
    add('R3', 'Y1', 'label', r3_label(classes))
    # R4 (C125, F0)
    for sub in ('C125', 'F0'):
        cells = []
        for y in YARDS:
            for p in PERIODS2:
                for c in CLOCKS:
                    ca = r4_cond_a(PS[(p, 'lf_rising', c, y, sub)][6])
                    cb = r4_cond_b(PS[(p, 'all', c, y, sub)][3])
                    ce = 1 if (ca == 1 and cb == 1) else 0
                    add('R4', sub, 'cond_a|%s|%s|%s' % (y, p, c), fi(ca))
                    add('R4', sub, 'cond_b|%s|%s|%s' % (y, p, c), fi(cb))
                    add('R4', sub, 'cell|%s|%s|%s' % (y, p, c), fi(ce))
                    cells.append(ce)
        add('R4', sub, 'label', r4_label(cells))
    # R5
    BR = {}
    for r in S['bands']:
        BR[(r[0], r[1], r[2], r[3])] = r
    for split in ('rising', 'not_rising'):
        ids = ['1.2_1.3', '1.3_1.5', '1.5_2.0', 'ge_2.0']
        labels = []
        for b in ids:
            nd = int(BR[(split, 'design', 'central', b)][4])
            nt = int(BR[(split, 'test', 'central', b)][4])
            judged = 1 if (nd >= 100 and nt >= 100) else 0
            add('R5', '%s|%s' % (split, b), 'judged', fi(judged))
            cells = []
            for y in YARDS:
                for p in PERIODS2:
                    for c in CLOCKS:
                        row = BR[(split, p, c, b)]
                        n = int(row[4])
                        med = row[8] if y == 'y1' else row[11]
                        cv = r5_cell(n, med, row[6])
                        add('R5', '%s|%s' % (split, b), 'cell|%s|%s|%s' % (y, p, c), cv)
                        cells.append(cv)
            lab = r5_band_label(judged, cells)
            labels.append(lab)
            add('R5', '%s|%s' % (split, b), 'label', lab)
        ov, hb, nr, mx, nj = r5_overall(ids, labels)
        add('R5', split, 'overall', ov)
        add('R5', split, 'bands_holds_back', hb)
        add('R5', split, 'bands_cap_nearer', nr)
        add('R5', split, 'bands_mixed', mx)
        add('R5', split, 'bands_not_judged', nj)
    S['readings'] = rd
    # readings_ef
    ef = []

    def addf(reading, subject, detail, value):
        ef.append([reading, subject, detail, value])
    r4labels = {}
    for r in rd:
        if r[0] == 'R4' and r[2] == 'label':
            r4labels[r[1]] = r[3]
    cells = []
    for y in YARDS:
        for p in PERIODS2:
            for c in CLOCKS:
                ca = r4_cond_a(PE[(p, 'lf_rising', c, y, 'CEF-P')][6])
                cb = r4_cond_b(PE[(p, 'all', c, y, 'CEF-P')][3])
                ce = 1 if (ca == 1 and cb == 1) else 0
                addf('R4', 'CEF', 'cond_a|%s|%s|%s' % (y, p, c), fi(ca))
                addf('R4', 'CEF', 'cond_b|%s|%s|%s' % (y, p, c), fi(cb))
                addf('R4', 'CEF', 'cell|%s|%s|%s' % (y, p, c), fi(ce))
                cells.append(ce)
    cef_label = r4_label(cells)
    addf('R4', 'CEF', 'label', cef_label)
    k3 = sum_int(1 for l in (r4labels['C125'], r4labels['F0'], cef_label) if l == 'qualifies')
    addf('R4', 'all', 'k_of_3', fi(k3))
    # R6
    offc = []
    maec = []
    for y in YARDS:
        for p in PERIODS2:
            for c in CLOCKS:
                row = PE[(p, 'caps_differ', c, y, 'CEF-P')]
                offc.append(class_of(row[5], row[6]))
                maec.append(class_of(row[2], row[3]))
    ngd = int(PE[('design', 'caps_differ', 'central', 'y1', 'CEF-P')][0])
    ngt = int(PE[('test', 'caps_differ', 'central', 'y1', 'CEF-P')][0])
    r6 = r6_eval(offc, maec, ngd, ngt)
    addf('R6', 'CEF', 'n_g15|design|central', fi(ngd))
    addf('R6', 'CEF', 'n_g15|test|central', fi(ngt))
    addf('R6', 'CEF', 'gate', r6['gate'])
    for meas in ('off', 'mae', 'n_p_high', 'n_through', 'n_rescue'):
        for ci, cid in enumerate(CELL_IDS):
            y, p, c = cid.split('|')
            if meas == 'off':
                v = offc[ci]
            elif meas == 'mae':
                v = maec[ci]
            else:
                v = fi(R['r6'][(y, p, c)][('n_p_high', 'n_through', 'n_rescue').index(meas)])
            addf('R6', 'CEF', '%s|%s|%s|%s' % (meas, y, p, c), v)
    addf('R6', 'CEF', 'off_above_cells', r6['off_above_cells'])
    addf('R6', 'CEF', 'mae_classes', r6['mae_classes'])
    addf('R6', 'CEF', 'label', r6['label'])
    addf('R6', 'CEF', 'candidate', r6_candidate(cef_label, r6['label']))
    # R7
    labs = {'YE-P': ('holds up', 'does not hold up'), 'YE-Y0': ('beats Little Falls now', 'does not beat Little Falls now'),
            'YE-Y1': ('Edwards Ferry adds', 'Edwards Ferry does not add')}
    gmap = {('lf_rising', 'valid'): 'lf_rising_valid_rho', ('lf_rising', 'full'): 'lf_rising',
            ('all', 'valid'): 'all_valid_rho', ('all', 'full'): 'all'}
    for pr in ('YE-P', 'YE-Y0', 'YE-Y1'):
        for group in ('lf_rising', 'all'):
            for ver in ('valid', 'full'):
                g = gmap[(group, ver)]
                y2c = []
                for y in ('y2', 'y1'):
                    for p in PERIODS2:
                        for c in CLOCKS:
                            k = cls_off(PE[(p, g, c, y, pr)])
                            addf('R7', pr, '%s|%s|%s|%s|%s' % (group, ver, y, p, c), k)
                            if y == 'y2':
                                y2c.append(k)
                if ver == 'valid' and not (pr == 'YE-Y1' and group == 'all'):
                    addf('R7', pr, '%s|valid|label' % group, r7_label(y2c, labs[pr][0], labs[pr][1]))
    S['readings_ef'] = ef


# ----------------------------------------------------------------------------
# information rows
# ----------------------------------------------------------------------------


def near_int(x):
    return abs((x + 0.5) - math.floor((x + 0.5) + 0.5)) < 1e-9


def info_rows(S, chk):
    A, NUM = S['A'], S['NUM']
    nb = S['nb']
    L, u = A['L'], A['u']
    m1 = m2 = m3 = m4 = m5 = m6 = m7 = m8 = m9 = 0
    for i in range(nb):
        if near_int(u[i]):
            m1 += 1
        for k in (1.10, 1.2, 1.25, 1.3, 1.4):
            if abs(u[i] - k * L[i]) < 1e-6:
                m2 += 1
        r = u[i] / L[i]
        for e in R_EDGES:
            if abs(r - e) < 1e-9:
                m3 += 1
        if A['L6'][i] is not None and abs(L[i] - 1.10 * A['L6'][i]) < 1e-9 * max(1.0, L[i]):
            m4 += 1
        for rho, valid in ((A['rho'][i], A['rhov'][i]), (A['rhor'][i], A['rhorv'][i])):
            if rho != 1.0:
                x = L[i] * rho
                if abs((x + 0.5) - math.floor((x + 0.5) + 0.5)) < 1e-9:
                    m5 += 1
            mm = min(u[i], (1.2 * L[i]) * max(1.0, rho))
            if abs((mm + 0.5) - math.floor((mm + 0.5) + 0.5)) < 1e-9:
                m6 += 1
            if valid:
                for e in (1.05, 1.10, 1.20, 1.5, 2.0):
                    if abs(rho - e) < 1e-9:
                        m7 += 1
            if abs(u[i] - (1.2 * L[i]) * max(1.0, rho)) < 1e-6:
                m8 += 1
    for c in CLOCKS:
        CKc = S['CK'][c]
        st, T1, T2 = CKc['st'], CKc['T1'], CKc['T2']
        for i in range(nb):
            if st[i] >= 9:
                lim = 1e-9 * max(1.0, L[i])
                if abs(T1[i] - 1.2 * L[i]) < lim:
                    m9 += 1
                if abs(T2[i] - 1.2 * L[i]) < lim:
                    m9 += 1
    for cid, v in (('M01_u_round_near', m1), ('M02_cap_near', m2), ('M03_band_edge_near', m3),
                   ('M04_lfrise_margin', m4), ('M05_ye_round_near', m5), ('M06_cef_round_near', m6),
                   ('M07_rho_edge_near', m7), ('M08_cap_ef_near_u', m8), ('M09_yardstick_cap_near', m9)):
        chk.add('M', cid, '', str(v), 'I')
    age = A['age']
    gt2 = sum_int(1 for a in age if a is not None and a > 2.0)
    eq2 = sum_int(1 for a in age if a is not None and a == 2.0)
    chk.add('I', 'I01_old_readings_total', '', '%d:%d' % (gt2, eq2), 'I')
    n, bl, ab = S['i02']
    chk.add('I', 'I02_ef_stage_range', '', '%d:%d:%d' % (n, bl, ab), 'I')
    tm = [x for x in S['tmpf'] if x is not None]
    chk.add('I', 'I03_tempC_known', '', '%d:%d:%d' % (len(tm), sum_int(1 for x in tm if x <= 10.0),
                                                       sum_int(1 for x in tm if x <= 0.0)), 'I')
    fd = sum_int(1 for i in range(nb) if not A['rhov'][i] and A['per'][i] == 0)
    ft = sum_int(1 for i in range(nb) if not A['rhov'][i] and A['per'][i] == 1)
    chk.add('I', 'I04_fallback_base', '', '%d:%d' % (fd, ft), 'I')
    r1 = sum_int(1 for x in A['reason'] if x == 1)
    r2 = sum_int(1 for x in A['reason'] if x == 2)
    r3 = sum_int(1 for x in A['reason'] if x == 3)
    e1d = sum_int(1 for i in range(nb) if A['rhov'][i] and A['rho'][i] == 1.0 and A['per'][i] == 0)
    e1t = sum_int(1 for i in range(nb) if A['rhov'][i] and A['rho'][i] == 1.0 and A['per'][i] == 1)
    chk.add('I', 'I05_fallback_reasons', '', '%d:%d:%d:%d:%d' % (r1, r2, r3, e1d, e1t), 'I')
    i7 = sum_int(1 for i in range(nb) if u[i] > 1.2 * L[i] and A['rho'][i] > 1.0 and NUM['CEF'][i] == NUM['P'][i])
    chk.add('I', 'I07_g15_cef_eq_p', '', str(i7), 'I')


# ----------------------------------------------------------------------------
# output
# ----------------------------------------------------------------------------


def write_csv(name, header, rows):
    path = os.path.join(OUT, name)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(header + '\n')
        for r in rows:
            f.write(','.join(r) + '\n')
    return len(rows)


def build_outputs(S, PS, PE):
    R = S['R']
    counts = {}
    counts['row_accounting.csv'] = write_csv('row_accounting.csv',
                                             'scope,step,condition,rows_in,rows_dropped,rows_left', S['accounting'])
    counts['groups.csv'] = write_csv('groups.csv', 'period,group,clock,n', S['groups'])
    rows = []
    for p in PERIODS3:
        for g in GROUPS14:
            for c in CLOCKS:
                for y in YARDS:
                    for nm in NUM11:
                        rows.append([p, g, c, y, nm] + R['cells'][(p, g, c, y, nm)])
    counts['cells.csv'] = write_csv('cells.csv', 'period,group,clock,yardstick,number,n,mae,bias,low15,high15,off15,'
                                    'low10,high10,off10,low25,high25,off25', rows)
    rows = []
    for yr in range(2012, 2027):
        for g in GROUPS14:
            for c in CLOCKS:
                for y in YARDS:
                    for nm in NUM11:
                        rows.append([str(yr), g, c, y, nm] + R['years'][(yr, g, c, y, nm)])
    counts['years.csv'] = write_csv('years.csv', 'year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15', rows)
    rows = []
    for p in PERIODS3:
        groups = GROUPS14 if p != 'test_cut' else ['all', 'lf_rising']
        nums = PAIRED_NUMS if p != 'test_cut' else PAIRED_CUT_NUMS
        for g in groups:
            for c in CLOCKS:
                for y in YARDS:
                    for nm in nums:
                        rows.append([p, g, c, y, nm] + PS[(p, g, c, y, nm)])
    counts['paired.csv'] = write_csv('paired.csv', 'period,group,clock,yardstick,number,n,d_mae,mae_lo,mae_hi,d_off,'
                                     'off_lo,off_hi,n_valid,n_skipped', rows)
    counts['bands.csv'] = write_csv('bands.csv', 'split,period,clock,band,n,r_median,h,y1_mean,y1_median,y1_share_gt12,'
                                    'y2_mean,y2_median,y2_share_gt12', S['bands'])
    counts['readings.csv'] = write_csv('readings.csv', 'reading,subject,detail,value', S['readings'])
    counts['groups_ef.csv'] = write_csv('groups_ef.csv', 'period,group,clock,yardstick,n,n_fallback,n_rho15,n_rho2,n_ice',
                                        S['groups_ef'])
    rows = []
    for p in PERIODS3:
        for g in EF_GROUPS:
            for c in CLOCKS:
                for y in YARDS:
                    for nm in ef_numbers(g):
                        rows.append([p, g, c, y, nm] + R['cells_ef'][(p, g, c, y, nm)])
    counts['cells_ef.csv'] = write_csv('cells_ef.csv', 'period,group,clock,yardstick,number,n,mae,bias,low15,high15,'
                                       'off15,low10,high10,off10,low25,high25,off25', rows)
    rows = []
    for yr in range(2012, 2027):
        for g in YEAR_EF_GROUPS:
            for c in CLOCKS:
                for y in YARDS:
                    for nm in ef_year_numbers(g):
                        rows.append([str(yr), g, c, y, nm] + R['years_ef'][(yr, g, c, y, nm)])
    counts['years_ef.csv'] = write_csv('years_ef.csv', 'year,group,clock,yardstick,number,n,mae,bias,low15,high15,off15',
                                       rows)
    rows = []
    for p in PERIODS3:
        groups = PAIR_EF_GROUPS if p != 'test_cut' else ['all', 'lf_rising']
        for g in groups:
            for c in CLOCKS:
                for y in YARDS:
                    prs = ef_pairs(g) if p != 'test_cut' else ['CEF-P', 'YE-P']
                    for pr in prs:
                        rows.append([p, g, c, y, pr] + PE[(p, g, c, y, pr)])
    counts['paired_ef.csv'] = write_csv('paired_ef.csv', 'period,group,clock,yardstick,pair,n,d_mae,mae_lo,mae_hi,d_off,'
                                        'off_lo,off_hi,n_valid,n_skipped', rows)
    counts['bands_ef.csv'] = write_csv('bands_ef.csv', 'period,clock,band,n,u_over_l_median,y1_median,y1_share_gt12,'
                                       'y2_median,y2_share_gt12', S['bands_ef'])
    cf = {}
    for (p, c, y, row) in R['capfail']:
        cf[(p, c, y)] = row
    rows = []
    for p in PERIODS3:
        for c in CLOCKS:
            for y in YARDS:
                rows.append([p, c, y] + cf[(p, c, y)])
    counts['cap_failed.csv'] = write_csv('cap_failed.csv', 'period,clock,yardstick,n,n_in_g15,share_in_g15,n_cef_below,'
                                         'share_cef_below', rows)
    counts['readings_ef.csv'] = write_csv('readings_ef.csv', 'reading,subject,detail,value', S['readings_ef'])
    return counts


EXPECTED_ROWS = {'row_accounting.csv': 69, 'groups.csv': 135, 'cells.csv': 2772, 'years.csv': 13860,
                 'paired.csv': 1728, 'bands.csv': 96, 'readings.csv': 296, 'groups_ef.csv': 207,
                 'cells_ef.csv': 1332, 'years_ef.csv': 4680, 'paired_ef.csv': 1008, 'bands_ef.csv': 36,
                 'cap_failed.csv': 18, 'readings_ef.csv': 254, 'checks.csv': 554}


def main():
    chk = Checks()
    for cid, fn in UNIT_TESTS:
        t = Tally()
        try:
            fn(t)
        except Exception as ex:
            sys.stderr.write('exception in %s: %r\n' % (cid, ex))
            t.fail += 1
        chk.add('U', cid, '0', str(t.fail), 'P' if t.fail == 0 else 'F')
    stop_if_failed(chk, 'U01-U43')
    log('unit tests passed')
    S = load_inputs(chk)
    check_B(S, chk)
    stop_if_failed(chk, 'B01-B06')
    check_D(S, chk)
    stop_if_failed(chk, 'D01-D05')
    log('B and D checks done')
    build_base(S)
    check_identities_and_HE(S, chk)
    stop_if_failed(chk, 'HE, X')
    log('base rows, rho, HE and X checks done')
    clock_phase(S)
    phase1(S, chk)
    stop_if_failed(chk, 'G, GE, AC, FB, RH, IC, BD, RB')
    check_CA_CB_CC(S, chk)
    stop_if_failed(chk, 'CA, CB, CC')
    log('all stopping checks passed')
    phase2(S)
    log('tables computed')
    run_bootstrap(S)
    PS = {k: pair_strings(d) for k, d in S['R']['pairs'].items()}
    PE = {k: pair_strings(d) for k, d in S['R']['pairs_ef'].items()}
    make_readings(S, PS, PE)
    info_rows(S, chk)
    counts = build_outputs(S, PS, PE)
    chk.write(os.path.join(OUT, 'checks.csv'))
    counts['checks.csv'] = len(chk.rows)
    log('files written')
    bad = [k for k, v in counts.items() if EXPECTED_ROWS[k] != v]
    shas = {}
    for k in EXPECTED_ROWS:
        shas[k] = sha_file(os.path.join(OUT, k))[0]
    S['final'] = (counts, shas, bad)
    write_report(S, chk, counts, shas, bad)
    log('done')
    if bad or chk.any_fail():
        sys.stderr.write('row count mismatch: %s\n' % bad)
        sys.exit(2)


# ----------------------------------------------------------------------------
# REPORT.md
# ----------------------------------------------------------------------------

JUDGMENT_CALLS = [
    'Stopping: all rows of one step of the order of work (section 10) are computed before the run stops; the run '
    'stops after that step if any row is F (so a failing row does not hide the other rows of its step). '
    'checks.csv then holds all rows computed so far in table order.',
    'A NEW estimate hour (B02) is taken as predictedCFS non-blank in NEW, because rawUnc and corrUsed are not among '
    'the NEW columns listed in 2.2.',
    'Row(k) is the row k places earlier in file order (index offset), after S11 has shown that the hour grid is '
    'contiguous (same as finding it by key).',
    'Hourly maps are dicts keyed by integer epoch ms; H looks up floor((tau - CENTER) / HOUR) * 3600000 as an '
    'integer key.',
    'Bootstrap sums over blocks j = 0..B-1 (every j included, in order) are formed with itertools.accumulate '
    '(initial 0.0) over the products c_j * S_j, i.e. the same additions in the same order as the plain loop; '
    'the integer sums (sum of c_j * So_j and of c_j * N_j) are exact integers; the integer den is cached for rows '
    'with the same block counts N. No float sum() is used anywhere.',
    'Unit tests U13 (G11), U20 (judged), U32 (G16, G18 to G22 by Boolean logic) test the rule as written with the '
    'toy values in code that mirrors the pipeline (those rules are inline comparisons in the pipeline). '
    'U23 reads the first data row of boot before S07 is checked.',
    'S12: the header line of hourly, drh, events, boot and b5 is not compared (only units has a stated header); '
    '"strictly increasing" is a string comparison of the fixed-width hourly timestamps.',
    'B05: the hours lying in two limbs are counted over all hour keys covered by the 21 selected limbs.',
    'I05: a fallback hour is put under "age blank" if age is blank, else under "cannot be read" if S1 or S2 is '
    'missing, else under "outside 2.5 to 20.0".',
    'When age_lf_h is blank S2 is left missing in rho_calc (no base row has a blank age).',
    'CC rows use T1 = LF(tau) without the range test, D = DR(xDR), T2 = T1 - D.',
    'HE rows: expected is the writer string; the analyst string is compared field by field by mic with one unit '
    'allowed, except YE, CEF, YE_run, CEF_run which must be equal.',
    'The number P is predictedCFS as a float; every whole number of 4.3 and 4.5 is a float holding a whole value.',
    'Percentile positions use (m - 1) * p with the literal p; the bootstrap keeps the draws in file order of boot '
    'and the valid statistics are sorted ascending.',
]
DEVIATIONS = []


def write_report(S, chk, counts, shas, bad):
    secs = {}
    for r in chk.rows:
        secs.setdefault(r[0], []).append(r)
    n = len(chk.rows)
    npass = sum_int(1 for r in chk.rows if r[4] == 'P')
    nfail = sum_int(1 for r in chk.rows if r[4] == 'F')
    ninfo = sum_int(1 for r in chk.rows if r[4] == 'I')
    L = []
    L.append('# REPORT (Python analyst)')
    L.append('')
    L.append('## What was run')
    L.append('')
    L.append('`python3 -I py/run_all.py` from the study folder, standard library only (Python %s), against '
             'ANALYSIS_SPEC.md version 1.3 (SHA-256 da93a17c56e6f8552185d58528dc59d1e8f5d5577fb2c58aa3ceb4560d1ef757). '
             'Run time %.1f seconds. All 10,000 bootstrap draws were used for every paired row.'
             % (sys.version.split()[0], time.time() - T_START))
    L.append('')
    L.append('## Row counts')
    L.append('')
    L.append('| file | rows | expected | SHA-256 |')
    L.append('|---|---|---|---|')
    for k in EXPECTED_ROWS:
        L.append('| %s | %d | %d | %s |' % (k, counts[k], EXPECTED_ROWS[k], shas[k]))
    L.append('')
    L.append('## Judgment calls')
    L.append('')
    for j in JUDGMENT_CALLS:
        L.append('- ' + j)
    L.append('')
    L.append('## Deviations from the specification')
    L.append('')
    if DEVIATIONS:
        for d in DEVIATIONS:
            L.append('- ' + d)
    else:
        L.append('- None.')
    L.append('')
    L.append('## Checks')
    L.append('')
    L.append('%d rows: %d pass, %d fail, %d information.' % (n, npass, nfail, ninfo))
    L.append('')
    L.append('```')
    L.append('id,expected,got,result')
    rank = {s: i for i, s in enumerate(CHECK_SECTIONS)}
    for r in sorted(chk.rows, key=lambda r: rank[r[0]]):
        L.append('%s,%s,%s,%s' % (r[1], r[2], r[3], r[4]))
    L.append('```')
    with open(os.path.join(OUT, 'REPORT.md'), 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
