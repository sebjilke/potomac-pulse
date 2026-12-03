#!/usr/bin/env python3
"""Independent recount of SUMMARY.md claims from source_samples.csv. Flow columns dropped on load.
Does not open samples/. Standard library only."""
import csv, os, sys, hashlib
from datetime import datetime, timezone
from collections import defaultdict, Counter

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(D, 'source_samples.csv')
OUT = os.path.join(D, 'check', 'recount_output.txt')
OUR, CTL = '4512772', '4710000'
KEYS = ['analysisAssimilation', 'shortRange', 'mediumRange', 'mediumRangeBlend', 'longRange']
lines = []
def p(*a):
    s = ' '.join(str(x) for x in a); lines.append(s); print(s)
def ts(s): return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)

raw = open(SRC, 'rb').read()
p('md5', hashlib.md5(raw).hexdigest())
with open(SRC, newline='', encoding='utf-8') as f:
    rd = csv.reader(f); head = next(rd)
    keep = [i for i, h in enumerate(head) if h not in ('first_flow', 'last_flow')]
    hk = [head[i] for i in keep]
    rows = [dict(zip(hk, [r[i] for i in keep])) for r in rd]
p('data lines', len(rows))

# A sample = one distinct sampled_utc stamp (one run of check_source.py).
stamps = sorted(set(r['sampled_utc'] for r in rows))
p('samples', len(stamps), 'first', stamps[0], 'last', stamps[-1],
  'days %.2f' % ((ts(stamps[-1]) - ts(stamps[0])).total_seconds() / 86400))
byk = defaultdict(list)
for r in rows: byk[(r['sampled_utc'], r['reach'])].append(r)

# state[(stamp,reach)]: 'failed:<note>' or dict key->list of part rows with data
state = {}
for s in stamps:
    for reach in (OUR, CTL):
        rs = byk.get((s, reach), [])
        notes = [r['note'] for r in rs if r['note'] not in ('', 'empty')]
        if not rs:
            state[(s, reach)] = 'failed:no line'
        elif notes:  # request failed or not JSON -> single line with that note
            assert len(rs) == 1, (s, reach)
            state[(s, reach)] = 'failed:' + notes[0]
        else:
            d = {k: [] for k in KEYS}
            for r in rs:
                if r['note'] == 'empty':
                    assert r['n_points'] == '0'
                else:
                    assert int(r['n_points']) > 0
                    d[r['series']].append(r)
            # each key appears once per sample (either empty or parts)
            assert set(r['series'] for r in rs) == set(KEYS), (s, reach)
            state[(s, reach)] = d
official_failed = [s for s in stamps if byk.get((s, 'BRKM2'))]
p('official request failed in', len(official_failed))

for reach in (OUR, CTL):
    f = [s for s in stamps if isinstance(state[(s, reach)], str)]
    p('reach', reach, 'answered', len(stamps) - len(f), 'failed', len(f))
    for s in f: p('   failed', s, state[(s, reach)])

ok = [s for s in stamps if not isinstance(state[(s, OUR)], str)]
def has(s, k, reach=OUR): return bool(state[(s, reach)][k])
p('\n== Presence, our reach, of', len(ok))
for k in KEYS: p(' ', k, sum(has(s, k) for s in ok))
med = [s for s in ok if has(s, 'mediumRange')]; bl = [s for s in ok if has(s, 'mediumRangeBlend')]
p('  medium without blend', len(set(med) - set(bl)), 'blend without medium', len(set(bl) - set(med)))
p('  medium AND long', sum(has(s, 'mediumRange') and has(s, 'longRange') for s in ok))
p('  medium-or-blend AND long', sum((has(s, 'mediumRange') or has(s, 'mediumRangeBlend')) and has(s, 'longRange') for s in ok))
p('  neither medium(-or-blend) nor long', sum(not (has(s, 'mediumRange') or has(s, 'mediumRangeBlend')) and not has(s, 'longRange') for s in ok))
lg = Counter()
for s in ok:
    if has(s, 'longRange'): lg['long'] += 1
    elif has(s, 'mediumRange') or has(s, 'mediumRangeBlend'): lg['medium/blend'] += 1
    elif has(s, 'shortRange'): lg['short'] += 1
    else: lg['nothing'] += 1
p('  longest series', dict(lg))
def ahead(s, k): return [float(r['last_hours_ahead']) for r in state[(s, OUR)][k]]
for k in KEYS:
    v = [a for s in ok if has(s, k) for a in ahead(s, k)]
    if v: p('  %s last_hours_ahead range over parts %.1f to %.1f' % (k, min(v), max(v)))
# max reach per sample for short
p('  short max ahead per sample', sorted(set(round(max(ahead(s, 'shortRange')), 1) for s in ok if has(s, 'shortRange'))))
le15 = [s for s in ok if not has(s, 'longRange') and not has(s, 'mediumRange') and not has(s, 'mediumRangeBlend')]
p('  samples where nothing reached beyond 15.x h (no 10d/blend/30d):', len(le15), 'of', len(ok), '= %.0f%%' % (100 * len(le15) / len(ok)))

