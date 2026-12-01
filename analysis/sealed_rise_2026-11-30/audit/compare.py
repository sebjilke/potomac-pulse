# Part B: compare the auditor's tables (audit/) with the analysts' (py/).
import csv, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(BASE, 'audit'); P = os.path.join(BASE, 'py')
def rd(p): return list(csv.DictReader(open(p)))
mine = {}
for w, fn in (('main', 'runs_main.csv'), ('creek', 'runs_creek.csv')):
    for r in rd(os.path.join(A, fn)):
        mine[(w, r['hour'])] = r
theirs = {(r['window'], r['hour']): r for r in rd(os.path.join(P, 'runs.csv'))}
out = []
stats = {}
def cmpv(q, key, a, b):
    st = stats.setdefault(q, [0, 0, 0.0])
    if a == '' and b == '':
        st[0] += 1; return
    if a == '' or b == '':
        st[0] += 1; st[1] += 1; out.append('%s %s: mine %r theirs %r' % (q, key, a, b)); return
    d = abs(float(a) - float(b)); st[0] += 1
    if d > 1e-6:
        st[1] += 1; out.append('%s %s: mine %s theirs %s diff %g' % (q, key, a, b, d))
    st[2] = max(st[2], d)
pairs = [('P', 'P'), ('N', 'N'), ('cap', 'cap'), ('capped', 'capped'), ('L3', 'L3'), ('Y0', 'Y0'), ('Y1', 'Y1'), ('lag', 'lag'),
         ('S1', 'S1'), ('S2', 'S2'), ('k', 'k'), ('rho', 'rho'), ('YE', 'YE'), ('CEF', 'CEF'), ('C125', 'C125'), ('F0', 'F0'),
         ('c0', 'c0'), ('a', 'age_h'), ('central_T1', 'lf1_central'), ('long_T1', 'lf1_long'), ('short_T1', 'lf1_short')]
print('run keys mine', len(mine), 'theirs', len(theirs), 'only mine', set(mine) - set(theirs), 'only theirs', set(theirs) - set(mine))
for k in sorted(mine):
    m, t = mine[k], theirs[k]
    for a, b in pairs:
        cmpv(a, k, m[a], t[b])
    # rising flag
    mr = '1' if (m['L3'] != '' and float(m['L']) > float(m['L3'])) else '0'
    cmpv('rising', k, mr, t['rising'])
cells = rd(os.path.join(P, 'cells.csv'))
for c in cells:
    k = (c['window'], c['hour']); m = mine[k]; cl = c['clock']
    y = c['yardstick']
    cmpv('cell_y1', k + (c['cell'],), m[cl + '_T1'], c['y1'])
    cmpv('cell_D', k + (c['cell'],), m[cl + '_D'], c['D'])
    cmpv('cell_y2', k + (c['cell'],), m[cl + '_T2'], c['y2'])
    cmpv('cell_seen', k + (c['cell'],), m[cl + '_seen'], c['seen'])
    cmpv('cell_inset', k + (c['cell'],), m[cl + '_inset'], c['in_set'])
    T = float(m[cl + '_T1'] if y == '1' else m[cl + '_T2'])
    for X in ('P', 'N', 'Y0', 'Y1', 'YE', 'CEF', 'C125', 'F0'):
        cmpv('e_' + X, k + (c['cell'],), '%.6f' % ((float(m[X]) - T) / T * 100), c['e_' + X])
    if c['capped'] == '1':
        dp, dn = abs(float(m['P']) - T), abs(float(m['N']) - T)
        mine_near = 'P' if dp < dn else ('N' if dn < dp else 'tie')
        st = stats.setdefault('nearer', [0, 0, 0]); st[0] += 1
        out.append('nearer %s %s: mine %s theirs %s' % (k, c['cell'], mine_near, c['nearer'])) if False else None
        mb = '1' if T <= float(m['cap']) else '0'
        cmpv('at_or_below_cap', k + (c['cell'],), mb, c['at_or_below_cap'])
    if T > float(m['cap']):
        cmpv('excess', k + (c['cell'],), '%.6f' % (100 * (T - float(m['cap'])) / float(m['cap'])), c['excess_pct'])
    elif c['excess_pct'] != '':
        out.append('excess present theirs only %s %s %s' % (k, c['cell'], c['excess_pct']))
for q, (n, nd, mx) in stats.items():
    print('%-16s n=%5d diffs=%3d max=%g' % (q, n, nd, mx))
print('\n'.join(out[:80]))
print('distinct nearer values theirs:', sorted(set(c['nearer'] for c in cells)))
