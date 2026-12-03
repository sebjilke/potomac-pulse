#!/usr/bin/env python3
"""Source check (TODO A3r): tables for the closing summary.

Reads source_samples.csv (written by check_source.py) and writes
  - sample_presence.csv : one line per sample and reach (which series had data, how far ahead)
  - summary_tables.md   : the counts quoted in SUMMARY.md

It counts lines; it does not judge any forecast. The two flow columns (first_flow, last_flow) are
dropped when the file is read and are never used or printed. The raw answers under samples/ are not
opened.

Run from anywhere:   python3 -I analysis/forecast_source_check_2026-11-26/summarize_samples.py
Standard library only.
"""
import csv
import datetime
import os
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_IN = os.path.join(HERE, 'source_samples.csv')
CSV_OUT = os.path.join(HERE, 'sample_presence.csv')
MD_OUT = os.path.join(HERE, 'summary_tables.md')

OUR = '4512772'        # the reach the Little Falls gauge sits on
CONTROL = '4710000'    # Susquehanna at Harrisburg
GAUGE = 'BRKM2'        # a line with this "reach" means the official-forecast request failed
SERIES = ['analysisAssimilation', 'shortRange', 'mediumRange', 'mediumRangeBlend', 'longRange']
NAME = {'analysisAssimilation': 'analysis (current state)', 'shortRange': '18-hour series',
        'mediumRange': '10-day series', 'mediumRangeBlend': '10-day blend', 'longRange': '30-day series'}
SHORT = {'analysisAssimilation': 'analysis', 'shortRange': 'short', 'mediumRange': 'medium',
         'mediumRangeBlend': 'blend', 'longRange': 'long'}


def t(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))


