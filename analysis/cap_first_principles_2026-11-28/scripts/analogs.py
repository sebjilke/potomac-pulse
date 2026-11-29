"""Analog hours to 2026-11-28 20 UTC in the long record, model-free.
Today at ~20 UTC (USGS provisional): LF ~12,500, EF stage 7.52 ft rising ~0.27 ft/h, EF-implied (cold) ~18,700 = 1.5 x LF,
PoR 29,800 rising fast. Question: in past hours like this, what did LF read 3-12 h later, relative to 1.2 x LF(now)?
Also: how well does the EF-implied flow track LF in steady water by year (rating drift check).
Usage: python3 -I analogs.py <hourly_backtest_data_v39.csv> <out_txt>. First look, not audited."""
import csv, sys, datetime as dt, collections, statistics as st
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
g=lambda t,c: (R.get(t) or {}).get(c)
def efi(t):
    h=g(t,"ef_stage"); tc=g(t,"water_temp_c")
    if h is None: return None
    return 160*h**2.36 if (tc is not None and tc<=10) else 126*h**2.46
L=[]
def P(s): L.append(s); print(s)
# rating drift: steady hours (LF within 3% over +-6h), ratio EF-implied/LF by year
by=collections.defaultdict(list)
for t in sorted(R):
    lf=g(t,"lf_discharge"); e=efi(t); a=g(t-6*H,"lf_discharge"); b=g(t+6*H,"lf_discharge")
    if None in (lf,e,a,b): continue
    if abs(a/lf-1)<0.03 and abs(b/lf-1)<0.03 and lf>3000: by[t.year].append(e/lf)
P("EF-implied / LF in steady water above 3,000 cfs, by year (median, n):")
P("  "+"  ".join(f"{y}:{st.median(v):.2f}({len(v)})" for y,v in sorted(by.items())))
# analogs
sel=[]
for t in sorted(R):
    lf0=g(t-H,"lf_discharge"); e=efi(t-H); h0=g(t-H,"ef_stage"); h3=g(t-4*H,"ef_stage"); p=g(t-H,"por_now"); p6=g(t-7*H,"por_now")
    if None in (lf0,e,h0,h3,p,p6): continue
    if 6000<=lf0<=30000 and e>=1.35*lf0 and (h0-h3)/3>=0.10 and p>=1.5*p6:
        sel.append(t)
# one analog per event (first qualifying hour, events separated by >48h)
ev=[]
for t in sel:
    if not ev or t-ev[-1][0]>dt.timedelta(hours=48): ev.append([t])
    else: ev[-1].append(t)
P(f"\nAnalog hours (LF 6-30k, EF-implied >= 1.35 x LF, EF stage rising >= 0.10 ft/h over 3 h, PoR up >= 50% in 6 h): {len(sel)} hours in {len(ev)} events")
P("Per event, at the first qualifying hour t: LF(t-1), 1.2xLF, EF-implied, and LF at t+3,+4,+6,+8,+12 as a multiple of 1.2xLF")
cnt=collections.Counter(); tot=0
for e in ev:
    t=e[0]; lf0=g(t-H,"lf_discharge"); cap=1.2*lf0
    vals=[g(t+k*H,"lf_discharge") for k in (3,4,6,8,12)]
    if any(v is None for v in vals): continue
    tot+=1
    for k,v in zip((3,4,6,8,12),vals):
        if v>cap: cnt[k]+=1
    P(f"  {t:%Y-%m-%d %H}Z LF {lf0:7.0f} cap {cap:7.0f} EFimp {efi(t-H):7.0f}  " + " ".join(f"+{k}h:{v/cap:4.2f}" for k,v in zip((3,4,6,8,12),vals)))
P(f"Events where LF at t+k exceeded 1.2 x LF(t-1): " + ", ".join(f"+{k}h {cnt[k]}/{tot}" for k in (3,4,6,8,12)))
open(out,"w").write("\n".join(L)+"\n")