p('\n== By hour, our reach (samples, analysis, short, medium, blend, long)')
for h in sorted(set(ts(s).hour for s in ok)):
    here = [s for s in ok if ts(s).hour == h]
    p('  %02d' % h, len(here), *[sum(has(s, k) for s in here) for k in KEYS], ' minutes:', sorted(ts(s).strftime('%d %H:%M') for s in here))

def runref(s, k):
    return sorted(set(r['reference_time'] for r in state[(s, OUR)][k]))
p('\n== Per-series detail, our reach')
for k in ['mediumRange', 'mediumRangeBlend', 'longRange']:
    ss = [s for s in ok if has(s, k)]
    p(' ', k, 'samples', len(ss))
    allrefs = set(); ages = []; nparts = []; runhours = Counter()
    for s in ss:
        refs = runref(s, k); allrefs.update(refs)
        if len(refs) > 1: p('    MULTI RUN', s, refs)
        age = (ts(s) - ts(refs[-1])).total_seconds() / 3600; ages.append(age)
        nparts.append(len(state[(s, OUR)][k])); runhours[ts(refs[-1]).hour] += 1
        p('    %s run %s age %.1f parts %d ahead %s pts %s' % (s, refs, age, len(state[(s, OUR)][k]),
          sorted(set(ahead(s, k))), sorted(set(r['n_points'] for r in state[(s, OUR)][k]))))
    p('    distinct runs', len(allrefs), sorted(allrefs))
    p('    run hours', dict(runhours), 'ages %.1f to %.1f' % (min(ages), max(ages)), 'parts', min(nparts), max(nparts))
    p('    part names', Counter(r['part'] for s in ss for r in state[(s, OUR)][k]))

p('\n== Hours 02 and 14 (10-day), hours 10/21/22 (30-day)')
s0214 = [s for s in ok if ts(s).hour in (2, 14)]
p('  02+14 samples', len(s0214), 'with medium', sum(has(s, 'mediumRange') for s in s0214))
for s in s0214: p('    ', s, 'medium' if has(s, 'mediumRange') else '-', 'blend' if has(s, 'mediumRangeBlend') else '-')
s1022 = [s for s in ok if ts(s).hour in (10, 21, 22)]
p('  10/21/22 samples', len(s1022), 'with long', sum(has(s, 'longRange') for s in s1022))
p('  medium outside 02/14:', [s for s in ok if has(s, 'mediumRange') and ts(s).hour not in (2, 14)])
p('  long outside 10/21/22:', [s for s in ok if has(s, 'longRange') and ts(s).hour not in (10, 21, 22)])
p('  hour 18:', [(s, has(s, 'mediumRange'), has(s, 'longRange')) for s in ok if ts(s).hour == 18])
p('  at :13 in hours 02/14:', [(s, has(s, 'mediumRange')) for s in s0214 if ts(s).minute == 13])
p('  not :13 in hours 02/14:', [(s, has(s, 'mediumRange')) for s in s0214 if ts(s).minute != 13])
# all samples by minute
p('  minute distribution all samples', Counter(ts(s).minute for s in stamps))
p('  any sample (whole series) whose run age in 8-10 h window but series absent:')
# runs seen by age: for each 10-day run seen, which samples had age 8-10.3 to it
for k in ['mediumRange', 'longRange']:
    refs = sorted(set(runref(s, k)[-1] for s in ok if has(s, k)))
    for rf in refs:
        win = [s for s in ok if 8.0 <= (ts(s) - ts(rf)).total_seconds() / 3600 <= 10.3]
        p('   ', k, rf, 'samples aged 8-10.3h:', [(s, has(s, k)) for s in win])

p('\n== Analysis run and age, short presence, our reach')
for s in ok:
    a = state[(s, OUR)]['analysisAssimilation']
    refs = sorted(set(r['reference_time'] for r in a))
    age = -max(float(r['last_hours_ahead']) for r in a)
    flag = ''
    if 2 <= ts(s).hour < 7: flag += ' NIGHT'
    if not has(s, 'shortRange'): flag += ' SHORT-EMPTY'
    p('  %s analysis run %s newest %.1f h old%s' % (s, refs, age, flag))
night = [s for s in ok if 2 <= ts(s).hour < 7]
late = [s for s in night if ts(s).hour >= 3]
def arun_h(s): return ts(sorted(set(r['reference_time'] for r in state[(s, OUR)]['analysisAssimilation']))[-1]).hour
p('  night samples', len(night), 'with 20:00 analysis run', sum(arun_h(s) == 20 for s in night),
  'outside night with 20:00 run', sum(arun_h(s) == 20 for s in ok if s not in night))
