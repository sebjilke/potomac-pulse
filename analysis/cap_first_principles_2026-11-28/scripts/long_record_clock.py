"""Model-free premise test of the cap on the MEASURED clock (clock study fit, analysis/clock_study_2026-11-27/REPORT.md:
EF->LF lag on rising water = 273 * Q^-0.394 h; GF->LF taken as 36% of it (central) or 45% (a long-end stand-in, my choice),
EF->GF the rest). Little Falls is interpolated linearly between hourly medians.
Premise: GF(t) <= 1.2 * LF(t - 0.5 h)   [the cap uses a reading 10-70 min old]
Stand-in truth: GF(t) ~ LF(t + tau_GF_LF(Q)).
Also tests a ceiling built from Edwards Ferry: water at GF now passed EF tau_EF_GF ago, so
EFbound(t) = EF-implied(t - tau_EF_GF) / 0.90  (0.90 = median EF-implied/LF in steady water, scripts/analogs.py),
and alternative ceiling C2 = max(1.2*LF, 1.15*EFbound).
Usage: python3 -I long_record_clock.py <hourly_backtest_data_v39.csv> <out_txt>. First look, not audited."""
import csv, sys, math, datetime as dt, collections
src, out = sys.argv[1], sys.argv[2]
R = {}
for r in csv.DictReader(open(src)):
    t = dt.datetime.strptime(r["timestamp"], "%Y-%m-%d %H:%M")
    d = {}
    for c in ("por_now","ef_stage","lf_discharge","water_temp_c"):
        try: x=float(r[c]); d[c]= x if x>0 else None
        except: d[c]=None
    R[t]=d
H=dt.timedelta(hours=1)
def g(t,c): return (R.get(t) or {}).get(c)
def interp(t0, hrs, c):
    """value of column c at t0 + hrs (hrs may be fractional), linear between hourly stamps"""
    base = t0 + dt.timedelta(hours=math.floor(hrs)); f = hrs - math.floor(hrs)
    a = g(base, c); b = g(base + H, c)
    if a is None or b is None: return None
    return a + f*(b-a)
def efi_at(t0, hrs):
    h = interp(t0, hrs, "ef_stage"); tc = g(t0, "water_temp_c")
    if h is None: return None
    return 160*h**2.36 if (tc is not None and tc<=10) else 126*h**2.46
def lag_ef_lf(q): return 273*max(q,1000)**-0.394
def band(q):
    for lo,hi in ((0,3000),(3000,6000),(6000,12000),(12000,25000),(25000,1e9)):
        if lo<=q<hi: return f"{lo}-{int(hi) if hi<1e9 else 'up'}"
L=[]
def P(s): L.append(s); print(s)
for share,label in ((0.36,"central"),(0.45,"long-end stand-in")):
    n=b=0; nb=collections.Counter(); bb=collections.Counter(); nr=br_=0
    c2n=c2b=0; r_cap=[]; r_c2=[]; e_lf=[]; e_ef=[]
    events=[]; last=None
    for t in sorted(R):
        lf0 = interp(t, -0.5, "lf_discharge")
        if lf0 is None: continue
        tau = share*lag_ef_lf(lf0); tau_up=(1-share)*lag_ef_lf(lf0)
        truth = interp(t, tau, "lf_discharge")
        if truth is None: continue
        n+=1; k=band(lf0); nb[k]+=1
        rising = interp(t,-6.5,"lf_discharge") is not None and lf0 > 1.10*interp(t,-6.5,"lf_discharge")
        breach = truth > 1.2*lf0
        if rising: nr+=1; br_+= breach
        if breach:
            b+=1; bb[k]+=1
            if last is None or t-last>dt.timedelta(hours=24): events.append(t)
            last=t
        e = efi_at(t, -tau_up)
        if e is not None:
            efb = e/0.90
            c2 = max(1.2*lf0, 1.15*efb)
            c2n+=1; c2b+= truth > c2
            if breach: r_cap.append(truth/(1.2*lf0)); r_c2.append(truth/c2)
            if rising:
                e_lf.append(abs(lf0/truth-1)); e_ef.append(abs(efb/truth-1))
    P(f"\n[{label} clock, GF->LF = {share:.2f} x EF->LF; e.g. {share*lag_ef_lf(12000):.1f} h at 12,000 cfs, {share*lag_ef_lf(3000):.1f} h at 3,000]")
    P(f"hours {n}; premise fails (LF later > 1.2 x LF now) on {b} = {100*b/n:.2f}%; separate episodes (gap>24h) {len(events)} = {len(events)/14.9:.0f} per year")
    P("  by LF band: "+"; ".join(f"{k}: {100*bb[k]/nb[k]:.1f}% of {nb[k]}" for k in sorted(nb,key=lambda s:float(s.split('-')[0]))))
    P(f"  on Little Falls rising hours (LF now > 1.10 x LF 6 h before): fails on {br_} of {nr} = {100*br_/max(1,nr):.1f}%")
    r_cap.sort(); r_c2.sort()
    if r_cap:
        P(f"  when it fails, truth / cap: median {r_cap[len(r_cap)//2]:.2f}, 90th pct {r_cap[int(.9*len(r_cap))]:.2f}")
    P(f"  ceiling max(1.2xLF, 1.15xEFbound): truth above it on {c2b} of {c2n} = {100*c2b/max(1,c2n):.2f}%; on the hours where today's cap's premise fails, truth/C2 median {r_c2[len(r_c2)//2]:.2f}")
    e_lf.sort(); e_ef.sort()
    P(f"  as plain estimates of the truth on LF rising hours (n={len(e_lf)}): |LF now / truth - 1| median {100*e_lf[len(e_lf)//2]:.1f}%; |EFbound / truth - 1| median {100*e_ef[len(e_ef)//2]:.1f}%")
open(out,"w").write("\n".join(L)+"\n")