def load():
    with open(CSV_IN, newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r.pop('first_flow', None)
        r.pop('last_flow', None)
    return rows


def build(rows):
    """samples[stamp][reach] = {'ok': bool, 'note': str, 'series': {key: None or dict}}"""
    samples = OrderedDict()
    for r in rows:
        samples.setdefault(r['sampled_utc'], {})
    for stamp in samples:
        for reach in (OUR, CONTROL):
            rs = [r for r in rows if r['sampled_utc'] == stamp and r['reach'] == reach]
            failed = [r for r in rs if r['series'] == '']
            if failed or not rs:
                samples[stamp][reach] = {'ok': False, 'note': failed[0]['note'] if failed else 'no line', 'series': {}}
                continue
            ser = {}
            for key in SERIES:
                parts = [r for r in rs if r['series'] == key and r['note'] != 'empty']
                if not parts:
                    ser[key] = None
                    continue
                ahead = [float(p['last_hours_ahead']) for p in parts]
                refs = sorted(set(p['reference_time'] for p in parts))
                ser[key] = {'n_parts': len(parts), 'parts': [p['part'] for p in parts],
                            'ahead_max': max(ahead), 'ahead_min': min(ahead), 'refs': refs,
                            'lag_h': (t(stamp) - t(refs[-1])).total_seconds() / 3600.0,
                            'points': sorted(set(int(p['n_points']) for p in parts))}
            samples[stamp][reach] = {'ok': True, 'note': '', 'series': ser}
        samples[stamp]['official_failed'] = any(
            r['sampled_utc'] == stamp and r['reach'] == GAUGE for r in rows)
    return samples


def write_presence(samples):
    head = ['sampled_utc', 'reach', 'request']
    for key in SERIES:
        s = SHORT[key]
        head += [s + '_parts', s + '_hours_ahead_max', s + '_run', s + '_run_age_h']
    with open(CSV_OUT, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        for stamp, d in samples.items():
            for reach in (OUR, CONTROL):
                x = d[reach]
                if not x['ok']:
                    w.writerow([stamp, reach, 'failed'] + [''] * (4 * len(SERIES)))
                    continue
                line = [stamp, reach, 'ok']
                for key in SERIES:
                    v = x['series'][key]
                    if v is None:
                        line += [0, '', '', '']
                    else:
                        line += [v['n_parts'], '%.1f' % v['ahead_max'], v['refs'][-1], '%.1f' % v['lag_h']]
                w.writerow(line)


def day_hm(stamp):
    d = t(stamp)
    return '%d %s %02d:%02d' % (d.day, d.strftime('%b'), d.hour, d.minute)


def cell(v):
    if v is None:
        return 'empty'
    if v['n_parts'] == 1:
        return '%.0f h' % v['ahead_max']
    if abs(v['ahead_max'] - v['ahead_min']) < 0.05:
        return '%d parts, %.0f h' % (v['n_parts'], v['ahead_max'])
    return '%d parts, %.0f to %.0f h' % (v['n_parts'], v['ahead_min'], v['ahead_max'])


def main():
    rows = load()
    samples = build(rows)
    write_presence(samples)
    stamps = list(samples)
    out = []

    # --- OVERVIEW
    out.append('<!-- OVERVIEW -->')
    first, last = t(stamps[0]), t(stamps[-1])
    out.append('| What | Count |')
    out.append('|---|---|')
    out.append('| Lines in `source_samples.csv` | %d |' % len(rows))
    out.append('| Samples | %d |' % len(stamps))
    out.append('| First sample (UTC) | %s |' % stamps[0])
    out.append('| Last sample (UTC) | %s |' % stamps[-1])
    out.append('| Days from first to last | %.1f |' % ((last - first).total_seconds() / 86400.0))
    for reach, label in ((OUR, 'our reach (4512772)'), (CONTROL, 'the control reach (4710000)')):
        ok = sum(1 for s in stamps if samples[s][reach]['ok'])
        out.append('| Samples with an answer for %s | %d |' % (label, ok))
        out.append('| Samples where the request for %s failed | %d |' % (label, len(stamps) - ok))
    out.append('| Samples where the official-forecast request failed | %d |' % sum(1 for s in stamps if samples[s]['official_failed']))
    gaps = [(t(b) - t(a)).total_seconds() / 3600.0 for a, b in zip(stamps, stamps[1:])]
    out.append('| Samples within one hour of the one before | %d |' % sum(1 for g in gaps if g < 1.0))
    out.append('| Longest gap between two samples (hours) | %.1f |' % max(gaps))
    out.append('| Gaps longer than 4.5 hours | %d |' % sum(1 for g in gaps if g > 4.5))
    out.append('')

    # --- PRESENCE by series, both reaches
    out.append('<!-- PRESENCE -->')
    out.append('| Series | Our reach: samples with data | of samples with an answer | Control reach: samples with data | of samples with an answer |')
    out.append('|---|---|---|---|---|')
    for key in SERIES:
        line = '| %s |' % NAME[key]
        for reach in (OUR, CONTROL):
            ok = [s for s in stamps if samples[s][reach]['ok']]
            has = [s for s in ok if samples[s][reach]['series'][key] is not None]
            line += ' %d | %d |' % (len(has), len(ok))
        out.append(line)
    out.append('')

    # --- COMBINATIONS, our reach
    out.append('<!-- COMBINATIONS (our reach) -->')
    ok = [s for s in stamps if samples[s][OUR]['ok']]
    combo = Counter()
    longest = Counter()
    for s in ok:
        ser = samples[s][OUR]['series']
        m, l = ser['mediumRange'] is not None, ser['longRange'] is not None
        combo['both' if m and l else '10-day only' if m else '30-day only' if l else 'neither'] += 1
        if l:
            longest['30-day series (about 710 h)'] += 1
        elif m:
            longest['10-day series or blend (about 230 h)'] += 1
        elif ser['shortRange'] is not None:
            longest['18-hour series (about 15 h)'] += 1
        else:
            longest['nothing ahead of now (analysis only)'] += 1
    out.append('| Which longer series had data | Samples (of %d) |' % len(ok))
    out.append('|---|---|')
    for k in ('10-day only', '30-day only', 'both', 'neither'):
        out.append('| %s | %d |' % (k, combo[k]))
    out.append('')
    out.append('| Longest series with data | Samples (of %d) |' % len(ok))
    out.append('|---|---|')
    for k in ('30-day series (about 710 h)', '10-day series or blend (about 230 h)', '18-hour series (about 15 h)', 'nothing ahead of now (analysis only)'):
        out.append('| %s | %d |' % (k, longest[k]))
    blend_diff = [s for s in ok if (samples[s][OUR]['series']['mediumRange'] is None) != (samples[s][OUR]['series']['mediumRangeBlend'] is None)]
    out.append('')
    out.append('Samples where the 10-day series and the 10-day blend were not both there or both empty: %d.' % len(blend_diff))
    out.append('')

    # --- BY HOUR OF DAY, our reach
    out.append('<!-- BY_HOUR (our reach) -->')
    out.append('| Sample taken in the hour (UTC) | Samples with an answer | analysis | 18-hour | 10-day | 10-day blend | 30-day |')
    out.append('|---|---|---|---|---|---|---|')
    hours = sorted(set(t(s).hour for s in ok))
    for h in hours:
        here = [s for s in ok if t(s).hour == h]
        line = '| %02d | %d |' % (h, len(here))
        for key in SERIES:
            line += ' %d |' % sum(1 for s in here if samples[s][OUR]['series'][key] is not None)
        out.append(line)
    out.append('')

    # --- RUNS seen, our reach
    out.append('<!-- RUNS (our reach) -->')
    out.append('| Series | Samples with data | Different model runs among them | Model runs seen, by their hour (UTC): count of samples | Age of the run when sampled, hours (least to most) | Hours ahead of its last point (least to most) | Parts (least to most) |')
    out.append('|---|---|---|---|---|---|---|')
    for key in SERIES:
        vs = [samples[s][OUR]['series'][key] for s in ok if samples[s][OUR]['series'][key] is not None]
        if not vs:
            out.append('| %s | 0 | 0 | | | | |' % NAME[key])
            continue
        runs = Counter(t(v['refs'][-1]).hour for v in vs)
        runs_txt = ', '.join('%02d: %d' % (h, runs[h]) for h in sorted(runs))
        more_refs = sum(1 for v in vs if len(v['refs']) > 1)
        lag = [v['lag_h'] for v in vs]
        amax = [v['ahead_max'] for v in vs]
        amin = [v['ahead_min'] for v in vs]
        parts = [v['n_parts'] for v in vs]
        out.append('| %s | %d | %d | %s%s | %.1f to %.1f | %.1f to %.1f | %d to %d |' % (
            NAME[key], len(vs), len(set(v['refs'][-1] for v in vs)), runs_txt,
            '' if not more_refs else ' (%d samples with parts from two runs)' % more_refs,
            min(lag), max(lag), min(amin), max(amax), min(parts), max(parts)))
    out.append('')

    # --- ANALYSIS AGE and SHORT missing, our reach
    out.append('<!-- AGE (our reach) -->')
    out.append('| Sample (UTC) | Newest analysis value, hours old | 18-hour series |')
    out.append('|---|---|---|')
    n_old = 0
    for s in ok:
        ser = samples[s][OUR]['series']
        a = ser['analysisAssimilation']
        age = -a['ahead_max'] if a else None
        short = ser['shortRange']
        if (age is not None and age > 3.0) or short is None:
            if age is not None and age > 3.0:
                n_old += 1
            out.append('| %s | %s | %s |' % (day_hm(s), '' if age is None else '%.1f' % age, 'empty' if short is None else 'there'))
    out.append('')
    ages = [-samples[s][OUR]['series']['analysisAssimilation']['ahead_max'] for s in ok if samples[s][OUR]['series']['analysisAssimilation']]
    out.append('Newest analysis value more than 3.0 hours old: %d of %d samples. Least %.1f, most %.1f hours old.' % (n_old, len(ages), min(ages), max(ages)))
    out.append('18-hour series empty: %d of %d samples.' % (sum(1 for s in ok if samples[s][OUR]['series']['shortRange'] is None), len(ok)))
    out.append('')

    # --- NIGHT: samples taken from 02:00 to before 07:00 UTC, our reach
    out.append('<!-- NIGHT (our reach) -->')
    night = [s for s in ok if 2 <= t(s).hour < 7]
    out.append('| Sample (UTC) | Analysis run it showed (UTC) | Newest analysis value, hours old | 18-hour series |')
    out.append('|---|---|---|---|')
    for s in night:
        ser = samples[s][OUR]['series']
        a = ser['analysisAssimilation']
        out.append('| %s | %s | %.1f | %s |' % (day_hm(s), day_hm(a['refs'][-1]), -a['ahead_max'], 'empty' if ser['shortRange'] is None else 'there'))
    out.append('')
    out.append('Samples from 02:00 to before 07:00 UTC: %d. Of them showing the analysis run of 20:00 UTC: %d. Samples outside those hours showing a 20:00 UTC analysis run: %d.' % (
        len(night),
        sum(1 for s in night if t(samples[s][OUR]['series']['analysisAssimilation']['refs'][-1]).hour == 20),
        sum(1 for s in ok if s not in night and t(samples[s][OUR]['series']['analysisAssimilation']['refs'][-1]).hour == 20)))
    late = [s for s in night if t(s).hour >= 3]
    out.append('Samples from 03:00 to before 07:00 UTC: %d. Of them with the 18-hour series empty: %d.' % (
        len(late), sum(1 for s in late if samples[s][OUR]['series']['shortRange'] is None)))
    out.append('')

    # --- AGREEMENT between the reaches
    out.append('<!-- AGREEMENT -->')
    both = [s for s in stamps if samples[s][OUR]['ok'] and samples[s][CONTROL]['ok']]
    diff = []
    for s in both:
        a = [samples[s][OUR]['series'][k] is not None for k in SERIES]
        b = [samples[s][CONTROL]['series'][k] is not None for k in SERIES]
        if a != b:
            diff.append((s, [SHORT[k] for k, x, y in zip(SERIES, a, b) if x != y]))
    out.append('Samples with an answer for both reaches: %d. Same series with data on both: %d. Different: %d.' % (len(both), len(both) - len(diff), len(diff)))
    for s, ks in diff:
        out.append('- %s: differs in %s' % (day_hm(s), ', '.join(ks)))
    out.append('')

    # --- FAILED requests
    out.append('<!-- FAILED -->')
    out.append('| Sample (UTC) | Reach | Note in the file |')
    out.append('|---|---|---|')
    for s in stamps:
        for reach in (OUR, CONTROL):
            if not samples[s][reach]['ok']:
                out.append('| %s | %s | %s |' % (day_hm(s), reach, samples[s][reach]['note']))
        if samples[s]['official_failed']:
            out.append('| %s | official forecast (BRKM2) | request failed |' % day_hm(s))
    out.append('')

    # --- PER SAMPLE, our reach
    out.append('<!-- PER_SAMPLE (our reach) -->')
    out.append('| Sample (UTC) | analysis, newest value | 18-hour | 10-day | 10-day blend | 30-day |')
    out.append('|---|---|---|---|---|---|')
    for s in stamps:
        x = samples[s][OUR]
        if not x['ok']:
            out.append('| %s | request failed | | | | |' % day_hm(s))
            continue
        ser = x['series']
        a = ser['analysisAssimilation']
        line = '| %s | %s |' % (day_hm(s), 'empty' if a is None else '%.1f h old' % (-a['ahead_max']))
        for key in SERIES[1:]:
            line += ' %s |' % cell(ser[key])
        out.append(line)
    out.append('')

    with open(MD_OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    print('written: sample_presence.csv (%d lines), summary_tables.md (%d lines)' % (2 * len(stamps) + 1, len(out)))


if __name__ == '__main__':
    main()
