"""Independent re-derivation of the cap-premise counts (checker, 2026-11-29).
Definitions as stated in MEMO.md: truth(t) = LF(t + share*273*Q^-0.394 h), cap reading = LF(t - age),
fail if truth > 1.2 * reading. Q = the cap reading (as the memo's script) unless --qnow.
Own implementation: series held as arrays indexed by integer hour since the first stamp; linear interpolation
only between two consecutive existing hourly stamps.
Usage: python3 -I premise_check.py <v39 csv> [share] [age_h] [lagmult]"""
import csv, sys, math, datetime as dt, collections
src = sys.argv[1]
share = float(sys.argv[2]) if len(sys.argv) > 2 else 0.36
age = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
mult = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
T0 = None; LF = {}; TEMP = {}; EF = {}
for r in csv.DictReader(open(src)):
    t = dt.datetime.strptime(r["timestamp"], "%Y-%m-%d %H:%M")
    if T0 is None: T0 = t
    k = int((t - T0).total_seconds() // 3600)
    if r["lf_discharge"]: LF[k] = float(r["lf_discharge"])
    if r["water_temp_c"]: TEMP[k] = float(r["water_temp_c"])
    if r["ef_stage"]: EF[k] = float(r["ef_stage"])
def val(S, x):
    i = math.floor(x); f = x - i
    if i not in S: return None
    if f == 0: return S[i]
    if i + 1 not in S: return None
    return S[i] * (1 - f) + S[i + 1] * f
lag = lambda q: mult * 273 * max(q, 1000) ** -0.394
def band(q):
    for lo, hi in ((0,3000),(3000,6000),(6000,12000),(12000,25000),(25000,1e12)):
        if lo <= q < hi: return lo
n = fails = 0; nb = collections.Counter(); fb = collections.Counter(); nr = fr = 0
ratios = []; fail_keys = []
for k in sorted(LF):
    rd = val(LF, k - age)
    if rd is None: continue
    tau = share * lag(rd)
    tr = val(LF, k + tau)
    if tr is None: continue
    n += 1; b = band(rd); nb[b] += 1
    p6 = val(LF, k - 6 - age)
    rising = p6 is not None and rd > 1.10 * p6
    nr += rising
    if tr > 1.2 * rd:
        fails += 1; fb[b] += 1; fr += rising; ratios.append(tr / (1.2 * rd)); fail_keys.append(k)
ep = 0; last = None
for k in fail_keys:
    if last is None or k - last > 24: ep += 1
    last = k
# alternative episode definition: a new run whenever a fail hour is not adjacent (gap > 1 h)
runs = sum(1 for i, k in enumerate(fail_keys) if i == 0 or k - fail_keys[i-1] > 1)
yrs = (max(LF) - min(LF)) / 8766
ratios.sort()
q = lambda p: ratios[min(len(ratios)-1, int(p * len(ratios)))]
print(f"share {share} age {age} lagmult {mult}: hours {n}; fail {fails} = {100*fails/n:.2f}%; episodes(gap>24h) {ep} = {ep/yrs:.1f}/yr; runs(gap>1h) {runs}; years {yrs:.2f}")
print("  by band: " + "; ".join(f"{b}: {100*fb[b]/nb[b]:.2f}% of {nb[b]}" for b in sorted(nb)))
print(f"  LF rising hours: {fr} of {nr} = {100*fr/max(1,nr):.1f}%")
if ratios: print(f"  truth/cap when failing: median {q(0.5):.3f}, p90 {q(0.9):.3f} (alt index ceil: {ratios[math.ceil(0.9*len(ratios))-1]:.3f})")
if len(sys.argv) > 5:
    import random; random.seed(1)
    out = open(sys.argv[5], "w"); out.write("utc,reading,truth,ratio,month,temp\n")
    for k in fail_keys:
        rd = val(LF, k - age); tr = val(LF, k + share * lag(rd)); t = T0 + dt.timedelta(hours=k)
        out.write(f"{t:%Y-%m-%d %H:%M},{rd:.0f},{tr:.0f},{tr/(1.2*rd):.3f},{t.month},{TEMP.get(k,'')}\n")
