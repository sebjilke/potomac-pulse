# Part C2: readings_rise.csv against the raw answers in data/raw/, by the plan's parse rule.
import json, glob, os, csv
from datetime import datetime, timezone
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csvrows = {}
for r in csv.DictReader(open(os.path.join(B, 'data', 'readings_rise.csv'))):
    csvrows.setdefault((r['site'], r['parameter']), []).append(r)
for p in sorted(glob.glob(os.path.join(B, 'data', 'raw', '*.json'))):
    d = json.load(open(p))
    ts = d['value']['timeSeries']
    site = ts[0]['sourceInfo']['siteCode'][0]['value']; par = ts[0]['variable']['variableCode'][0]['value']
    nodata = ts[0]['variable'].get('noDataValue')
    blocks = ts[0]['values']
    vals = blocks[0]['value']
    mine = []
    for v in vals:
        dt = datetime.fromisoformat(v['dateTime']).astimezone(timezone.utc)
        ms = int(round(dt.timestamp() * 1000))
        x = v['value']; q = v.get('qualifiers', [])
        try:
            fx = float(x); absent = (fx == -999999) or fx != fx
        except Exception:
            absent = True
        if 'Ice' in q or 'Eqp' in q: absent = True
        mine.append((dt.strftime('%Y-%m-%dT%H:%M:%SZ'), str(ms), '' if absent else x, x, ';'.join(q)))
    mine.sort(key=lambda z: int(z[1]))
    theirs = [(r['time_utc'], r['t_ms'], r['value'], r['value_raw'], r['qualifier']) for r in csvrows[(site, par)]]
    diffs = [(a, b) for a, b in zip(mine, theirs) if a != b]
    quals = sorted(set(z[4] for z in mine))
    print(os.path.basename(p), site, par, 'timeSeries', len(ts), 'blocks', len(blocks), 'raw n', len(vals), 'csv n', len(theirs),
          'diffs', len(diffs), 'absent', sum(1 for z in mine if z[2] == ''), 'quals', quals, 'noData', nodata,
          'first', mine[0][0], 'last', mine[-1][0], 'dup times', len(vals) - len(set(z[1] for z in mine)))
    tsec = sorted(int(z[1]) for z in mine); gaps = [(b - a) / 60000 for a, b in zip(tsec, tsec[1:]) if b - a > 15 * 60000]
    print('   gaps >15 min (minutes):', gaps[:20])
    for a, b in diffs[:5]: print('   ', a, b)