p('  03-07 samples', len(late), [s for s in late], 'short empty', sum(not has(s, 'shortRange') for s in late))
p('  03-07 analysis ages', [round(-max(float(r['last_hours_ahead']) for r in state[(s, OUR)]['analysisAssimilation']), 1) for s in late])
p('  03-07 anything ahead of now? ', [(s, [k for k in KEYS[1:] if has(s, k)]) for s in late])
p('  short empty samples', [s for s in ok if not has(s, 'shortRange')])
p('  ages of analysis all: min %.1f max %.1f' % (min(-max(float(r['last_hours_ahead']) for r in state[(s, OUR)]['analysisAssimilation']) for s in ok),
  max(-max(float(r['last_hours_ahead']) for r in state[(s, OUR)]['analysisAssimilation']) for s in ok)))

p('\n== Control reach agreement')
both = [s for s in stamps if not isinstance(state[(s, OUR)], str) and not isinstance(state[(s, CTL)], str)]
same = [s for s in both if [has(s, k) for k in KEYS] == [has(s, k, CTL) for k in KEYS]]
p('  both answered', len(both), 'same set of series with data', len(same))
for s in both:
    if s not in same: p('   differ', s, [k for k in KEYS if has(s, k) != has(s, k, CTL)])
same_long = [s for s in both if [has(s, k) for k in ('mediumRange','mediumRangeBlend','longRange')] == [has(s, k, CTL) for k in ('mediumRange','mediumRangeBlend','longRange')]]
p('  same on the three longer series only', len(same_long))

p('\n== Gaps between consecutive samples (any)')
g = [((ts(b) - ts(a)).total_seconds() / 3600, a, b) for a, b in zip(stamps, stamps[1:])]
for x in sorted(g, reverse=True)[:5]: p('  %.2f h %s -> %s' % x)
p('  within 1h of previous', sum(1 for x in g if x[0] < 1))
for s in stamps[:4]: p('  first stamps', s)
ga = [((ts(b) - ts(a)).total_seconds() / 3600, a, b) for a, b in zip(ok, ok[1:])]
for x in sorted(ga, reverse=True)[:3]: p('  answered-only gap %.2f h %s -> %s' % x)
p('  answered samples in hours 03-09 (3<=h<=9):', sum(3 <= ts(s).hour <= 9 for s in ok), ' 03-08 (h<9):', sum(3 <= ts(s).hour < 9 for s in ok))
p('  hours of all stamps', Counter(ts(s).hour for s in stamps))
p('  first evening 26 Nov samples', [(s, runref(s, 'longRange') if has(s, 'longRange') else None) for s in ok if s.startswith('2026-11-26')])

open(OUT, 'w').write('\n'.join(lines) + '\n')

# ---- Part 2: compare every line of sample_presence.csv with my own state (run after my numbers above)
SHORTN = {'analysisAssimilation': 'analysis', 'shortRange': 'short', 'mediumRange': 'medium',
          'mediumRangeBlend': 'blend', 'longRange': 'long'}
pres = list(csv.DictReader(open(os.path.join(D, 'sample_presence.csv'), newline='', encoding='utf-8')))
p('\n== sample_presence.csv lines', len(pres))
mism = 0; seen = set()
for r in pres:
    key = (r['sampled_utc'], r['reach']); seen.add(key)
    st = state.get(key)
    if st is None: p('  NOT IN MY DATA', key); mism += 1; continue
    if isinstance(st, str):
        if r['request'] != 'failed': p('  MISMATCH request', key); mism += 1
        continue
    if r['request'] != 'ok': p('  MISMATCH request', key); mism += 1; continue
    for k in KEYS:
        sn = SHORTN[k]; parts = st[k]
        exp_parts = len(parts)
        if int(r[sn + '_parts']) != exp_parts: p('  MISMATCH parts', key, k, r[sn + '_parts'], exp_parts); mism += 1
        if parts:
            amax = max(float(x['last_hours_ahead']) for x in parts)
            run = sorted(set(x['reference_time'] for x in parts))[-1]
            age = (ts(key[0]) - ts(run)).total_seconds() / 3600
            if r[sn + '_hours_ahead_max'] != '%.1f' % amax or r[sn + '_run'] != run or r[sn + '_run_age_h'] != '%.1f' % age:
                p('  MISMATCH detail', key, k, r[sn + '_hours_ahead_max'], r[sn + '_run'], r[sn + '_run_age_h'], '%.1f' % amax, run, '%.1f' % age); mism += 1
        else:
            if any(r[sn + x] for x in ('_hours_ahead_max', '_run', '_run_age_h')): p('  MISMATCH nonempty', key, k); mism += 1
expected = set((s, rr) for s in stamps for rr in (OUR, CTL))
p('  missing lines', len(expected - seen), 'extra', len(seen - expected), 'mismatches', mism)
open(OUT, 'w').write('\n'.join(lines) + '\n')
