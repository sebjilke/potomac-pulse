"""Model-free test of two Edwards-Ferry-based ceilings, central clock (see long_record_clock.py for definitions).
Idea: the water at Little Falls now passed Edwards Ferry lag(Q) hours ago; the water at Great Falls now passed it
0.64*lag(Q) hours ago. Both readings are already in hand, so GF(t)/LF(t) ~ EF(t-0.64 lag)/EF(t-lag) with no forecast.
Using the RATIO of two EF readings cancels the bias of the EF rating law.
 C2 = max(1.2*LF, 1.15*EF-implied(t-0.64 lag)/0.90)                (EF level; shown to be loose)
 C3 = 1.2*LF*max(1, EFimp(t-0.64 lag)/EFimp(t-lag))                 (EF ratio)
Reports, for today's cap, C2 and C3: share of hours truth is above the ceiling; share of hours the ceiling is looser
than today's; and among those looser hours, whether the truth was really above 1.2*LF.
Also the plain estimate LF*ratio vs truth on LF rising hours.
Usage: python3 -I ef_ratio.py <hourly_backtest_data_v39.csv> <out_txt>. First look, not audited."""
import csv, sys, math, datetime as dt
R={}
for r in csv.DictReader(open(sys.argv[1])):
    t=dt.datetime.strptime(r["timestamp"],"%Y-%m-%d %H:%M"); d={}
    for c in ("ef_stage","lf_discharge","water_temp_c"):
        try: x=float(r[c]); d[c]=x if x>0 else None
        except: d[c]=None
    R[t]=d
H=dt.timedelta(hours=1)
g=lambda t,c:(R.get(t) or {}).get(c)
def interp(t0,h,c):
    b=t0+dt.timedelta(hours=math.floor(h)); f=h-math.floor(h); a=g(b,c); bb=g(b+H,c)
    return None if a is None or bb is None else a+f*(bb-a)
def efi(t0,h):
    s=interp(t0,h,"ef_stage"); tc=g(t0,"water_temp_c")
    if s is None: return None
    return 160*s**2.36 if (tc is not None and tc<=10) else 126*s**2.46
lag=lambda q:273*max(q,1000)**-0.394
L=[]
def P(s): L.append(s); print(s)
stats={k:dict(n=0,above=0,loose=0,loose_true=0,loose_ratio=[]) for k in ("cap","C2","C3")}
err_lf=[]; err_c3=[]; all_lf=[]; all_c3=[]; fail_cap=[]; fail_c3=[]
for t in sorted(R):
    lf0=interp(t,-0.5,"lf_discharge")
    if lf0 is None: continue
    lg=lag(lf0); tr=interp(t,0.36*lg,"lf_discharge"); e_gf=efi(t,-0.64*lg); e_lf=efi(t,-lg)
    if tr is None or e_gf is None or e_lf is None: continue
    ratio=e_gf/e_lf
    ceil={"cap":1.2*lf0,"C2":max(1.2*lf0,1.15*e_gf/0.9),"C3":1.2*lf0*max(1.0,ratio)}
    for k,c in ceil.items():
        s=stats[k]; s["n"]+=1; s["above"]+= tr>c
        if c>1.2*lf0*1.0001:
            s["loose"]+=1; s["loose_true"]+= tr>1.2*lf0; s["loose_ratio"].append(c/tr)
    rising = interp(t,-6.5,"lf_discharge") is not None and lf0>1.10*interp(t,-6.5,"lf_discharge")
    all_lf.append(abs(lf0/tr-1)); all_c3.append(abs(lf0*ratio/tr-1))
    if rising:
        err_lf.append(abs(lf0/tr-1)); err_c3.append(abs(lf0*ratio/tr-1))
    if tr>1.2*lf0: fail_cap.append(tr/ceil["cap"]); fail_c3.append(tr/ceil["C3"])
for k,s in stats.items():
    lr=sorted(s["loose_ratio"])
    P(f"{k}: hours {s['n']}; truth above ceiling {s['above']} ({100*s['above']/s['n']:.2f}%); looser than today's cap on {s['loose']} hours ({100*s['loose']/s['n']:.2f}%)"
      + (f", of which truth really above 1.2xLF on {s['loose_true']} ({100*s['loose_true']/max(1,s['loose']):.1f}%), median ceiling/truth there {lr[len(lr)//2]:.2f}" if lr else ""))
fail_cap.sort(); fail_c3.sort()
P(f"On the {len(fail_cap)} hours where today's cap's premise fails: truth/cap median {fail_cap[len(fail_cap)//2]:.2f}; truth/C3 median {fail_c3[len(fail_c3)//2]:.2f}; C3 still below truth on {sum(1 for x in fail_c3 if x>1)} ({100*sum(1 for x in fail_c3 if x>1)/len(fail_c3):.1f}%)")
err_lf.sort(); err_c3.sort()
m=lambda v: 100*sum(v)/len(v)
P(f"Means on LF rising hours: |LF now/truth-1| {m(err_lf):.1f}%; |LF x EF ratio/truth-1| {m(err_c3):.1f}%; all hours: LF now {m(all_lf):.1f}%, LF x ratio {m(all_c3):.1f}% (n={len(all_lf)})")
P(f"Plain estimates on LF rising hours (n={len(err_lf)}): |LF now/truth-1| median {100*err_lf[len(err_lf)//2]:.1f}%, 90th {100*err_lf[int(.9*len(err_lf))]:.1f}%; |LF x EF ratio/truth-1| median {100*err_c3[len(err_c3)//2]:.1f}%, 90th {100*err_c3[int(.9*len(err_c3))]:.1f}%")
open(sys.argv[2],"w").write("\n".join(L)+"\n")
