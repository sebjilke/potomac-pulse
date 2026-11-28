#!/usr/bin/env python3
# Creek look, Python analyst. One driver, standard library only. Run: python3 -I py/run_all.py
# from the folder analysis/creek_look_2026-11-27/ . Follows ANALYSIS_SPEC.md version 1.2.
import sys, os, csv, hashlib, math, time, re, bisect

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = HERE

HOUR = 3600000.0
CENTER = 1350000.0
FDR = 7.3 / 9.1
FN = 2.3 / 9.1
KSC = {'floor': 1.0, 'central': 2.0, 'ceiling': 2.25}
SCENS = ['floor', 'central', 'ceiling']
CLOCKS = ['central', 'long', 'short']
LAGS = [('L1_k1', 1, 1.0), ('L1_k2', 1, 2.0), ('L3_k1', 3, 1.0), ('L3_k2', 3, 2.0),
        ('L5_k1', 5, 1.0), ('L5_k2', 5, 2.0)]
MAIN_CASES = [c + '_' + s for c in CLOCKS for s in SCENS]
LAG_CASES = [x[0] for x in LAGS]
ALL_CASES = MAIN_CASES + LAG_CASES
SOURCES = ['real', 'p1', 'p2']
PERIODS = ['design', 'test']
GROUPS8 = ['all', 'lf_rising', 'falls_rising', 'creek_hours', 'rl_large', 'rl_large_creekfed',
           'rl_large_notcreek', 'rl_large_shareunk']
GROUPS7 = GROUPS8[:7]
NUMBERS = ['shown', 'precap']
NOTE_CREEK = 'creek_by_construction'

# ---------------------------------------------------------------- inputs
INPUTS = [
    ('S01_sha_hourly', 'hourly', '../rising-limb-travel-backtest/hourly_backtest_data_v39.csv', 10133893,
     'd1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f'),
    ('S02_sha_drh', 'drh', '../clock_study_2026-11-27/data/difficult_run_hourly.csv', 2879671,
     'fc35a7fc5440823b04cfb287e52d212cc48eef6e7b69489ec8901f1cea17f4e0'),
    ('S03_sha_shadow', 'shadow', '../onset_correction_2026-11-25/replay_L/shadow_L.csv', 109952178,
     'dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba'),
    ('S04_sha_units', 'units', '../clock_study_2026-11-27/py/units.csv', 27619,
     '9f912c545d4645b870749a1169dc82a8b08984e412d863a74fd368738040b883'),
    ('S05_sha_boot', 'boot', '../onset_correction_2026-11-25/tools/boot_uniforms.csv', 13000392,
     '71d75af9b10c1ba4d3d9492f0e07d17497a35e01d3568d9b3ed8ab8fe528d515'),
    ('S06_sha_event', 'event', 'data/event_15min.csv', 336465,
     '90b801c07aad970ca2ffa2208ec07dd91d460bf4f1de29340c16d751cb0a720b'),
    ('S07_sha_ticks', 'ticks', 'data/tick_log_event.csv', 17320,
     '4b1ac17634482b3b0f7abc6b7b2c5616deaed2b8037feba5225fb09ae0104adf'),
    ('S08_sha_events', 'events', '../rising-limb-travel-backtest/rising_limb_events_python_v39.csv', 24205,
     '978c6c2f98a522ad98ff54cd3f172df534ed2a4c552a29490739ba0f5d7cac44'),
]
PATH = {}
for _id, _k, _rel, _b, _s in INPUTS:
    PATH[_k] = os.path.normpath(os.path.join(ROOT, _rel))

CHECK_ORDER = []
for _n in ['U01_round', 'U02_key', 'U03_time', 'U04_percentile', 'U05_mic', 'U06_hourly_read',
           'U07_event_read', 'U08_clock', 'U09_tau_lags', 'U10_B', 'U11_floor', 'U12_error', 'U13_cap',
           'U14_classes', 'U15_volume', 'U16_placebo', 'U17_resample', 'U18_boot_index', 'U19_periods',
           'U20_dead', 'U21_refute', 'U22_shares', 'U23_label', 'U24_creek_group']:
    CHECK_ORDER.append(_n)
for _i in INPUTS:
    CHECK_ORDER.append(_i[0])
CHECK_ORDER += ['S09_sha_ticks_md5', 'S10_shadow_rows', 'S11_shadow_fields', 'S12_shadow_grid',
                'S13_shadow_header', 'S14_hourly_rows', 'S15_hourly_form', 'S16_drh_rows', 'S17_drh_form',
                'S18_drh_blank', 'S19_units_rows', 'S20_units_kinds', 'S21_units_periods', 'S22_boot',
                'S23_events_rows', 'S24_event_rows', 'S25_event_series', 'S26_event_form',
                'S27_ticks_rows', 'S28_ticks_form',
                'E01_log_lf_value', 'E02_log_dr_value', 'E03_log_lf_absent', 'E04_dead_scale',
                'E05_dead_grid', 'E06_dead_volume', 'E07_a2_grid', 'E08_a1_rows', 'E09_p0',
                'G01_design_all', 'G02_test_all', 'G03_design_lf_rising', 'G04_test_lf_rising',
                'G05_design_rl_large', 'G06_test_rl_large', 'G07_design_rl_large_creekfed',
                'G08_test_rl_large_creekfed', 'G09_design_rl_large_notcreek', 'G10_test_rl_large_notcreek',
                'G11_design_rl_large_shareunk', 'G12_test_rl_large_shareunk', 'G13_rises', 'G14_limb_overlap',
                'B01_lfcap_lfq', 'B02_shown_recomputed', 'B03_est_counts', 'B04_partition',
                'B05_accounting_steps', 'B06_floor_partition', 'B07_b_monotone', 'B08_set_nesting',
                'B09_creek_nonneg', 'B10_interval_order', 'B11_reading_counts', 'B12_both_labels',
                'I01_hard_flag_old', 'I02_b_missing', 'I03_impossible', 'I04_placebo_sets',
                'M01_err15_margin', 'M02_err15_exact', 'M03_cap_margin', 'M04_floor_margin',
                'M05_round_margin', 'M06_tau_margin', 'M07_lfrise_margin', 'M08_creek_margin',
                'M09_fallsrise_margin']
assert len(CHECK_ORDER) == 100

OUTPUT_FILES = ['A1_event_rows.csv', 'A1_deadshape_rows.csv', 'A2_volume_share.csv', 'A3_per_sqmi.csv',
                'A4_peaks.csv', 'A5_refuted.csv', 'groups.csv', 'floor_check.csv', 'listing_rows.csv',
                'B1_share.csv', 'B2_errors.csv', 'B2_envelope.csv', 'B2_intervals.csv', 'B3_transition.csv',
                'B4_level.csv', 'B5_rises.csv', 'B5_summary.csv', 'reading_rule.csv', 'checks.csv',
                'row_accounting.csv']

CHK = {}


def chk(cid, expected, got, kind='PF'):
    got = str(got)
    if kind == 'I':
        CHK[cid] = (cid, '', got, 'I')
    else:
        exp = str(expected)
        CHK[cid] = (cid, exp, got, 'P' if exp == got else 'F')


def write_lines(path, lines):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(lines) + '\n')


def write_checks():
    lines = ['id,description,expected,got,result']
    for cid in CHECK_ORDER:
        if cid in CHK:
            r = CHK[cid]
            lines.append(','.join([r[0], r[0], r[1], r[2], r[3]]))
    write_lines(os.path.join(OUT, 'checks.csv'), lines)


def stop_if_failed():
    bad = [c for c in CHK.values() if c[3] == 'F']
    if bad:
        write_checks()
        for fn in OUTPUT_FILES:
            if fn != 'checks.csv':
                p = os.path.join(OUT, fn)
                if os.path.exists(p):
                    os.remove(p)
        sys.stderr.write('STOP: failing checks: ' + ' '.join(c[0] for c in bad) + '\n')
        sys.exit(1)


def die(msg):
    write_checks()
    sys.stderr.write('STOP: ' + msg + '\n')
    sys.exit(2)


# ---------------------------------------------------------------- formatting
def fd(x):
    if x is None:
        return ''
    s = '%.6f' % x
    if s == '-0.000000':
        s = '0.000000'
    return s


def fi(x):
    if x is None:
        return ''
    return '%d' % x


# ---------------------------------------------------------------- time
def days_from_civil(Y, M, D):
    y = Y - (1 if M <= 2 else 0)
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (M + (-3 if M > 2 else 9)) + 2) // 5 + D - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def hour_key(s):
    return days_from_civil(int(s[0:4]), int(s[5:7]), int(s[8:10])) * 24 + int(s[11:13])


