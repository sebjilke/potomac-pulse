"""Model-free look at the cap's premise in the long hourly record.
Premise of the cap: flow at Great Falls at hour t <= 1.2 x the latest Little Falls reading.
Stand-in for Great Falls at hour t: Little Falls k hours later (water travels GF -> LF).
"Latest LF reading" at t: hourly median of [t-1, t) (the cap uses a reading 10-70 min old).
Usage: python3 -I long_record.py <hourly_backtest_data_v39.csv> <out_dir>
Uses only the Python standard library. First look, not audited."""
import csv, sys, math, datetime as dt, collections
src, out = sys.argv[1], sys.argv[2]
rows = {}
for r in csv.DictReader(open(src)):
    t = dt.datetime.strptime(r["timestamp"], "%Y-%m-%d %H:%M")
    def f(c):
        try:
            x = float(r[c]); return x if x > 0 else None
        except: return None
    rows[t] = {c: f(c) for c in ("por_now","ef_stage","lf_discharge","water_temp_c","monocacy","goose","broad_run","seneca")}
H = dt.timedelta(hours=1)
def g(t, c):
    r = rows.get(t); return r[c] if r else None
def ef_implied(t):
    h = g(t, "ef_stage"); tc = g(t, "water_temp_c")
    if h is None: return None
    if tc is not None and tc <= 10: return 160 * h ** 2.36
    return 126 * h ** 2.46
def band(q):
    for lo, hi in ((0,3000),(3000,6000),(6000,12000),(12000,25000),(25000,50000),(50000,1e9)):
        if lo <= q < hi: return f"{lo}-{int(hi) if hi<1e9 else 'up'}"
KS = (3, 4, 6, 8)
times = sorted(rows)
lines = []
def P(s): lines.append(s); print(s)
P(f"rows: {len(times)}  first {times[0]}  last {times[-1]}")
# ---- Q1: how often does LF itself rise > 20% within k hours?
for k in KS:
    n = b = 0; byband = collections.Counter(); nband = collections.Counter(); bymonth = collections.Counter()
    for t in times:
        lf0 = g(t - H, "lf_discharge"); lfk = g(t + k*H, "lf_discharge")
        if lf0 is None or lfk is None: continue
        n += 1; bb = band(lf0); nband[bb] += 1
        if lfk > 1.2 * lf0: b += 1; byband[bb] += 1; bymonth[t.month] += 1
    P(f"\nQ1 k={k}h: hours {n}, LF(t+k) > 1.2*LF(t-1) in {b} hours = {100*b/n:.2f}%  (~{b/14.9:.0f} hours per year)")
    P("   by LF band: " + "; ".join(f"{bb}: {byband[bb]}/{nband[bb]} = {100*byband[bb]/max(1,nband[bb]):.1f}%" for bb in sorted(nband, key=lambda s: float(s.split('-')[0]))))
    if k == 4: P("   breach hours by month: " + " ".join(f"{m}:{bymonth[m]}" for m in range(1,13)))
# ---- events: group breach hours (k=4) separated by > 24 h
k = 4
br = [t for t in times if g(t-H,"lf_discharge") and g(t+k*H,"lf_discharge") and g(t+k*H,"lf_discharge") > 1.2*g(t-H,"lf_discharge")]
events = []
for t in br:
    if events and (t - events[-1][-1]) <= dt.timedelta(hours=24): events[-1].append(t)
    else: events.append([t])
P(f"\nEvents (k=4h breach hours grouped, gap > 24h): {len(events)} events in ~14.9 years; median breach hours per event {sorted(len(e) for e in events)[len(events)//2]}")
# ---- Q2: do upstream gauges see it coming? Signals observable at t.
def tribs(t):
    v = [g(t, c) for c in ("monocacy","goose","broad_run","seneca")]
    return sum(v) if all(x is not None for x in v) else None
def sig_ef(t):
    lf0 = g(t-H,"lf_discharge"); e = ef_implied(t-H)
    return None if (lf0 is None or e is None) else e > 1.2*lf0
def sig_por(t):
    lf0 = g(t-H,"lf_discharge"); p = g(t-H,"por_now"); tr = tribs(t-H)
    return None if (lf0 is None or p is None or tr is None) else (p + tr) > 1.2*lf0
for k in (4, 6):
    for name, fn in (("EF-implied > 1.2*LF", sig_ef), ("PoR+4 creeks > 1.2*LF", sig_por)):
        c = collections.Counter()
        for t in times:
            lf0 = g(t-H,"lf_discharge"); lfk = g(t+k*H,"lf_discharge"); s = fn(t)
            if lf0 is None or lfk is None or s is None: continue
            c[(s, lfk > 1.2*lf0)] += 1
        tp, fp, fn_, tn = c[(True,True)], c[(True,False)], c[(False,True)], c[(False,False)]
        P(f"\nQ2 k={k}h signal [{name}] at t: on {tp+fp} hours; of those, LF really rose >20%: {tp} ({100*tp/max(1,tp+fp):.1f}%)."
          f" Signal off on {fn_+tn} hours; LF rose >20% anyway: {fn_} ({100*fn_/max(1,fn_+tn):.2f}%). Share of all breaches the signal flagged: {100*tp/max(1,tp+fn_):.1f}%")
# ---- Q3: alternative ceilings, model-free premise check (k=4 and 6)
for k in (4, 6):
    for name, fn in (("1.2*LF (today)", lambda t,lf0: 1.2*lf0),
                     ("max(1.2*LF, 1.1*EF-implied)", lambda t,lf0: max(1.2*lf0, 1.1*ef_implied(t-H)) if ef_implied(t-H) else None),
                     ("max(1.2*LF, 1.1*(PoR+creeks))", lambda t,lf0: max(1.2*lf0, 1.1*(g(t-H,'por_now')+tribs(t-H))) if (g(t-H,'por_now') and tribs(t-H)) else None)):
        n = b = 0; ratios = []; brr = []
        for t in times:
            lf0 = g(t-H,"lf_discharge"); lfk = g(t+k*H,"lf_discharge")
            if lf0 is None or lfk is None or ef_implied(t-H) is None or tribs(t-H) is None or g(t-H,'por_now') is None: continue
            c = fn(t, lf0)
            if c is None: continue
            n += 1; ratios.append(c/lfk)
            if lfk > c: b += 1; brr.append(lfk/c)
        ratios.sort(); brr.sort()
        P(f"Q3 k={k}h ceiling {name}: common hours {n}; truth-proxy above ceiling in {b} ({100*b/n:.2f}%);"
          f" median ceiling/truth {ratios[len(ratios)//2]:.2f}; worst truth/ceiling {brr[-1] if brr else 0:.2f}")
# ---- Q4: big rises only (LF(t+8) > 1.5 * LF(t-1)): what does each ceiling do in those hours
for k in (4,6):
    n=b1=b2=0
    for t in times:
        lf0=g(t-H,"lf_discharge"); lfk=g(t+k*H,"lf_discharge"); e=ef_implied(t-H)
        if lf0 is None or lfk is None or e is None: continue
        if lfk <= 1.2*lf0: continue
        n+=1
        if lfk > max(1.2*lf0, 1.1*e): b2+=1
    P(f"Q4 k={k}h: among the {n} hours where the cap's premise failed, max(1.2*LF,1.1*EF) still failed in {b2} ({100*b2/max(1,n):.1f}%)")
open(f"{out}/long_record_results.txt","w").write("\n".join(lines)+"\n")