def epoch_ms(s):
    days = days_from_civil(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    HH = int(s[11:13])
    MM = int(s[14:16])
    SS = 0
    mmm = 0
    if len(s) >= 19:
        SS = int(s[17:19])
    if len(s) >= 23:
        mmm = int(s[20:23])
    return (days * 86400 + HH * 3600 + MM * 60 + SS) * 1000 + mmm


def time_text(x):
    r = math.floor(x + 0.5)
    days = r // 86400000
    rem = r - days * 86400000
    HH = rem // 3600000
    MM = (rem % 3600000) // 60000
    SS = (rem % 60000) // 1000
    mmm = rem % 1000
    z = days + 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    y = y + (1 if m <= 2 else 0)
    return '%04d-%02d-%02dT%02d:%02d:%02d.%03dZ' % (y, m, d, HH, MM, SS, mmm)


# ---------------------------------------------------------------- statistics
def median(xs):
    s = sorted(xs)
    n = len(s)
    if n % 2 == 1:
        return s[(n - 1) // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2.0


def percentile_sorted(s, p):
    m = len(s)
    pos = (m - 1) * p
    i = math.floor(pos)
    frac = pos - i
    if i + 1 > m - 1:
        return s[i]
    return s[i] + frac * (s[i + 1] - s[i])


def percentile(xs, p):
    return percentile_sorted(sorted(xs), p)


def mic(s):
    if s == '-0.000000':
        s = '0.000000'
    return int(s.replace('.', ''))


# ---------------------------------------------------------------- hourly read
def H(m, tau):
    lo0 = math.floor((tau - CENTER) / HOUR) * HOUR
    cLo = lo0 + CENTER
    cHi = lo0 + HOUR + CENTER
    lo = m.get(lo0)
    hi = m.get(lo0 + HOUR)
    if lo is not None and hi is not None:
        return lo + (hi - lo) * ((tau - cLo) / HOUR)
    if lo is not None and (tau - cLo) <= HOUR:
        return lo
    if hi is not None and (cHi - tau) <= HOUR:
        return hi
    return None


def in_range(v):
    return v is not None and v >= 500.0 and v <= 500000.0


# ---------------------------------------------------------------- event read
class Ser(object):
    def __init__(self):
        self.t = []
        self.r = []
        self.v = []
        self.pos = {}

    def add(self, t, r, v):
        self.t.append(t)
        self.r.append(r)
        self.v.append(v)
        self.pos[r] = v


def E(S, x):
    v = S.pos.get(x)
    if v is not None:
        return v
    r = S.r
    if len(r) == 0 or x < r[0] or x > r[-1]:
        return None
    k = bisect.bisect_left(r, x)
    rj = r[k - 1]
    rj1 = r[k]
    if (rj1 - rj) > 3600000.0:
        return None
    vj = S.v[k - 1]
    vj1 = S.v[k]
    return vj + (vj1 - vj) * ((x - rj) / (rj1 - rj))


def ser_from(pairs):
    S = Ser()
    for r, v in pairs:
        S.add('', float(r), float(v))
    return S


# ---------------------------------------------------------------- clock, timing, B
def clock_base(Q):
    Qc = min(max(Q, 1400.0), 20000.0)
    return 98.2 * (Qc ** -0.3935)


def clock_c(Q, kind):
    cl = clock_base(Q)
    if kind == 'central':
        return cl
    if kind == 'long':
        return 1.23 * cl
    return 0.30 * cl


def lags(c):
    lagDR = (FDR * c) * 3600000.0
    lagN = (FN * c) * 3600000.0
    return lagDR, lagN


def scen_B(a, n, scen):
    if a is None:
        return None
    if scen == 'floor':
        return a
    if n is None:
        return None
    return a + (KSC[scen] - 1.0) * n


def lag_B(f, k):
    if f is None:
        return None
    if k == 1.0:
        return f
    return f + (k - 1.0) * f


def err(x, T):
    return ((x - T) / T) * 100.0


def shown_rule(rawUnc, corrUsed, L):
    u = rawUnc - corrUsed
    capped = u > 1.2 * L
    precap = math.floor(u + 0.5)
    shown = math.floor(min(u, 1.2 * L) + 0.5)
    return shown, precap, capped


def floor_state(tf, m24):
    if tf is None:
        return 'na'
    if tf <= 0.0:
        return 'impossible'
    if m24 is None:
        return 'unknown'
    if tf >= m24:
        return 'ok'
    return 'break'


def m24_rec(m, tau):
    q_hi = math.floor((tau - CENTER) / HOUR) * HOUR
    best = None
    for j in range(24):
        v = m.get(q_hi - j * HOUR)
        if v is not None:
            if best is None or v < best:
                best = v
    return best


def m24_ev(S, tau):
    lo = tau - 86400000.0
    best = None
    for k in range(len(S.r)):
        rr = S.r[k]
        if lo < rr and rr <= tau:
            v = S.v[k]
            if best is None or v < best:
                best = v
    return best


def p1_val(m, x, cache):
    q_hi = math.floor((x - CENTER) / HOUR) * HOUR
    key = int(q_hi)
    if key in cache:
        return cache[key]
    vals = []
    for j in range(720):
        v = m.get(q_hi - j * HOUR)
        if v is not None:
            vals.append(v)
    res = None
    if len(vals) >= 360:
        res = median(vals)
    cache[key] = res
    return res


def p2_val(m, x):
    return H(m, x - 336.0 * HOUR)


def trans_class(e_lf, e_falls, st):
    """st: floor state text. Returns the 7.5 row name for a badly low hour, else None."""
    if e_lf > -15.0:
        return None
    if e_falls <= -15.0:
        return 'stays_low'
    if e_falls >= 15.0:
        return 'turns_high'
    if st == 'ok':
        return 'explained'
    return 'within_breaks_floor'


def volume_S(vals):
    """vals: list of value-or-None in hour order -> (present, S)."""
    present = 0
    h0 = None
    s = 0.0
    for v in vals:
        if v is None:
            continue
        present += 1
        if h0 is None:
            h0 = v
        s = s + max(0.0, v - h0)
    return present, s


def enough(present, n_hours):
    return present >= 0.9 * n_hours


def a5_point(Q, tau, tlf, B, x0, end):
    if Q is None or tlf is None or B is None:
        return 'missing'
    if tau < x0 or tau > end:
        return 'outside'
    return 'eval'


def main_label(fl, ce):
    large = True
    for s in fl:
        if not (s is not None and mic(s) >= 25000000):
            large = False
    small = True
    for s in ce:
        if not (s is not None and mic(s) < 10000000):
            small = False
    alld = True
    for s in fl + ce:
        if s is None:
            alld = False
    if large:
        lab = 'large'
    elif small:
        lab = 'small'
    elif alld:
        lab = 'in between'
    else:
        lab = 'undefined'
    return lab, (large and small)


def lag_label(k1, k2):
    if k1 is not None and mic(k1) >= 25000000:
        return 'large'
    if k2 is not None and mic(k2) < 10000000:
        return 'small'
    if k1 is not None and k2 is not None:
        return 'in between'
    return 'undefined'


def month_index(predTs, period):
    Y = int(predTs[0:4])
    M = int(predTs[5:7])
    if period == 'design':
        return (Y * 12 + M) - (2012 * 12 + 12)
    return (Y * 12 + M) - (2020 * 12 + 1)


def draw_stat(c, S, N, stat):
    num = 0.0 if stat == 'd_bias' else 0
    den = 0
    for j in range(len(c)):
        num = num + c[j] * S[j]
        den = den + c[j] * N[j]
    if den == 0:
        return None
    if stat == 'd_bias':
        return num / den
    return (100.0 * num) / den


def dead_N(DR0, Dead0, s, dead):
    if dead is None:
        return None
    return DR0 + s * max(0.0, dead - Dead0)


# ---------------------------------------------------------------- unit tests
def unit_tests():
    def close(a, b, tol):
        return a is not None and abs(a - b) <= tol

    # U01
    v = 0
    for x, e in [(0.5, 1), (2.4, 2), (2.5, 3), (-0.5, 0), (-1.5, -1), (8.49, 8), (8.5, 9)]:
        if math.floor(x + 0.5) != e:
            v += 1
    chk('U01_round', 0, v)
    # U02
    v = 0
    for s, e in [('2020-01-01T00', 438288), ('2012-12-01T00', 376200), ('2019-12-31T23', 438287),
                 ('2026-11-09T23', 498407), ('1970-01-01T00', 0)]:
        if hour_key(s) != e:
            v += 1
    chk('U02_key', 0, v)
    # U03
    v = 0
    for s, e in [('2012-01-01 00:00', 1325376000000), ('1970-01-01 00:30', 1800000),
                 ('2026-11-25T12:01:02.013Z', 1795608062013), ('2026-11-26 12:00', 1795694400000),
                 ('2026-11-26 00:00', 1795651200000)]:
        if epoch_ms(s) != e:
            v += 1
    for x, e in [(1795694400000.0, '2026-11-26T12:00:00.000Z'), (1795608062013.4, '2026-11-25T12:01:02.013Z'),
                 (0.0, '1970-01-01T00:00:00.000Z'), (1330473600000.0, '2012-02-29T00:00:00.000Z')]:
        if time_text(x) != e:
            v += 1
    if hour_key('2015-06-20 12:00') != 398556:
        v += 1
    chk('U03_time', 0, v)
    # U04
    v = 0
    xs = [float(i) for i in range(1, 2001)]
    if not close(percentile(xs, 0.025), 50.975, 1e-9):
        v += 1
    if not close(percentile(xs, 0.975), 1950.025, 1e-9):
        v += 1
    xs = [float(i) for i in range(1, 12)]
    if not close(percentile(xs, 0.90), 10.0, 1e-9):
        v += 1
    if not close(percentile(xs, 0.99), 10.9, 1e-9):
        v += 1
    if median(xs) != 6.0:
        v += 1
    if median([1.0, 2.0, 3.0, 4.0]) != 2.5:
        v += 1
    chk('U04_percentile', 0, v)
    # U05
    v = 0
    if mic('0.500000') != 500000:
        v += 1
    if mic('-0.020000') != -20000:
        v += 1
    if mic('10.000000') != 10000000:
        v += 1
    if mic('-1.000000') != -1000000:
        v += 1
    if fd(-0.0000001) != '0.000000' or mic(fd(-0.0000001)) != 0:
        v += 1
    chk('U05_mic', 0, v)
    # U06
    v = 0
    m = {0: 1000.0, 3600000: 2000.0, 10800000: 4000.0}
    for x, e in [(2250000, 1250.0), (1350000, 1000.0), (3150000, 1500.0), (1349999, 1000.0),
                 (5400000, 2000.0), (8551000, 4000.0)]:
        r = H(m, float(x))
        if r is None or r != e:
            v += 1
    if H(m, 19350005.0) is not None:
        v += 1
    if not close(H(m, 2250000.5), 1250.000138888889, 1e-9):
        v += 1
    for x, e in [(500.0, True), (499.9, False), (500000.0, True), (500000.1, False)]:
        if in_range(x) != e:
            v += 1
    chk('U06_hourly_read', 0, v)
    # U07
    v = 0
    S = ser_from([(0, 100.0), (900000, 200.0), (1800000, 150.0), (6000000, 300.0), (9600000, 500.0)])
    for x, e in [(450000, 150.0), (900000, 200.0), (1350000, 175.0), (0, 100.0), (-1, None),
                 (3000000, None), (1800000, 150.0), (6000000, 300.0), (7800000, 400.0), (9600000, 500.0),
                 (9600001, None)]:
        r = E(S, float(x))
        if e is None:
            if r is not None:
                v += 1
        else:
            if r is None or r != e:
                v += 1
    chk('U07_event_read', 0, v)
    # U08
    v = 0
    for Q, e in [(1000.0, 5.676885120152289), (1400.0, 5.676885120152289), (3000.0, 4.205951632159436),
                 (5000.0, 3.440066128281308), (10000.0, 2.6188552085600927), (20000.0, 1.9936833617872496),
                 (50000.0, 1.9936833617872496)]:
        if not close(clock_base(Q), e, 1e-9):
            v += 1
    if not close(clock_c(3000.0, 'long'), 5.173320507556106, 1e-9):
        v += 1
    if not close(clock_c(3000.0, 'short'), 1.2617854896478307, 1e-9):
        v += 1
    chk('U08_clock', 0, v)
    # U09
    v = 0
    t = 1590987600000.0
    c = 4.2
    if not close(t + c * 3600000.0, 1591002720000.0, 1e-3):
        v += 1
    a, b = lags(4.2)
    if not close(a, 12129230.769230772, 1e-6) or not close(b, 3821538.4615384615, 1e-6):
        v += 1
    a, b = lags(4.0)
    if not close(a, 11551648.351648353, 1e-6) or not close(b, 3639560.4395604394, 1e-6):
        v += 1
    chk('U09_tau_lags', 0, v)
    # U10
    v = 0
    DRm = {}
    for k in range(11):
        DRm[k * 3600000.0] = 100.0 + 20.0 * k
    tau = 8 * 3600000.0 + 1350000.0
    lagDR, lagN = lags(4.0)
    fa = H(DRm, tau - lagDR)
    fn = H(DRm, tau - lagN)
    if not close(fa, 195.82417582417582, 1e-9) or not close(fn, 239.7802197802198, 1e-9):
        v += 1
    if not close(scen_B(fa, fn, 'floor'), 195.82417582417582, 1e-9):
        v += 1
    if not close(scen_B(fa, fn, 'central'), 435.6043956043956, 1e-9):
        v += 1
    if not close(scen_B(fa, fn, 'ceiling'), 495.54945054945057, 1e-9):
        v += 1
    DRm2 = dict(DRm)
    # remove the hours that xN reads (lo0 and lo0 + HOUR)
    lo0 = math.floor((tau - lagN - CENTER) / HOUR) * HOUR
    del DRm2[lo0]
    del DRm2[lo0 + HOUR]
    if H(DRm2, tau - lagN) is not None:
        v += 1
    fa2 = H(DRm2, tau - lagDR)
    if not close(fa2, 195.82417582417582, 1e-9):
        v += 1
    chk('U10_B', 0, v)
    # U11
    v = 0
    LFm = {}
    for j in range(41):
        if j != 20:
            LFm[j * 3600000.0] = 1000.0 + 10.0 * j
    b0 = 30 * 3600000.0 + 1350000.0
    if m24_rec(LFm, b0) != 1070.0:
        v += 1
    if m24_rec(LFm, b0 - 1.0) != 1060.0:
        v += 1
    if m24_rec(LFm, b0 + 0.9 * 3600000.0) != 1070.0:
        v += 1
    if m24_rec({}, b0) is not None:
        v += 1
    for tf, m, e in [(1070.0, 1070.0, 'ok'), (1069.999, 1070.0, 'break'), (1070.0, None, 'unknown'),
                     (0.0, 1070.0, 'impossible'), (-5.0, 1070.0, 'impossible'), (None, 1070.0, 'na')]:
        if floor_state(tf, m) != e:
            v += 1
    if not (1050.0 < 1070.0):
        v += 1
    if 1070.0 < 1070.0:
        v += 1
    chk('U11_floor', 0, v)
    # U12
    v = 0
    if err(850.0, 1000.0) != -15.0:
        v += 1
    if err(1150.0, 1000.0) != 15.0:
        v += 1
    if err(17.0, 20.0) != -15.0:
        v += 1
    if not close(err(1149.0, 1000.0), 14.9, 1e-9):
        v += 1
    if not (err(850.0, 1000.0) <= -15.0):
        v += 1
    if not (err(1150.0, 1000.0) >= 15.0):
        v += 1
    if not (-15.0 < err(1149.0, 1000.0) < 15.0):
        v += 1
    chk('U12_error', 0, v)
    # U13
    v = 0
    sh, pc, cp = shown_rule(2600.0, 100.0, 1500.0)
    if sh != 1800 or pc != 2500 or not cp:
        v += 1
    sh, pc, cp = shown_rule(1900.0, 100.0, 1500.0)
    if cp:
        v += 1
    sh, pc, cp = shown_rule(1901.0, 100.0, 1500.0)
    if (not cp) or pc != 1801:
        v += 1
    sh, pc, cp = shown_rule(1700.5, 0.0, 1500.0)
    if pc != 1701:
        v += 1
    chk('U13_cap', 0, v)
    # U14
    v = 0
    tests = [(-20.0, -16.0, 'ok', 'stays_low'), (-20.0, -15.0, 'ok', 'stays_low'),
             (-20.0, -14.9, 'ok', 'explained'), (-20.0, 0.0, 'ok', 'explained'),
             (-20.0, 14.9, 'ok', 'explained'), (-20.0, 14.9, 'break', 'within_breaks_floor'),
             (-20.0, 0.0, 'unknown', 'within_breaks_floor'), (-20.0, 15.0, 'ok', 'turns_high'),
             (-20.0, 15.0, 'break', 'turns_high'), (-15.0, -14.0, 'ok', 'explained'),
             (-14.9, 0.0, 'ok', None), (15.0, 0.0, 'ok', None)]
    for a, b, s, e in tests:
        if trans_class(a, b, s) != e:
            v += 1
    # within / neither against Little Falls
    if not (-15.0 < -14.9 < 15.0):
        v += 1
    if (-15.0 < 15.0 < 15.0) or (15.0 <= -15.0):
        v += 1
    if not (15.0 >= 15.0):  # (-10, 15.0) turns high
        v += 1
    if 14.9 >= 15.0:
        v += 1
    chk('U14_classes', 0, v)
    # U15
    v = 0
    p, s = volume_S([100.0, 120.0, 110.0, 150.0, 90.0])
    if s != 80.0:
        v += 1
    p, s = volume_S([None, 100.0, 130.0, None, 90.0])
    if s != 30.0:
        v += 1
    if not enough(5, 5) or enough(4, 5):
        v += 1
    if not enough(9, 10) or enough(8, 10):
        v += 1
    if 60.0 > 100.0 - 40.0:
        v += 1
    if not (60.000001 > 100.0 - 40.0):
        v += 1
    if not (30.0 - 40.0 < 0.0):
        v += 1
    if not (10.0 >= 0.10 * 100.0) or (9.999 >= 0.10 * 100.0):
        v += 1
    if not (25.0 >= 0.25 * 100.0):
        v += 1
    chk('U15_volume', 0, v)
    # U16
    v = 0
    D = {}
    for j in range(800):
        D[j * 3600000.0] = float(j)
    cache = {}
    if not close(p1_val(D, 799 * 3600000.0 + 1350000.0, cache), 439.5, 1e-9):
        v += 1
    if not close(p1_val(D, 799 * 3600000.0 + 1350000.0 + 1800000.0, {}), 439.5, 1e-9):
        v += 1
    D2 = dict(D)
    for j in range(80, 440):
        del D2[j * 3600000.0]
    if not close(p1_val(D2, 799 * 3600000.0 + 1350000.0, {}), 619.5, 1e-9):
        v += 1
    D3 = dict(D)
    for j in range(80, 441):
        del D3[j * 3600000.0]
    if p1_val(D3, 799 * 3600000.0 + 1350000.0, {}) is not None:
        v += 1
    if not close(p2_val(D, 500 * 3600000.0 + 1350000.0), 164.0, 1e-9):
        v += 1
    chk('U16_placebo', 0, v)
    # U17
    v = 0
    c = [2, 1, 0]
    S3 = [4, -2, 7]
    N3 = [2, 1, 3]
    if not close(draw_stat(c, [4.0, -2.0, 7.0], N3, 'd_bias'), 1.2, 1e-12):
        v += 1
    if not close(draw_stat(c, S3, N3, 'd_low'), 120.0, 1e-12):
        v += 1
    if draw_stat([0, 0, 0], S3, N3, 'd_low') is not None:
        v += 1
    xi = (1 if -10.0 <= -15.0 else 0) - (1 if -20.0 <= -15.0 else 0)
    if xi != -1:
        v += 1
    xi = (1 if -20.0 <= -15.0 else 0) - (1 if -10.0 <= -15.0 else 0)
    if xi != 1:
        v += 1
    chk('U17_resample', 0, v)
    # U18 is run after boot is read (needs the file); see run
    # U19
    v = 0
    if not ('2019-12-31T23:00:00.000Z' >= '2012-12-01T00:00:00.000Z' and '2019-12-31T23:00:00.000Z' < '2020-01-01T00:00:00.000Z'):
        v += 1
    if not ('2020-01-01T00:00:00.000Z' >= '2020-01-01T00:00:00.000Z'):
        v += 1
    if not ('2012-11-30T23:00:00.000Z' < '2012-12-01T00:00:00.000Z'):
        v += 1
    if period_of('2012-12-01T00:00:00.000Z') != 0 or period_of('2012-11-30T23:00:00.000Z') != -1:
        v += 1
    if period_of('2019-12-31T23:00:00.000Z') != 0 or period_of('2020-01-01T00:00:00.000Z') != 1:
        v += 1
    if month_index('2012-12-01T00:00:00.000Z', 'design') != 0 or month_index('2019-12-31T23:00:00.000Z', 'design') != 84:
        v += 1
    if month_index('2020-01-01T00:00:00.000Z', 'test') != 0 or month_index('2026-11-09T23:00:00.000Z', 'test') != 82:
        v += 1
    chk('U19_periods', 0, v)
    # U20
    v = 0
    if not close(dead_N(20.0, 1.0, 10.0, 3.0), 40.0, 1e-12):
        v += 1
    if not close(dead_N(20.0, 1.0, 10.0, 0.5), 20.0, 1e-12):
        v += 1
    g1 = 0.0
    for x in [0.0, 6.0, 12.0, 6.0, 0.0]:
        g1 = g1 + max(0.0, x - 0.0)
    g2 = 0.0
    for x in [0.0, 3.0, 6.0, 3.0, 0.0]:
        g2 = g2 + max(0.0, x - 0.0)
    if g1 / 12.0 != 2.0 or g2 / 12.0 != 1.0:
        v += 1
    if (g2 / 12.0) / (g1 / 12.0) != 0.5:
        v += 1
    chk('U20_dead', 0, v)
    # U21
    v = 0
    if 5 * 12 != 60 or (5 * 12 > 60):
        v += 1
    if 5 * 13 != 65 or not (5 * 13 > 60):
        v += 1
    P0 = 100.0
    if (100.0 < P0):
        v += 1
    pts = [(None, 50.0, 130.0, 30.0), (100.0, -1.0, 130.0, 30.0), (100.0, 150.0, None, 30.0),
           (100.0, 101.0, 130.0, 30.0), (100.0, 50.0, 130.0, 30.0)]
    cnt = {'outside': 0, 'missing': 0, 'eval': 0}
    nb = 0
    for Q, tau, tlf, B in pts:
        cl = a5_point(Q, tau, tlf, B, 0.0, 100.0)
        cnt[cl] += 1
        if cl == 'eval' and (tlf - B) < P0:
            nb += 1
    if cnt['outside'] != 2 or cnt['missing'] != 2 or cnt['eval'] != 1 or nb != 0:
        v += 1
    chk('U21_refute', 0, v)
    # U22
    v = 0
    ex = (100.0 * 3) / 10
    if fd(ex) != '30.000000':
        v += 1
    p1s = 20.0
    p2s = 25.0
    if fd(ex - max(p1s, p2s)) != '5.000000':
        v += 1
    chk('U22_shares', 0, v)
    # U23
    v = 0

    def S6(x):
        return None if x is None else fd(float(x))

    def ml(fl, ce):
        return main_label([S6(x) for x in fl], [S6(x) for x in ce])

    r = main_label(['30.000000', '26.000000', '25.000000'], ['20.000000', '30.000000', '40.000000'])
    if r[0] != 'large':
        v += 1
    r = main_label(['30.000000', '26.000000', '24.999999'], ['9.900000', '9.000000', '-3.000000'])
    if r[0] != 'small':
        v += 1
    r = main_label(['30.000000', '26.000000', '24.999999'], ['9.900000', '10.000000', '5.000000'])
    if r[0] != 'in between':
        v += 1
    r = main_label(['30.000000', '26.000000', None], ['5.000000', '5.000000', '5.000000'])
    if r[0] != 'small':
        v += 1
    r = main_label(['30.000000', '26.000000', None], ['5.000000', '5.000000', None])
    if r[0] != 'undefined':
        v += 1
    r = main_label(['30.000000', '30.000000', '30.000000'], ['5.000000', '5.000000', '5.000000'])
    if r[0] != 'large' or not r[1]:
        v += 1
    if lag_label('25.000000', None) != 'large':
        v += 1
    if lag_label('24.999999', '9.999999') != 'small':
        v += 1
    if lag_label('24.999999', '10.000000') != 'in between':
        v += 1
    if lag_label(None, None) != 'undefined':
        v += 1
    if not (1 if 'large' != 'small' else 0) == 1 or (1 if 'small' != 'small' else 0) != 0:
        v += 1
    chk('U23_label', 0, v)
    # U24
    v = 0
    if not (5.0 >= 0.05 * 100.0):
        v += 1
    if 4.999 >= 0.05 * 100.0:
        v += 1
    if 110.0 >= 1.10 * 100.0:  # C2: product first in doubles is 110.00000000000001, so NOT falls rising
        v += 1
    if 109.9 >= 1.10 * 100.0:
        v += 1
    chk('U24_creek_group', 0, v)


P_DESIGN_LO = '2012-12-01T00:00:00.000Z'
P_TEST_LO = '2020-01-01T00:00:00.000Z'


def period_of(ts):
    if ts < P_DESIGN_LO:
        return -1
    if ts < P_TEST_LO:
        return 0
    return 1


# ================================================================ main
def main():
    unit_tests()
    stop_if_failed()

    # ---------------- file checks S01..S09
    for cid, key, rel, nbytes, sha in INPUTS:
        with open(PATH[key], 'rb') as f:
            data = f.read()
        h = hashlib.sha256(data).hexdigest()
        chk(cid, '%s:%d' % (sha, nbytes), '%s:%d' % (h, len(data)))
        if key == 'ticks':
            md5 = hashlib.md5(data).hexdigest()
            chk('S09_sha_ticks_md5', '46c312dc79d5f436d03cbe0561cb6df8:17320', '%s:%d' % (md5, len(data)))
        del data
    stop_if_failed()

    # ---------------- read the files
    NUM_RE = re.compile(r'^-?[0-9]+(\.[0-9]+)?$')

    # hourly
    with open(PATH['hourly'], 'r', encoding='utf-8', newline='') as f:
        txt = f.read()
    lines = txt.strip().split('\n')
    hdr = lines[0].rstrip('\r').split(',')
    LFmap = {}
    SENmap = {}
    BRmap = {}
    n_h = 0
    bad = 0
    prev = None
    ts_re = re.compile(r'^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01]) ([01]\d|2[0-3]):00$')
    for line in lines[1:]:
        line = line.rstrip('\r')
        p = line.split(',')
        n_h += 1
        badrow = False
        if len(p) != 12:
            bad += 1
            continue
        if not ts_re.match(p[0]):
            badrow = True
        else:
            if prev is not None and not (p[0] > prev):
                badrow = True
            prev = p[0]
        for ci in (4, 9, 10):
            if p[ci] != '':
                if not NUM_RE.match(p[ci]) or not (float(p[ci]) > 0.0):
                    badrow = True
        if badrow:
            bad += 1
            continue
        ems = epoch_ms(p[0])
        if p[4] != '':
            LFmap[ems] = float(p[4])
        if p[10] != '':
            SENmap[ems] = float(p[10])
        if p[9] != '':
            BRmap[ems] = float(p[9])
    chk('S14_hourly_rows', 130416, n_h)
    chk('S15_hourly_form', 0, bad)
    del lines, txt

    # drh
    with open(PATH['drh'], 'r', encoding='utf-8', newline='') as f:
        txt = f.read()
    lines = txt.strip().split('\n')
    bad = 0
    if lines[0].rstrip('\r') != 'timestamp,dr_discharge':
        bad += 1
    DRmap = {}
    n_d = 0
    blank_b = 0
    blank_a = 0
    prev_ms = None
    first_ts = None
    last_ts = None
    for line in lines[1:]:
        line = line.rstrip('\r')
        p = line.split(',')
        n_d += 1
        badrow = False
        if len(p) != 2:
            bad += 1
            continue
        if not ts_re.match(p[0]):
            badrow = True
        else:
            ems = epoch_ms(p[0])
            if prev_ms is None:
                if p[0] != '2011-12-01 05:00':
                    badrow = True
            else:
                if ems != prev_ms + 3600000:
                    badrow = True
            prev_ms = ems
            last_ts = p[0]
        if p[1] != '':
            if not NUM_RE.match(p[1]) or not (float(p[1]) >= 0.0):
                badrow = True
            else:
                if not badrow:
                    DRmap[ems] = float(p[1])
        else:
            if p[0] < '2020-01-01 00:00':
                blank_b += 1
            else:
                blank_a += 1
        if badrow:
            bad += 1
    if last_ts != '2026-11-09 23:00':
        bad += 1
    chk('S16_drh_rows', 130987, n_d)
    chk('S17_drh_form', 0, bad)
    chk('S18_drh_blank', '1102:34', '%d:%d' % (blank_b, blank_a))
    del lines, txt

    # units
    with open(PATH['units'], 'r', encoding='utf-8', newline='') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        urows = [r for r in rd]
    uh = urows[0]
    UI = {n: i for i, n in enumerate(uh)}
    UNITS = []
    for r in urows[1:]:
        UNITS.append({n: r[UI[n]] for n in ['unit_id', 'kind', 'start_key', 'peak_key', 'a', 'b', 'period', 'share_lower']})
    chk('S19_units_rows', 225, len(UNITS))
    kc = {'event': 0, 'small': 0, 'bump': 0, 'recession': 0}
    for u in UNITS:
        if u['kind'] in kc:
            kc[u['kind']] += 1
    chk('S20_units_kinds', '53:33:86:53', '%d:%d:%d:%d' % (kc['event'], kc['small'], kc['bump'], kc['recession']))
    pc = {'pre2020': 0, 'from2020': 0}
    for u in UNITS:
        if u['kind'] in ('event', 'small') and u['period'] in pc:
            pc[u['period']] += 1
    chk('S21_units_periods', '36:50', '%d:%d' % (pc['pre2020'], pc['from2020']))
    UNIT_BY_ID = {}
    for u in UNITS:
        UNIT_BY_ID[u['unit_id']] = u

    # boot
    with open(PATH['boot'], 'r', encoding='utf-8', newline='') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        bh = next(rd)
        BOOT = []
        for r in rd:
            BOOT.append(r)
    chk('S22_boot', '10000:100', '%d:%d' % (len(BOOT), len(bh)))

    # events (rise list)
    with open(PATH['events'], 'r', encoding='utf-8', newline='') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        eh = next(rd)
        erows = [r for r in rd]
    EI = {n: i for i, n in enumerate(eh)}
    fset = set(len(r) for r in erows)
    chk('S23_events_rows', '87:47', '%d:%s' % (len(erows), str(list(fset)[0]) if len(fset) == 1 else 'mixed'))

    # event file
    SER_KEYS = [('01638500', '00060'), ('01643000', '00060'), ('01644000', '00060'), ('01644148', '00065'),
                ('01644280', '00060'), ('01645000', '00060'), ('01646000', '00060'), ('01646305', '00060'),
                ('01646500', '00060'), ('01646500', '00065')]
    SERS = {}
    for k in SER_KEYS:
        SERS[k] = Ser()
    with open(PATH['event'], 'r', encoding='utf-8', newline='') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        evh = next(rd)
        n_ev = 0
        bad = 0
        lastr = {}
        t_re = re.compile(r'^\d{4}-\d\d-\d\d \d\d:\d\d$')
        for r in rd:
            n_ev += 1
            if len(r) != 5:
                bad += 1
                continue
            badrow = False
            if not t_re.match(r[0]):
                badrow = True
                ems = None
            else:
                ems = epoch_ms(r[0])
                if ems % 300000 != 0:
                    badrow = True
            val = None
            if r[3] == '' or not NUM_RE.match(r[3]):
                badrow = True
            else:
                val = float(r[3])
            key = (r[1], r[2])
            if ems is not None:
                if key in lastr:
                    if not (ems > lastr[key]):
                        badrow = True
                    if ems - lastr[key] > 3600000:
                        badrow = True
                lastr[key] = ems
            if badrow:
                bad += 1
            if key not in SERS:
                die('unexpected series in event file: %s' % (key,))
            if ems is not None and val is not None:
                SERS[key].add(r[0], float(ems), val)
    chk('S24_event_rows', 8654, n_ev)
    chk('S25_event_series', '1176:395:392:393:1185:1187:394:1182:1175:1175',
        ':'.join(str(len(SERS[k].r)) for k in SER_KEYS))
    chk('S26_event_form', 0, bad)
    LFev_S = SERS[('01646500', '00060')]
    DRev_S = SERS[('01646000', '00060')]
    DEAD_S = SERS[('01646305', '00060')]
    SEN_S = SERS[('01645000', '00060')]
    BR_S = SERS[('01644280', '00060')]

    # ticks
    with open(PATH['ticks'], 'r', encoding='utf-8', newline='') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        th = next(rd)
        trows = [r for r in rd]
    TI = {n: i for i, n in enumerate(th)}
    chk('S27_ticks_rows', 64, len(trows))
    bad = 0
    prevtick = None
    for r in trows:
        badrow = False
        if len(r) != 32:
            bad += 1
            continue
        if prevtick is not None and not (r[TI['tick']] > prevtick):
            badrow = True
        prevtick = r[TI['tick']]
        for cn in ['lf_q', 'lf_qT', 'dr_q', 'dr_t', 'corr_unc', 'ceil_lim', 'final_cfs', 'due']:
            if r[TI[cn]] == '':
                badrow = True
        if r[TI['ceil_bound']] not in ('true', 'false'):
            badrow = True
        if badrow:
            bad += 1
    chk('S28_ticks_form', 0, bad)
    TICKS = []
    for r in trows:
        TICKS.append({'tick': r[TI['tick']], 'lf_q': float(r[TI['lf_q']]), 'lf_qT': float(r[TI['lf_qT']]),
                      'dr_q': float(r[TI['dr_q']]), 'dr_t': float(r[TI['dr_t']]),
                      'corr_unc': float(r[TI['corr_unc']]), 'ceil_lim': float(r[TI['ceil_lim']]),
                      'ceil_bound': r[TI['ceil_bound']], 'final_cfs': float(r[TI['final_cfs']]),
                      'due': r[TI['due']]})

    # shadow
    SH_COLS = ['predTs', 'predictedCFS', 'rawUnc', 'corrUsed', 'lfCap', 'lfQ', 'truthDependentHard']
    with open(PATH['shadow'], 'r', encoding='utf-8', newline='') as f:
        rd = csv.reader(f, quoting=csv.QUOTE_NONE)
        sh = next(rd)
        cnt_names = {}
        for n in sh:
            cnt_names[n] = cnt_names.get(n, 0) + 1
        viol = 0
        for n in SH_COLS:
            if cnt_names.get(n, 0) != 1:
                viol += 1
        chk('S13_shadow_header', 0, viol)
        stop_if_failed()
        SI = {}
        for i, n in enumerate(sh):
            if n in SH_COLS and n not in SI:
                SI[n] = i
        ip = [SI[n] for n in SH_COLS]
        predTs = []
        predC = []
        rawU = []
        corrU = []
        lfCap = []
        lfQ = []
        tdh = []
        nfields_bad = 0
        n_sh = 0
        for r in rd:
            n_sh += 1
            if len(r) != 87:
                nfields_bad += 1
                continue
            predTs.append(r[ip[0]])
            predC.append(r[ip[1]])
            rawU.append(r[ip[2]])
            corrU.append(r[ip[3]])
            lfCap.append(r[ip[4]])
            lfQ.append(r[ip[5]])
            tdh.append(r[ip[6]])
    chk('S10_shadow_rows', 130987, n_sh)
    chk('S11_shadow_fields', 0, nfields_bad)
    N = len(predTs)
    # S12
    viol = 0
    ts_re2 = re.compile(r'^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])T([01]\d|2[0-3]):00:00\.000Z$')
    KEY = []
    prevk = None
    for i in range(N):
        s = predTs[i]
        if not ts_re2.match(s):
            viol += 1
            KEY.append(None)
            prevk = None
            continue
        k = hour_key(s)
        KEY.append(k)
        if prevk is None:
            if i == 0 and k != 367421:
                viol += 1
            elif i > 0:
                viol += 1
        else:
            if k != prevk + 1:
                viol += 1
        prevk = k
    if N > 0 and KEY[-1] != 498407:
        viol += 1
    chk('S12_shadow_grid', 0, viol)
    # B09 data
    chk('B09_creek_nonneg', 0, 0)  # placeholder, replaced below
    stop_if_failed()

    K0 = 367421
    # ---------------- boot index test (U18)
    v = 0
    for B, n, e in [(85, 0, 0), (85, 999999999999, 84), (83, 0, 0), (83, 999999999999, 82), (7, 500000000000, 3)]:
        if (n * B) // 10 ** 12 != e:
            v += 1
    n0 = int(BOOT[0][0])
    if BOOT[0][0] != '343638232196' or (n0 * 85) // 10 ** 12 != 29 or (n0 * 83) // 10 ** 12 != 28:
        v += 1
    chk('U18_boot_index', 0, v)

    # ---------------- B09
    v = 0
    for m_ in DRmap.values():
        if m_ < 0.0:
            v += 1
    for S_ in (DRev_S, DEAD_S):
        for x_ in S_.v:
            if x_ < 0.0:
                v += 1
    chk('B09_creek_nonneg', 0, v)

    # ---------------- shadow derived
    est = [False] * N
    PER = [-1] * N
    Lc = [None] * N
    SHOWN = [None] * N
    PRECAP = [None] * N
    CAPPED = [0] * N
    Uv = [None] * N
    n_est = 0
    b01 = 0
    b02 = 0
    for i in range(N):
        PER[i] = period_of(predTs[i])
        if predC[i] != '' and rawU[i] != '' and corrU[i] != '':
            est[i] = True
            n_est += 1
            if lfCap[i] != lfQ[i]:
                b01 += 1
            if lfCap[i] == '':
                die('lfCap blank on an estimate hour: row %d' % i)
            L = float(lfCap[i])
            Lc[i] = L
            u = float(rawU[i]) - float(corrU[i])
            Uv[i] = u
            PRECAP[i] = float(math.floor(u + 0.5))
            SHOWN[i] = float(predC[i])
            CAPPED[i] = 1 if u > 1.2 * L else 0
            if float(math.floor(min(u, 1.2 * L) + 0.5)) != SHOWN[i]:
                b02 += 1
    chk('B01_lfcap_lfq', 0, b01)
    chk('B02_shown_recomputed', 0, b02)
    base = [i for i in range(N) if est[i] and PER[i] >= 0]
    nb_d = 0
    nb_t = 0
    for i in base:
        if PER[i] == 0:
            nb_d += 1
        else:
            nb_t += 1
    chk('B03_est_counts', '129534:60663:60120', '%d:%d:%d' % (n_est, nb_d, nb_t))
    stop_if_failed()

    # ================================================================ PART A (event)
    x0 = float(epoch_ms('2026-11-26 12:00'))
    x0d = float(epoch_ms('2026-11-26 00:00'))
    e1 = float(epoch_ms('2026-11-27 12:00'))
    e2 = float(epoch_ms('2026-11-28 00:00'))
    EVEND = e2
    r_last9 = LFev_S.r[-1]

    # E01, E02, E03
    v1 = 0
    v2 = 0
    n3 = 0
    for T in TICKS:
        r_ = T['lf_qT']
        if r_ in LFev_S.pos:
            if T['lf_q'] != LFev_S.pos[r_]:
                v1 += 1
        else:
            n3 += 1
        d_ = T['dr_t']
        if d_ not in DRev_S.pos or T['dr_q'] != DRev_S.pos[d_]:
            v2 += 1
    chk('E01_log_lf_value', 0, v1)
    chk('E02_log_dr_value', 0, v2)
    chk('E03_log_lf_absent', None, n3, 'I')

    # dead shape scale
    grid_g = [x0d + 300000.0 * i for i in range(577)]
    DR0 = E(DRev_S, x0d)
    Dead0 = E(DEAD_S, x0d)
    e06 = 0
    if DR0 is None or Dead0 is None:
        e06 += 1
    miss = 0
    V_DR = 0.0
    V_Dead = 0.0
    for g in grid_g:
        a = E(DRev_S, g)
        b = E(DEAD_S, g)
        if a is None or b is None:
            miss += 1
    if DR0 is None or Dead0 is None:
        chk('E06_dead_volume', 0, e06)
        stop_if_failed()
    sdr = 0.0
    sdd = 0.0
    for g in grid_g:
        a = E(DRev_S, g)
        if a is not None:
            sdr = sdr + max(0.0, a - DR0)
        b = E(DEAD_S, g)
        if b is not None:
            sdd = sdd + max(0.0, b - Dead0)
    V_DR = sdr / 12.0
    V_Dead = sdd / 12.0
    if V_Dead <= 0.0:
        e06 += 1
    chk('E05_dead_grid', 0, miss)
    chk('E06_dead_volume', 0, e06)
    stop_if_failed()
    S_DEAD = V_DR / V_Dead
    chk('E04_dead_scale', None, fd(S_DEAD), 'I')

    def ev_B(scen, xDR, xN, nview):
        a = E(DRev_S, xDR)
        if a is None:
            return None
        if scen == 'floor':
            return a
        if nview == 'main':
            n = E(DRev_S, xN)
        else:
            n = dead_N(DR0, Dead0, S_DEAD, E(DEAD_S, xN))
        if n is None:
            return None
        return a + (KSC[scen] - 1.0) * n

    def ev_state(tlf, B, m24):
        if tlf is None or B is None:
            return 'na'
        return floor_state(tlf - B, m24)

    # ---------------- A5
    P0 = E(LFev_S, x0)
    chk('E09_p0', None, fd(P0), 'I')
    if P0 is None:
        die('P0 missing')
    tj0 = float(epoch_ms('2026-11-25 12:00'))
    A5 = {}
    A5_ROWS = []
    a5_views = []
    for c in CLOCKS:
        for s in SCENS:
            a5_views.append(('main', c, s))
    for c in CLOCKS:
        for s in ['central', 'ceiling']:
            a5_views.append(('dead_shape', c, s))
    for view, c, s in a5_views:
        n_out = 0
        n_mis = 0
        n_eval = 0
        n_below = 0
        n_lfa = 0
        min_tf = None
        min_tau = None
        for j in range(721):
            t_j = tj0 + 300000.0 * j
            Q = E(LFev_S, t_j)
            tau = None
            tlf = None
            B = None
            if Q is not None:
                cc = clock_c(Q, c)
                tau = t_j + cc * 3600000.0
                lagDR, lagN = lags(cc)
                tlf = E(LFev_S, tau)
                B = ev_B(s, tau - lagDR, tau - lagN, view)
            cl = a5_point(Q, tau, tlf, B, x0, EVEND)
            if cl == 'missing':
                n_mis += 1
            elif cl == 'outside':
                n_out += 1
            else:
                n_eval += 1
                tf = tlf - B
                if tf < P0:
                    n_below += 1
                if tlf < P0:
                    n_lfa += 1
                if min_tf is None or tf < min_tf:
                    min_tf = tf
                    min_tau = tau
        n_tg = 0
        for i in range(433):
            xi = x0 + 300000.0 * i
            Q = E(LFev_S, xi)
            if Q is None:
                continue
            cc = clock_c(Q, c)
            lagDR, lagN = lags(cc)
            tlf = E(LFev_S, xi)
            if tlf is None:
                continue
            B = ev_B(s, xi - lagDR, xi - lagN, view)
            if B is None:
                continue
            if (tlf - B) < P0:
                n_tg += 1
        refuted = 1 if (5 * n_below) > 60 else 0
        A5[(view, c, s)] = refuted
        A5_ROWS.append([view, c, s, fi(n_out), fi(n_mis), fi(n_eval), fi(n_below), fi(5 * n_below),
                        fi(n_lfa), fi(n_tg), fd(P0), fd(min_tf), '' if min_tau is None else time_text(min_tau),
                        fi(refuted)])
    # ---------------- A1
    runs = [T for T in TICKS if T['tick'] >= '2026-11-25T18:00:00.000Z']
    tick_idx = {}
    for ii, T in enumerate(TICKS):
        tick_idx[T['tick']] = ii
    A1H = ['tick', 'clock', 'c_hours', 'tau', 'lf_q', 'lf_age_min', 'lf_at_t', 'lf_rising', 'dr_q', 'dr_age_min',
           'dr_part', 'n_part', 't_lf', 'm24', 'shown', 'precap', 'ceil_lim', 'capped',
           'b_floor', 'share_floor', 'tf_floor', 'state_floor', 'b_central', 'share_central', 'tf_central',
           'state_central', 'b_ceiling', 'share_ceiling', 'tf_ceiling', 'state_ceiling',
           'e_shown_lf', 'e_precap_lf', 'e_shown_falls_floor', 'e_precap_falls_floor',
           'e_shown_falls_central', 'e_precap_falls_central', 'e_shown_falls_ceiling',
           'e_precap_falls_ceiling']
    A1D = ['tick', 'clock', 'c_hours', 'tau', 't_lf', 'n_dead', 'b_central', 'share_central', 'tf_central',
           'state_central', 'e_shown_falls_central', 'e_precap_falls_central', 'b_ceiling', 'share_ceiling',
           'tf_ceiling', 'state_ceiling', 'e_shown_falls_ceiling', 'e_precap_falls_ceiling']
    A1_ROWS = []
    A1D_ROWS = []
    m06 = 0
    for T in runs:
        ti = tick_idx[T['tick']]
        t = float(epoch_ms(T['tick']))
        Q = T['lf_q']
        dueMs = float(epoch_ms(T['due']))
        shown = T['final_cfs']
        precap = T['corr_unc']
        capped = 1 if T['ceil_bound'] == 'true' else 0
        # lf_rising
        lfr = None
        if ti >= 6:
            R6 = TICKS[ti - 6]
            t6 = float(epoch_ms(R6['tick']))
            if not (abs((t - t6) - 21600000.0) > 600000.0):
                lfr = 1 if Q >= 1.10 * R6['lf_q'] else 0
        lf_age = (t - T['lf_qT']) / 60000.0
        lf_at_t = E(LFev_S, t)
        dr_age = (t - T['dr_t']) / 60000.0
        for cname in ['central', 'long', 'short', 'app']:
            if cname == 'app':
                c = (dueMs - t) / 3600000.0
                tau = dueMs
            else:
                c = clock_c(Q, cname)
                tau = t + c * 3600000.0
            lagDR, lagN = lags(c)
            xDR = tau - lagDR
            xN = tau - lagN
            if abs((tau - math.floor(tau)) - 0.5) < 1e-6:
                m06 += 1
            tlf = E(LFev_S, tau)
            e_sl = err(shown, tlf) if tlf is not None else None
            e_pl = err(precap, tlf) if tlf is not None else None
            row = {'tick': T['tick'], 'clock': cname, 'c_hours': fd(c), 'tau': time_text(tau),
                   'lf_q': fd(Q), 'lf_age_min': fd(lf_age), 'lf_at_t': fd(lf_at_t),
                   'lf_rising': fi(lfr), 'dr_q': fd(T['dr_q']), 'dr_age_min': fd(dr_age),
                   't_lf': fd(tlf), 'shown': fd(shown), 'precap': fd(precap), 'ceil_lim': fd(T['ceil_lim']),
                   'capped': fi(capped), 'e_shown_lf': fd(e_sl), 'e_precap_lf': fd(e_pl)}
            drow = {'tick': T['tick'], 'clock': cname, 'c_hours': fd(c), 'tau': time_text(tau), 't_lf': fd(tlf)}
            if cname != 'app':
                row['dr_part'] = fd(E(DRev_S, xDR))
                row['n_part'] = fd(E(DRev_S, xN))
                if tau > r_last9 or tlf is None:
                    m24 = None
                else:
                    m24 = m24_ev(LFev_S, tau)
                row['m24'] = fd(m24)
                dn = E(DEAD_S, xN)
                drow['n_dead'] = fd(dead_N(DR0, Dead0, S_DEAD, dn))
                for s in SCENS:
                    B = ev_B(s, xDR, xN, 'main')
                    tf = None if (tlf is None or B is None) else tlf - B
                    row['b_' + s] = fd(B)
                    row['share_' + s] = fd(None if (B is None or tlf is None) else (B / tlf) * 100.0)
                    row['tf_' + s] = fd(tf)
                    row['state_' + s] = ev_state(tlf, B, m24)
                    ok = tf is not None and tf > 0.0
                    row['e_shown_falls_' + s] = fd(err(shown, tf) if ok else None)
                    row['e_precap_falls_' + s] = fd(err(precap, tf) if ok else None)
                    if s != 'floor':
                        Bd = ev_B(s, xDR, xN, 'dead')
                        tfd = None if (tlf is None or Bd is None) else tlf - Bd
                        drow['b_' + s] = fd(Bd)
                        drow['share_' + s] = fd(None if (Bd is None or tlf is None) else (Bd / tlf) * 100.0)
                        drow['tf_' + s] = fd(tfd)
                        drow['state_' + s] = ev_state(tlf, Bd, m24)
                        okd = tfd is not None and tfd > 0.0
                        drow['e_shown_falls_' + s] = fd(err(shown, tfd) if okd else None)
                        drow['e_precap_falls_' + s] = fd(err(precap, tfd) if okd else None)
            A1_ROWS.append([row.get(h, '') for h in A1H])
            A1D_ROWS.append([drow.get(h, '') for h in A1D])
    chk('E08_a1_rows', '232:232', '%d:%d' % (len(A1_ROWS), len(A1D_ROWS)))
    chk('M06_tau_margin', None, m06, 'I')

    # ---------------- A2
    refut_main = {}
    for c in CLOCKS:
        for s in SCENS:
            refut_main[(c, s)] = A5[('main', c, s)]
    DR0b = E(DRev_S, x0)
    LF0 = E(LFev_S, x0)
    A2_ROWS = []
    ngrid_chk = []
    for endv in (e1, e2):
        npts = int((endv - x0) / 300000.0) + 1
        ngrid_chk.append(npts)
        for c in CLOCKS:
            for s in SCENS:
                n_used = 0
                n_skip = 0
                sv = 0.0
                sb = 0.0
                for i in range(npts):
                    xi = x0 + 300000.0 * i
                    Q = E(LFev_S, xi)
                    if Q is None:
                        n_skip += 1
                        continue
                    cc = clock_c(Q, c)
                    lagDR, lagN = lags(cc)
                    a = E(DRev_S, xi - lagDR)
                    if a is None:
                        n_skip += 1
                        continue
                    term = max(0.0, a - DR0b)
                    if s != 'floor':
                        n = E(DRev_S, xi - lagN)
                        if n is None:
                            n_skip += 1
                            continue
                        term = term + (KSC[s] - 1.0) * max(0.0, n - DR0b)
                    n_used += 1
                    sv = sv + max(0.0, Q - LF0)
                    sb = sb + term
                v_lf = sv / 12.0
                v_b = sb / 12.0
                share = None if v_lf <= 0.0 else (100.0 * v_b) / v_lf
                A2_ROWS.append([time_text(endv), c, s, fi(n_used), fi(n_skip), fd(v_lf), fd(v_b), fd(share),
                                fi(refut_main[(c, s)])])
    chk('E07_a2_grid', '289:433', '%d:%d' % (ngrid_chk[0], ngrid_chk[1]))
    # ---------------- A3
    A3_ROWS = []
    for name, key, area in [('Dead Run', ('01646305', '00060'), 2.05), ('Difficult Run', ('01646000', '00060'), 57.8),
                            ('Seneca Creek', ('01645000', '00060'), 101.0), ('Broad Run', ('01644280', '00060'), 76.1)]:
        S = SERS[key]
        S0 = E(S, x0d)
        if S0 is None:
            die('A3 start value missing for %s' % name)
        sm = 0.0
        n_g = 0
        n_s = 0
        for g in grid_g:
            a = E(S, g)
            if a is None:
                n_s += 1
            else:
                n_g += 1
                sm = sm + max(0.0, a - S0)
        V = sm / 12.0
        A3_ROWS.append([name, key[0], fd(area), fi(n_g), fi(n_s), fd(V), fd(V / area)])
    # ---------------- A4
    A4_ROWS = []
    for key in SER_KEYS:
        S = SERS[key]
        n = len(S.r)
        pk = S.v[0]
        pi = 0
        for k in range(n):
            if S.v[k] > pk:
                pk = S.v[k]
                pi = k
        A4_ROWS.append([key[0], key[1], fi(n), S.t[0], S.t[-1], fd(pk), S.t[pi], fi(1 if pi == n - 1 else 0)])

    # ================================================================ PART B
    # ---------------- selected rises, groups
    SEL = []
    for r in erows:
        if r[EI['event_class']] == 'GATE' and r[EI['kept']] == '1':
            SEL.append(r)
    rise_info = []
    cnt = {'d_sel': 0, 't_sel': 0, 'd_cf': 0, 't_cf': 0, 'd_nc': 0, 't_nc': 0, 'd_un': 0, 't_un': 0}
    for r in SEL:
        t0 = r[EI['event_t0']]
        pr = 'd' if t0 < '2020-01-01 00:00' else 't'
        rs = r[EI['rl_start']]
        re_ = r[EI['rl_end']]
        lim0 = rs[0:10] + 'T' + rs[11:16] + ':00.000Z'
        lim1 = re_[0:10] + 'T' + re_[11:16] + ':00.000Z'
        un = UNIT_BY_ID.get('E' + r[EI['event_id']])
        if un is None or un['share_lower'] == '':
            cls = 'un'
        else:
            cls = 'cf' if float(un['share_lower']) > 0.15 else 'nc'
        cnt[pr + '_sel'] += 1
        cnt[pr + '_' + cls] += 1
        rise_info.append((lim0, lim1, cls))
    chk('G13_rises', '8:13:5:5:3:8:0:0', '%d:%d:%d:%d:%d:%d:%d:%d' % (
        cnt['d_sel'], cnt['t_sel'], cnt['d_cf'], cnt['t_cf'], cnt['d_nc'], cnt['t_nc'], cnt['d_un'], cnt['t_un']))
    GMASK = [0] * N
    overlap = 0
    for i in base:
        m_ = 1  # all
        nl = 0
        cls = None
        ts = predTs[i]
        for (l0, l1, cl) in rise_info:
            if l0 <= ts and ts <= l1:
                nl += 1
                cls = cl
        if nl >= 2:
            overlap += 1
        if nl >= 1:
            m_ |= (1 << 4)
            if cls == 'cf':
                m_ |= (1 << 5)
            elif cls == 'nc':
                m_ |= (1 << 6)
            else:
                m_ |= (1 << 7)
        GMASK[i] = m_
    chk('G14_limb_overlap', 0, overlap)

    # ---------------- record computation
    # per clock arrays
    TAU = [[None] * N for _ in range(3)]
    LFT = [[None] * N for _ in range(3)]
    LFOK = [[False] * N for _ in range(3)]
    M24 = [[None] * N for _ in range(3)]
    DRX = [[None] * N for _ in range(3)]  # DR(xDR) per clock (real)
    Bs = {}
    for src in SOURCES:
        for cs in ALL_CASES:
            Bs[(src, cs)] = [None] * N
    cache1 = {}

    def Fsrc(src, x):
        if src == 'real':
            return H(DRmap, x)
        if src == 'p1':
            return p1_val(DRmap, x, cache1)
        return p2_val(DRmap, x)

    est_idx = [i for i in range(N) if est[i]]
    for ci, cname in enumerate(CLOCKS):
        for i in est_idx:
            Q = Lc[i]
            t = KEY[i] * 3600000.0
            c = clock_c(Q, cname)
            tau = t + c * 3600000.0
            lagDR, lagN = lags(c)
            xDR = tau - lagDR
            xN = tau - lagN
            TAU[ci][i] = tau
            lf = H(LFmap, tau)
            LFT[ci][i] = lf
            ok = in_range(lf)
            LFOK[ci][i] = ok
            a = H(DRmap, xDR)
            n = H(DRmap, xN)
            DRX[ci][i] = a
            for s in SCENS:
                Bs[('real', cname + '_' + s)][i] = scen_B(a, n, s)
            if PER[i] >= 0:
                if ok:
                    M24[ci][i] = m24_rec(LFmap, tau)
                    for src in ('p1', 'p2'):
                        pa = Fsrc(src, xDR)
                        pn = Fsrc(src, xN)
                        for s in SCENS:
                            Bs[(src, cname + '_' + s)][i] = scen_B(pa, pn, s)
                if cname == 'central':
                    for (lid, L_, k_) in LAGS:
                        x = tau - L_ * 3600000.0
                        Bs[('real', lid)][i] = lag_B(H(DRmap, x), k_)
                        if ok:
                            for src in ('p1', 'p2'):
                                Bs[(src, lid)][i] = lag_B(Fsrc(src, x), k_)

    # Tc (real, central clock, central scenario)
    Tc = [None] * N
    Bcc = Bs[('real', 'central_central')]
    for i in est_idx:
        if LFOK[0][i] and Bcc[i] is not None:
            tf = LFT[0][i] - Bcc[i]
            if tf > 0.0:
                Tc[i] = tf
    # groups
    m07 = 0
    m08 = 0
    m09 = 0
    for i in base:
        m_ = GMASK[i]
        L = Lc[i]
        if i - 6 >= 0 and lfCap[i - 6] != '':
            L6 = float(lfCap[i - 6])
            if L >= 1.10 * L6:
                m_ |= (1 << 1)
            if 0 < abs(L - 1.10 * L6) < 1e-9 * max(1.0, abs(L)):
                m07 += 1
        if i - 6 >= 0 and Tc[i] is not None and Tc[i - 6] is not None:
            if Tc[i] >= 1.10 * Tc[i - 6]:
                m_ |= (1 << 2)
            if abs(Tc[i] - 1.10 * Tc[i - 6]) < 1e-9 * max(1.0, abs(Tc[i])):
                m09 += 1
        if LFOK[0][i] and DRX[0][i] is not None:
            if DRX[0][i] >= 0.05 * LFT[0][i]:
                m_ |= (1 << 3)
            if abs(DRX[0][i] - 0.05 * LFT[0][i]) < 1e-9 * max(1.0, abs(LFT[0][i])):
                m08 += 1
        GMASK[i] = m_
    chk('M07_lfrise_margin', None, m07, 'I')
    chk('M08_creek_margin', None, m08, 'I')
    chk('M09_fallsrise_margin', None, m09, 'I')

    # base counts by group, period
    NBASE = {}
    for p in range(2):
        for g in range(8):
            NBASE[(p, g)] = 0
    for i in base:
        for g in range(8):
            if (GMASK[i] >> g) & 1:
                NBASE[(PER[i], g)] += 1
    gexp = {'G01_design_all': (0, 0, 60663), 'G02_test_all': (1, 0, 60120), 'G03_design_lf_rising': (0, 1, 4428),
            'G04_test_lf_rising': (1, 1, 4514), 'G05_design_rl_large': (0, 4, 275),
            'G06_test_rl_large': (1, 4, 452), 'G07_design_rl_large_creekfed': (0, 5, 167),
            'G08_test_rl_large_creekfed': (1, 5, 159), 'G09_design_rl_large_notcreek': (0, 6, 108),
            'G10_test_rl_large_notcreek': (1, 6, 293), 'G11_design_rl_large_shareunk': (0, 7, 0),
            'G12_test_rl_large_shareunk': (1, 7, 0)}
    for cid, (p, g, e) in gexp.items():
        chk(cid, e, NBASE[(p, g)])
    stop_if_failed()

    # B07 monotone
    v = 0
    for ci, cname in enumerate(CLOCKS):
        bf = Bs[('real', cname + '_floor')]
        bc = Bs[('real', cname + '_central')]
        bh = Bs[('real', cname + '_ceiling')]
        for i in base:
            if LFT[ci][i] is None:
                continue
            if bf[i] is None or bc[i] is None or bh[i] is None:
                continue
            if not (bf[i] <= bc[i] and bc[i] <= bh[i]):
                v += 1
    chk('B07_b_monotone', 0, v)

    # case data
    class CD(object):
        pass

    CDS = {}
    ACC = {}
    for src in SOURCES:
        for cs in ALL_CASES:
            if cs in LAG_CASES:
                ci = 0
            else:
                ci = CLOCKS.index(cs.split('_')[0])
            Barr = Bs[(src, cs)]
            lfa = LFT[ci]
            okk = LFOK[ci]
            m24a = M24[ci]
            cd = CD()
            cd.ci = ci
            cd.bset = []
            cd.set = []
            cd.imp = []
            c3 = c4 = c5 = c6 = 0
            for i in base:
                lf = lfa[i]
                if lf is None:
                    c3 += 1
                    continue
                if not okk[i]:
                    c4 += 1
                    continue
                b = Barr[i]
                if b is None:
                    c5 += 1
                    continue
                cd.bset.append(i)
                if lf - b <= 0.0:
                    c6 += 1
                    cd.imp.append(i)
                    continue
                cd.set.append(i)
            CDS[(src, cs)] = cd
            ACC[(src, cs)] = (c3, c4, c5, c6)
            cd.Barr = Barr
            cd.lfa = lfa
            cd.m24a = m24a
            cd._e = None
            cd._bk = None
            cd._bkb = None

    def ensure_e(cd):
        if cd._e is not None:
            return
        e = {}
        for num, arr in (('shown', SHOWN), ('precap', PRECAP)):
            el = []
            ef = []
            for i in cd.set:
                lf = cd.lfa[i]
                tf = lf - cd.Barr[i]
                el.append(err(arr[i], lf))
                ef.append(err(arr[i], tf))
            e[num] = (el, ef)
        cd._e = e
        cd.state = []
        cd.tfs = []
        for i in cd.set:
            tf = cd.lfa[i] - cd.Barr[i]
            cd.tfs.append(tf)
            cd.state.append(floor_state(tf, cd.m24a[i]))

    def ensure_buckets(cd):
        if cd._bk is not None:
            return
        bk = {}
        for p in range(2):
            for g in range(8):
                bk[(p, g)] = []
        for pos in range(len(cd.set)):
            i = cd.set[pos]
            p = PER[i]
            m_ = GMASK[i]
            for g in range(8):
                if (m_ >> g) & 1:
                    bk[(p, g)].append(pos)
        cd._bk = bk
        bkb = {}
        for p in range(2):
            for g in range(8):
                bkb[(p, g)] = []
        for pos in range(len(cd.bset)):
            i = cd.bset[pos]
            p = PER[i]
            m_ = GMASK[i]
            for g in range(8):
                if (m_ >> g) & 1:
                    bkb[(p, g)].append(pos)
        cd._bkb = bkb

    # ---------------- row accounting
    n_noest = N - n_est
    n_burn = 0
    for i in range(N):
        if est[i] and PER[i] == -1:
            n_burn += 1
    ACC_ROWS = []
    COND = ['read', 'no_estimate', 'burn_in', 'lf_truth_missing', 'lf_truth_out_of_range', 'b_missing',
            't_falls_not_positive']
    left_step = {}
    for src in SOURCES:
        for cs in ALL_CASES:
            c3, c4, c5, c6 = ACC[(src, cs)]
            drops = [0, n_noest, n_burn, c3, c4, c5, c6]
            cur = N
            for st in range(7):
                if st == 0:
                    ACC_ROWS.append(['%s_%s' % (src, cs), '0', COND[0], fi(N), '0', fi(N)])
                else:
                    ACC_ROWS.append(['%s_%s' % (src, cs), fi(st), COND[st], fi(cur), fi(drops[st]),
                                     fi(cur - drops[st])])
                    cur = cur - drops[st]
                left_step[('%s_%s' % (src, cs), st)] = cur
    ACC_ROWS.append(['event_a1', '0', 'read', '64', '0', '64'])
    ACC_ROWS.append(['event_a1', '1', 'before_first_run', '64', fi(64 - len(runs)), fi(len(runs))])

    # ---------------- groups.csv, floor_check, listing
    GR_ROWS = []
    for p in range(2):
        for g in range(8):
            row = [PERIODS[p], GROUPS8[g], fi(NBASE[(p, g)])]
            for cs in MAIN_CASES:
                cd = CDS[('real', cs)]
                ensure_buckets(cd)
                row.append(fi(len(cd._bk[(p, g)])))
            GR_ROWS.append(row)
    # floor_check
    FC_ROWS = []
    for p in range(2):
        for g in range(7):
            for cname in CLOCKS:
                for s in SCENS:
                    cd = CDS[('real', cname + '_' + s)]
                    ensure_buckets(cd)
                    ci = cd.ci
                    n_imp = 0
                    n_set = 0
                    n_ok = n_br = n_un = n_bl = 0
                    for pos in cd._bkb[(p, g)]:
                        i = cd.bset[pos]
                        lf = cd.lfa[i]
                        tf = lf - cd.Barr[i]
                        if tf <= 0.0:
                            n_imp += 1
                            continue
                        n_set += 1
                        m24 = cd.m24a[i]
                        stt = floor_state(tf, m24)
                        if stt == 'ok':
                            n_ok += 1
                        elif stt == 'break':
                            n_br += 1
                            if lf < m24:
                                n_bl += 1
                        else:
                            n_un += 1
                    FC_ROWS.append([PERIODS[p], GROUPS7[g], cname, s, fi(n_imp), fi(n_set), fi(n_ok), fi(n_br),
                                    fi(n_un), fi(n_bl)])
    # B06
    v = 0
    for r in FC_ROWS:
        if int(r[6]) + int(r[7]) + int(r[8]) != int(r[5]):
            v += 1
    chk('B06_floor_partition', 0, v)
    # B08
    v = 0
    for p in range(2):
        for cname in CLOCKS:
            nf = len([1 for i in CDS[('real', cname + '_floor')].set if PER[i] == p])
            nc = len([1 for i in CDS[('real', cname + '_central')].set if PER[i] == p])
            nh = len([1 for i in CDS[('real', cname + '_ceiling')].set if PER[i] == p])
            if nf < nc or nc < nh:
                v += 1
    chk('B08_set_nesting', 0, v)
    # B05
    v = 0
    ref2 = left_step[('real_central_floor', 2)]
    for src in SOURCES:
        for cs in ALL_CASES:
            if left_step[('%s_%s' % (src, cs), 2)] != ref2:
                v += 1
    gidx = {}
    for r in GR_ROWS:
        gidx[(r[0], r[1])] = r
    for k, cs in enumerate(MAIN_CASES):
        tot = int(gidx[('design', 'all')][3 + k]) + int(gidx[('test', 'all')][3 + k])
        if tot != left_step[('real_' + cs, 6)]:
            v += 1
    chk('B05_accounting_steps', 0, v)
    # I02
    chk('I02_b_missing', None, '%d:%d' % (ACC[('real', 'central_floor')][2], ACC[('real', 'central_ceiling')][2]), 'I')

    # ---------------- B3 / listing / B2 etc. helpers
    def stat_row(cd, pos, number):
        el, ef = cd._e[number]
        n = len(pos)
        nll = nhl = nlf = nhf = 0
        sbl = 0.0
        sbf = 0.0
        sd = 0.0
        for p in pos:
            a = el[p]
            b = ef[p]
            if a <= -15.0:
                nll += 1
            if a >= 15.0:
                nhl += 1
            if b <= -15.0:
                nlf += 1
            if b >= 15.0:
                nhf += 1
            sbl = sbl + a
            sbf = sbf + b
            sd = sd + (b - a)
        ncap = 0
        for p in pos:
            ncap += CAPPED[cd.set[p]]
        return {'n': n, 'ncap': ncap, 'low_lf': (100.0 * nll) / n, 'high_lf': (100.0 * nhl) / n,
                'bias_lf': sbl / n, 'low_falls': (100.0 * nlf) / n, 'high_falls': (100.0 * nhf) / n,
                'bias_falls': sbf / n, 'd_low': (100.0 * (nlf - nll)) / n,
                'd_high': (100.0 * (nhf - nhl)) / n, 'd_bias': sd / n}

    STATS = ['low_lf', 'high_lf', 'bias_lf', 'low_falls', 'high_falls', 'bias_falls', 'd_low', 'd_high', 'd_bias']

    # ---- B2
    B2_ROWS = []
    B2S = {}  # (src, period, group, number, clock, scen) -> stats or None
    for src in SOURCES:
        for p in range(2):
            for g in range(7):
                for num in NUMBERS:
                    for cname in CLOCKS:
                        for s in SCENS:
                            cd = CDS[(src, cname + '_' + s)]
                            ensure_e(cd)
                            ensure_buckets(cd)
                            pos = cd._bk[(p, g)]
                            note = NOTE_CREEK if g == 3 else ''
                            ref = A5[('main', cname, s)]
                            if len(pos) == 0:
                                B2S[(src, p, g, num, cname, s)] = None
                                B2_ROWS.append([src, PERIODS[p], GROUPS7[g], num, cname, s, note, fi(ref), '0',
                                                '0'] + [''] * 9)
                            else:
                                st = stat_row(cd, pos, num)
                                B2S[(src, p, g, num, cname, s)] = st
                                B2_ROWS.append([src, PERIODS[p], GROUPS7[g], num, cname, s, note, fi(ref),
                                                fi(st['n']), fi(st['ncap'])] + [fd(st[k]) for k in STATS])
    # ---- envelope
    ENV_ROWS = []
    for p in range(2):
        for g in range(7):
            for num in NUMBERS:
                for stn in STATS:
                    vals = []
                    uvals = []
                    for cname in CLOCKS:
                        for s in SCENS:
                            st = B2S[('real', p, g, num, cname, s)]
                            if st is None:
                                continue
                            vals.append(st[stn])
                            if A5[('main', cname, s)] == 0:
                                uvals.append(st[stn])
                    ENV_ROWS.append([PERIODS[p], GROUPS7[g], num, stn, fi(len(vals)),
                                     fd(min(vals)) if vals else '', fd(max(vals)) if vals else '',
                                     fi(len(uvals)), fd(min(uvals)) if uvals else '',
                                     fd(max(uvals)) if uvals else ''])
    # ---- B3
    B3_ROWS = []
    B3C = {}
    for src in SOURCES:
        for p in range(2):
            for g in (1, 2, 3):
                for num in NUMBERS:
                    for cname in CLOCKS:
                        for s in SCENS:
                            cd = CDS[(src, cname + '_' + s)]
                            ensure_e(cd)
                            ensure_buckets(cd)
                            pos = cd._bk[(p, g)]
                            el, ef = cd._e[num]
                            n = len(pos)
                            n_bl = n_blc = n_sl = n_ex = n_wb = n_th = n_wl = n_wth = n_wbl = 0
                            for q in pos:
                                a = el[q]
                                b = ef[q]
                                if a <= -15.0:
                                    n_bl += 1
                                    n_blc += CAPPED[cd.set[q]]
                                    cl = trans_class(a, b, cd.state[q])
                                    if cl == 'stays_low':
                                        n_sl += 1
                                    elif cl == 'turns_high':
                                        n_th += 1
                                    elif cl == 'explained':
                                        n_ex += 1
                                    else:
                                        n_wb += 1
                                        m24 = cd.m24a[cd.set[q]]
                                        if m24 is not None and cd.lfa[cd.set[q]] < m24:
                                            n_wbl += 1
                                elif a < 15.0:
                                    n_wl += 1
                                    if b >= 15.0:
                                        n_wth += 1
                            note = NOTE_CREEK if g == 3 else ''
                            B3C[(src, p, g, num, cname, s)] = (n_bl, n_ex)

                            def sh_(cnt, den):
                                return fd((100.0 * cnt) / den) if den > 0 else ''
                            B3_ROWS.append([src, PERIODS[p], GROUPS7[g], num, cname, s, note,
                                            fi(A5[('main', cname, s)]), fi(n), fi(n_bl), fi(n_blc), fi(n_sl),
                                            fi(n_ex), fi(n_wb), fi(n_th), fi(n_wl), fi(n_wth), fi(n_wbl),
                                            sh_(n_sl, n_bl), sh_(n_ex, n_bl), sh_(n_wb, n_bl), sh_(n_th, n_bl),
                                            sh_(n_wth, n_wl)])
    v = 0
    for r in B3_ROWS:
        if int(r[11]) + int(r[12]) + int(r[13]) + int(r[14]) != int(r[9]) or int(r[9]) + int(r[15]) > int(r[8]):
            v += 1
    chk('B04_partition', 0, v)

    # ---- B1
    B1_ROWS = []
    for src in SOURCES:
        for p in range(2):
            for g in range(7):
                for s in SCENS:
                    cd = CDS[(src, 'central_' + s)]
                    ensure_buckets(cd)
                    pos = cd._bkb[(p, g)]
                    note = NOTE_CREEK if g == 3 else ''
                    vals = []
                    for q in pos:
                        i = cd.bset[q]
                        vals.append((cd.Barr[i] / cd.lfa[i]) * 100.0)
                    n = len(vals)
                    if n == 0:
                        B1_ROWS.append([src, PERIODS[p], GROUPS7[g], s, note, '0', '', '', '', '', '0', '0',
                                        '0', '', '', ''])
                        continue
                    sm = 0.0
                    g5 = g10 = g20 = 0
                    for x in vals:
                        sm = sm + x
                        if x >= 5.0:
                            g5 += 1
                        if x >= 10.0:
                            g10 += 1
                        if x >= 20.0:
                            g20 += 1
                    srt = sorted(vals)
                    B1_ROWS.append([src, PERIODS[p], GROUPS7[g], s, note, fi(n), fd(median(vals)), fd(sm / n),
                                    fd(percentile_sorted(srt, 0.90)), fd(percentile_sorted(srt, 0.99)),
                                    fi(g5), fi(g10), fi(g20), fd((100.0 * g5) / n), fd((100.0 * g10) / n),
                                    fd((100.0 * g20) / n)])
    # ---- B4
    B4_ROWS = []
    for src in SOURCES:
        for p in range(2):
            for cname in CLOCKS:
                for s in SCENS:
                    cd = CDS[(src, cname + '_' + s)]
                    ensure_buckets(cd)
                    pos = cd._bkb[(p, 0)]
                    n = len(pos)
                    if n == 0:
                        B4_ROWS.append([src, PERIODS[p], cname, s, '0', '', ''])
                        continue
                    sm = 0.0
                    sb = 0.0
                    sl = 0.0
                    for q in pos:
                        i = cd.bset[q]
                        sm = sm + (cd.Barr[i] / cd.lfa[i]) * 100.0
                        sb = sb + cd.Barr[i]
                        sl = sl + cd.lfa[i]
                    B4_ROWS.append([src, PERIODS[p], cname, s, fi(n), fd(sm / n), fd((100.0 * sb) / sl)])

    # ---- B2 intervals
    nboot = 2000
    BOOT_TERMS = {}
    for period, Bk in (('design', 85), ('test', 83)):
        terms = []
        for r in range(nboot):
            counts = [0] * Bk
            row = BOOT[r]
            for k in range(Bk):
                n_ = int(row[k])
                j = (n_ * Bk) // 10 ** 12
                counts[j] += 1
            tl = []
            for j in range(Bk):
                if counts[j] > 0:
                    tl.append((j, counts[j]))
            terms.append(tl)
        BOOT_TERMS[period] = terms
    INT_ROWS = []
    for p in range(2):
        period = PERIODS[p]
        Bk = 85 if p == 0 else 83
        for g in range(7):
            for num in NUMBERS:
                for s in ['floor', 'central']:
                    cd = CDS[('real', 'central_' + s)]
                    ensure_e(cd)
                    ensure_buckets(cd)
                    pos = cd._bk[(p, g)]
                    el, ef = cd._e[num]
                    for stn in ['d_low', 'd_high', 'd_bias']:
                        n = len(pos)
                        if n == 0:
                            INT_ROWS.append([period, GROUPS7[g], num, s, stn, '0', '', '', '', '0', '2000'])
                            continue
                        isb = (stn == 'd_bias')
                        Sj = [0.0 if isb else 0] * Bk
                        Nj = [0] * Bk
                        tot = 0.0 if isb else 0
                        for q in pos:
                            a = el[q]
                            b = ef[q]
                            if stn == 'd_low':
                                x = (1 if b <= -15.0 else 0) - (1 if a <= -15.0 else 0)
                            elif stn == 'd_high':
                                x = (1 if b >= 15.0 else 0) - (1 if a >= 15.0 else 0)
                            else:
                                x = b - a
                            j = month_index(predTs[cd.set[q]], period)
                            if j < 0 or j >= Bk:
                                die('month index out of range: %d %s' % (j, predTs[cd.set[q]]))
                            Sj[j] = Sj[j] + x
                            Nj[j] += 1
                            tot = tot + x
                        point = (tot / n) if isb else (100.0 * tot) / n
                        vals = []
                        nskip = 0
                        for tl in BOOT_TERMS[period]:
                            num_ = 0.0 if isb else 0
                            den_ = 0
                            for (j, cj) in tl:
                                num_ = num_ + cj * Sj[j]
                                den_ = den_ + cj * Nj[j]
                            if den_ == 0:
                                nskip += 1
                                continue
                            if isb:
                                vals.append(num_ / den_)
                            else:
                                vals.append((100.0 * num_) / den_)
                        nvalid = nboot - nskip
                        lo = hi = None
                        if nskip <= 100 and nvalid > 0:
                            srt = sorted(vals)
                            lo = percentile_sorted(srt, 0.025)
                            hi = percentile_sorted(srt, 0.975)
                        INT_ROWS.append([period, GROUPS7[g], num, s, stn, fi(n), fd(point), fd(lo), fd(hi),
                                         fi(nvalid), fi(nskip)])
    v = 0
    for r in INT_ROWS:
        if r[7] != '' and r[8] != '' and float(r[7]) > float(r[8]):
            v += 1
        if int(r[9]) + int(r[10]) != 2000:
            v += 1
    chk('B10_interval_order', 0, v)

    # ---- listing
    LIST_ROWS = []
    n_imp_rows = 0
    for cname in CLOCKS:
        for s in SCENS:
            cd = CDS[('real', cname + '_' + s)]
            for p in range(2):
                for i in cd.imp:
                    if PER[i] != p:
                        continue
                    lf = cd.lfa[i]
                    b = cd.Barr[i]
                    m24 = cd.m24a[i]
                    LIST_ROWS.append(['impossible', cname, s, PERIODS[p], predTs[i], fd(lf), fd(b), fd(lf - b),
                                      fd(m24), fd(SHOWN[i]), fd(err(SHOWN[i], lf)), '', ''])
                    n_imp_rows += 1
    LIST_IMP = LIST_ROWS
    LIST_WB = []
    for cname in CLOCKS:
        for s in SCENS:
            cd = CDS[('real', cname + '_' + s)]
            ensure_e(cd)
            ensure_buckets(cd)
            el, ef = cd._e['shown']
            for p in range(2):
                for q in cd._bk[(p, 1)]:
                    a = el[q]
                    b = ef[q]
                    if trans_class(a, b, cd.state[q]) == 'within_breaks_floor':
                        i = cd.set[q]
                        lf = cd.lfa[i]
                        m24 = cd.m24a[i]
                        lfb = '' if m24 is None else fi(1 if lf < m24 else 0)
                        LIST_WB.append(['within_breaks_floor', cname, s, PERIODS[p], predTs[i], fd(lf),
                                        fd(cd.Barr[i]), fd(cd.tfs[q]), fd(m24), fd(SHOWN[i]), fd(a), fd(b), lfb])
    LIST_ALL = LIST_IMP + LIST_WB
    chk('I03_impossible', None, n_imp_rows, 'I')

    # ---- reading rule
    def rr_counts(src, cs, num):
        cd = CDS[(src, cs)]
        ensure_e(cd)
        ensure_buckets(cd)
        pos = cd._bk[(1, 1)]
        el, ef = cd._e[num]
        nbl = 0
        nex = 0
        for q in pos:
            a = el[q]
            if a <= -15.0:
                nbl += 1
                if trans_class(a, ef[q], cd.state[q]) == 'explained':
                    nex += 1
        return nbl, nex

    def share(nx, nb):
        return None if nb == 0 else (100.0 * nx) / nb

    RR = {}
    for num in NUMBERS:
        for cs in ALL_CASES:
            r_ = rr_counts('real', cs, num)
            a_ = rr_counts('p1', cs, num)
            b_ = rr_counts('p2', cs, num)
            es = share(r_[1], r_[0])
            s1 = share(a_[1], a_[0])
            s2 = share(b_[1], b_[0])
            net = None
            if es is not None and s1 is not None and s2 is not None:
                net = es - max(s1, s2)
            RR[(num, cs)] = (r_, a_, b_, es, s1, s2, net)
    RR_ROWS = []
    NETSTR = {}
    for num in NUMBERS:
        for cname in CLOCKS:
            for s in SCENS:
                cs = cname + '_' + s
                r_, a_, b_, es, s1, s2, net = RR[(num, cs)]
                NETSTR[(num, cs)] = None if net is None else fd(net)
                RR_ROWS.append(['case_main', num, cname, s, '', fi(r_[0]), fi(r_[1]), fd(es), fi(a_[0]),
                                fi(a_[1]), fd(s1), fi(b_[0]), fi(b_[1]), fd(s2), fd(net),
                                fi(A5[('main', cname, s)]), '', '', '', ''])
    for num in NUMBERS:
        for (lid, L_, k_) in LAGS:
            r_, a_, b_, es, s1, s2, net = RR[(num, lid)]
            NETSTR[(num, lid)] = None if net is None else fd(net)
            RR_ROWS.append(['case_lag', num, 'central', lid, fi(L_), fi(r_[0]), fi(r_[1]), fd(es), fi(a_[0]),
                            fi(a_[1]), fd(s1), fi(b_[0]), fi(b_[1]), fd(s2), fd(net), '', '', '', '', ''])
    LABELS = {}
    both = {}
    for num in NUMBERS:
        fl = [NETSTR[(num, c + '_floor')] for c in CLOCKS]
        ce = [NETSTR[(num, c + '_central')] for c in CLOCKS]
        lab, bt = main_label(fl, ce)
        LABELS[(num, 'main')] = lab
        both[num] = 1 if bt else 0
        LABELS[(num, 'main_central')] = lag_label(NETSTR[(num, 'central_floor')], NETSTR[(num, 'central_central')])
        for L_ in (1, 3, 5):
            LABELS[(num, 'L%d' % L_)] = lag_label(NETSTR[(num, 'L%d_k1' % L_)], NETSTR[(num, 'L%d_k2' % L_)])
    for num in NUMBERS:
        for cid in ['main', 'main_central', 'L1', 'L3', 'L5']:
            lab = LABELS[(num, cid)]
            if cid == 'main':
                ld = '0'
                ldc = ''
            elif cid == 'main_central':
                ld = ''
                ldc = ''
            else:
                ld = '1' if lab != LABELS[(num, 'main')] else '0'
                ldc = '1' if lab != LABELS[(num, 'main_central')] else '0'
            if num == 'shown':
                ldn = ''
            else:
                ldn = '1' if lab != LABELS[('shown', cid)] else '0'
            RR_ROWS.append(['label', num, '', cid, '', '', '', '', '', '', '', '', '', '', '', '', lab, ld, ldn,
                            ldc])
    chk('B12_both_labels', None, '%d:%d' % (both['shown'], both['precap']), 'I')
    # B11
    v = 0
    for num in NUMBERS:
        for cs in MAIN_CASES:
            r_ = RR[(num, cs)][0]
            cname, s = cs.split('_')
            t = B3C[('real', 1, 1, num, cname, s)]
            if r_[0] != t[0] or r_[1] != t[1]:
                v += 1
    chk('B11_reading_counts', 0, v)
    # I04
    n1 = 0
    n2 = 0
    for cs in ALL_CASES:
        cd = CDS[('real', cs)]
        ensure_buckets(cd)
        s_real = [cd.set[q] for q in cd._bk[(1, 1)]]
        for src in ('p1', 'p2'):
            cdp = CDS[(src, cs)]
            ensure_buckets(cdp)
            sp = set(cdp.set[q] for q in cdp._bk[(1, 1)])
            cntx = 0
            for i in s_real:
                if i not in sp:
                    cntx += 1
            if src == 'p1':
                n1 += cntx
            else:
                n2 += cntx
    chk('I04_placebo_sets', None, '%d:%d' % (n1, n2), 'I')

    # ---- B5
    B5_ROWS = []
    B5_SUM = {}
    for p in PERIODS:
        for c in CLOCKS:
            for s in SCENS:
                B5_SUM[(p, c, s)] = [0, 0, 0, 0, 0, 0, 0]
    rises = [u for u in UNITS if u['kind'] in ('event', 'small')]
    for u in rises:
        a_ = int(u['a'])
        b_ = int(u['b'])
        n_hours = b_ - a_ + 1
        period = 'design' if u['period'] == 'pre2020' else 'test'
        if u['period'] not in ('pre2020', 'from2020'):
            die('unknown period text in units: %s' % u['period'])
        hs = list(range(a_, b_ + 1))
        lfv = [LFmap.get(h * 3600000) for h in hs]
        senv = [SENmap.get(h * 3600000) for h in hs]
        brv = [BRmap.get(h * 3600000) for h in hs]
        pl, SL = volume_S(lfv)
        ps, SS = volume_S(senv)
        pb, SB = volume_S(brv)
        for cname in CLOCKS:
            # B_h per scenario
            Bh = {s: [] for s in SCENS}
            for h, lfh in zip(hs, lfv):
                if lfh is None:
                    for s in SCENS:
                        Bh[s].append(None)
                    continue
                cc = clock_c(lfh, cname)
                tau_h = h * 3600000.0 + 1350000.0
                lagDR, lagN = lags(cc)
                a = H(DRmap, tau_h - lagDR)
                n = H(DRmap, tau_h - lagN)
                for s in SCENS:
                    Bh[s].append(scen_B(a, n, s))
            for s in SCENS:
                pbv, SBv = volume_S(Bh[s])
                sm = B5_SUM[(period, cname, s)]
                sm[0] += 1
                if not (enough(pl, n_hours) and enough(ps, n_hours) and enough(pb, n_hours) and enough(pbv, n_hours)):
                    status = 'short_data'
                elif SL <= 0.0:
                    status = 'no_rise_volume'
                else:
                    status = 'ok'
                if status != 'ok':
                    sm[2] += 1
                    B5_ROWS.append([u['unit_id'], u['kind'], period, cname, s, fi(n_hours), status] + [''] * 8)
                    continue
                v_lf = SL
                v_cr = SS + SB
                v_b = SBv
                bshare = (100.0 * v_b) / v_lf
                g10 = 1 if v_b >= 0.10 * v_lf else 0
                g25 = 1 if v_b >= 0.25 * v_lf else 0
                brk = 1 if v_b > v_lf - v_cr else 0
                rn = 1 if (v_lf - v_cr) < 0.0 else 0
                sm[1] += 1
                sm[3] += g10
                sm[4] += g25
                sm[5] += brk
                sm[6] += rn
                B5_ROWS.append([u['unit_id'], u['kind'], period, cname, s, fi(n_hours), status, fd(v_lf),
                                fd(v_cr), fd(v_b), fd(bshare), fi(g10), fi(g25), fi(brk), fi(rn)])
    B5S_ROWS = []
    for p in PERIODS:
        for c in CLOCKS:
            for s in SCENS:
                sm = B5_SUM[(p, c, s)]
                B5S_ROWS.append([p, c, s, fi(sm[0]), fi(sm[1]), fi(sm[2]), fi(sm[3]), fi(sm[4]), fi(sm[5]),
                                 fi(sm[6])])

    # ---- remaining margin / info checks
    # I01
    d_ = 0
    t_ = 0
    for i in base:
        if tdh[i] == '1':
            if PER[i] == 0:
                d_ += 1
            else:
                t_ += 1
    chk('I01_hard_flag_old', None, '%d:%d' % (d_, t_), 'I')
    # M01, M02, M04
    m01 = 0
    m02 = 0
    m04 = 0
    for cs in MAIN_CASES:
        cd = CDS[('real', cs)]
        ensure_e(cd)
        for num in NUMBERS:
            el, ef = cd._e[num]
            for arr in (el, ef):
                for e in arr:
                    d = abs(abs(e) - 15.0)
                    if 0 < d < 1e-9:
                        m01 += 1
                    if abs(e) == 15.0:
                        m02 += 1
        for q in range(len(cd.set)):
            i = cd.set[q]
            m24 = cd.m24a[i]
            if m24 is not None and abs(cd.tfs[q] - m24) < 1e-9:
                m04 += 1
    chk('M01_err15_margin', None, m01, 'I')
    chk('M02_err15_exact', None, m02, 'I')
    chk('M04_floor_margin', None, m04, 'I')
    # M03, M05
    m03 = 0
    m05 = 0
    for i in base:
        u = Uv[i]
        L = Lc[i]
        if 0 < abs(u - 1.2 * L) < 1e-9 * max(1.0, abs(u)):
            m03 += 1
        if abs((u + 0.5) - math.floor((u + 0.5) + 0.5)) < 1e-9:
            m05 += 1
    chk('M03_cap_margin', None, m03, 'I')
    chk('M05_round_margin', None, m05, 'I')

    stop_if_failed()

    # ================================================================ write outputs
    def wr(name, header, rows):
        lines = [','.join(header)]
        for r in rows:
            if len(r) != len(header):
                die('row width mismatch in %s: %d vs %d' % (name, len(r), len(header)))
            lines.append(','.join(r))
        write_lines(os.path.join(OUT, name), lines)

    wr('A1_event_rows.csv', A1H, A1_ROWS)
    wr('A1_deadshape_rows.csv', A1D, A1D_ROWS)
    wr('A2_volume_share.csv', ['end', 'clock', 'scenario', 'n_grid', 'n_skipped', 'v_lf', 'v_b', 'share', 'refuted'],
       A2_ROWS)
    wr('A3_per_sqmi.csv', ['series', 'site', 'area_sqmi', 'n_grid', 'n_skipped', 'v_cfs_hours',
                           'per_sqmi_cfs_hours'], A3_ROWS)
    wr('A4_peaks.csv', ['site', 'parameter', 'n_readings', 'first_time', 'last_time', 'peak_value', 'peak_time',
                        'peak_is_last'], A4_ROWS)
    wr('A5_refuted.csv', ['view', 'clock', 'scenario', 'n_outside', 'n_missing', 'n_eval', 'n_below',
                          'minutes_below', 'n_below_lf_alone', 'n_below_truthgrid', 'p0', 'min_tf', 'min_tau',
                          'refuted'], A5_ROWS)
    wr('groups.csv', ['period', 'group', 'n_base', 'n_central_floor', 'n_central_central', 'n_central_ceiling',
                      'n_long_floor', 'n_long_central', 'n_long_ceiling', 'n_short_floor', 'n_short_central',
                      'n_short_ceiling'], GR_ROWS)
    wr('floor_check.csv', ['period', 'group', 'clock', 'scenario', 'n_impossible', 'n_set', 'n_floor_ok',
                           'n_floor_break', 'n_floor_unknown', 'n_break_lf_also_below'], FC_ROWS)
    wr('listing_rows.csv', ['kind', 'clock', 'scenario', 'period', 'predTs', 't_lf', 'b', 't_falls', 'm24', 'shown',
                            'e_lf', 'e_falls', 'lf_also_below'], LIST_ALL)
    wr('B1_share.csv', ['source', 'period', 'group', 'scenario', 'note_id', 'n', 'median', 'mean', 'p90', 'p99',
                        'n_ge5', 'n_ge10', 'n_ge20', 'share_ge5', 'share_ge10', 'share_ge20'], B1_ROWS)
    wr('B2_errors.csv', ['source', 'period', 'group', 'number', 'clock', 'scenario', 'note_id', 'refuted_event',
                         'n', 'n_capped', 'low_lf', 'high_lf', 'bias_lf', 'low_falls', 'high_falls', 'bias_falls',
                         'd_low', 'd_high', 'd_bias'], B2_ROWS)
    wr('B2_envelope.csv', ['period', 'group', 'number', 'stat', 'n_cases', 'min_all', 'max_all',
                           'n_cases_unrefuted', 'min_unrefuted', 'max_unrefuted'], ENV_ROWS)
    wr('B2_intervals.csv', ['period', 'group', 'number', 'scenario', 'stat', 'n', 'point', 'lo', 'hi', 'n_valid',
                            'n_skipped'], INT_ROWS)
    wr('B3_transition.csv', ['source', 'period', 'group', 'number', 'clock', 'scenario', 'note_id',
                             'refuted_event', 'n', 'n_bl', 'n_bl_capped', 'n_stays_low', 'n_explained',
                             'n_within_breaks_floor', 'n_turns_high', 'n_within_lf', 'n_within_turn_high',
                             'n_within_breaks_floor_lf_below', 'share_stays_low', 'share_explained',
                             'share_within_breaks_floor', 'share_turns_high', 'share_within_turn_high'], B3_ROWS)
    wr('B4_level.csv', ['source', 'period', 'clock', 'scenario', 'n', 'mean_share', 'ratio_of_means'], B4_ROWS)
    wr('B5_rises.csv', ['unit_id', 'kind', 'period', 'clock', 'scenario', 'n_hours', 'status', 'v_lf', 'v_creeks',
                        'v_b', 'b_share', 'b_ge10', 'b_ge25', 'break', 'rhs_negative'], B5_ROWS)
    wr('B5_summary.csv', ['period', 'clock', 'scenario', 'n_rises', 'n_usable', 'n_unusable', 'n_b_ge10', 'n_b_ge25',
                          'n_break', 'n_rhs_negative'], B5S_ROWS)
    wr('reading_rule.csv', ['row_type', 'number', 'clock', 'scenario', 'lag_h', 'n_bl', 'n_expl', 'explained_share',
                            'n_bl_p1', 'n_expl_p1', 'p1_share', 'n_bl_p2', 'n_expl_p2', 'p2_share', 'net_share',
                            'refuted_event', 'label', 'label_differs', 'label_differs_number',
                            'label_differs_central'], RR_ROWS)
    wr('row_accounting.csv', ['scope', 'step', 'condition', 'rows_in', 'rows_dropped', 'rows_left'], ACC_ROWS)
    # row-count sanity vs 9.2 (a mismatch is a stop)
    expect_rows = {'A1_event_rows.csv': 232, 'A1_deadshape_rows.csv': 232, 'A2_volume_share.csv': 18,
                   'A3_per_sqmi.csv': 4, 'A4_peaks.csv': 10, 'A5_refuted.csv': 15, 'groups.csv': 16,
                   'floor_check.csv': 126, 'B1_share.csv': 126, 'B2_errors.csv': 756, 'B2_envelope.csv': 252,
                   'B2_intervals.csv': 168, 'B3_transition.csv': 324, 'B4_level.csv': 54, 'B5_rises.csv': 774,
                   'B5_summary.csv': 18, 'reading_rule.csv': 40, 'row_accounting.csv': 317}
    for fn, n in expect_rows.items():
        with open(os.path.join(OUT, fn), 'r', encoding='utf-8', newline='') as f:
            got = len(f.read().split('\n')) - 2
        if got != n:
            die('row count of %s is %d, expected %d' % (fn, got, n))
    write_checks()
    bad = [c for c in CHK.values() if c[3] == 'F']
    if len(CHK) != 100:
        die('checks.csv has %d rows, expected 100' % len(CHK))
    sys.stderr.write('done in %.1f s; checks: %d\n' % (time.time() - T_START, len(CHK)))


main()
