"""Checker: for each failing hour (central clock), did the rise show at Edwards Ferry first?
EF signal = max EF-implied flow (warm law; the ratio of two stages makes the law choice minor) over the window in which
the water now arriving at LF up to truth time passed EF, divided by EF-implied when the water at LF at the reading passed EF.
Also by season. Usage: python3 -I fail_source.py <v39 csv> <fails_central.csv>"""
import csv, sys, math, datetime as dt, collections
T0=None; LF={}; EF={}
for r in csv.DictReader(open(sys.argv[1])):
    t=dt.datetime.strptime(r["timestamp"],"%Y-%m-%d %H:%M"); T0=T0 or t
    k=int((t-T0).total_seconds()//3600)
    if r["lf_discharge"]: LF[k]=float(r["lf_discharge"])
    if r["ef_stage"]: EF[k]=float(r["ef_stage"])
efi=lambda h:126*h**2.46
F=list(csv.DictReader(open(sys.argv[2])))
c=collections.Counter(); byseason=collections.Counter()
for f in F:
    t=dt.datetime.strptime(f["utc"],"%Y-%m-%d %H:%M"); k=int((t-T0).total_seconds()//3600)
    rd=float(f["reading"]); lag=273*max(rd,1000)**-0.394
    a=round(k-0.5-lag); b=round(k+0.36*lag-lag)
    base=EF.get(a); win=[EF[j] for j in range(a,b+2) if j in EF]
    if base is None or not win: c["no EF"]+=1; continue
    r=efi(max(win))/efi(base)
    cl = "EF rose >=20%" if r>=1.2 else ("EF rose 5-20%" if r>=1.05 else "EF flat (<5%)")
    c[cl]+=1; byseason[(cl, "Jun-Sep" if t.month in (6,7,8,9) else "other")]+=1
print(len(F), dict(c)); print(dict(byseason))
# Part 2: on the EF-flat failures, how much of the Little Falls rise do the gauged creeks between EF and GF
# (Seneca, Broad Run; Goose added as a bound since its mouth is near EF) explain? Creek peak in [reading-3h, truth time] minus creek at reading.
S={}
for r in csv.DictReader(open(sys.argv[1])):
    t=dt.datetime.strptime(r["timestamp"],"%Y-%m-%d %H:%M"); k=int((t-T0).total_seconds()//3600)
    try: S[k]=sum(float(r[x]) for x in ("seneca","broad_run","goose"))
    except ValueError: pass
share=collections.Counter()
for f in F:
    t=dt.datetime.strptime(f["utc"],"%Y-%m-%d %H:%M"); k=int((t-T0).total_seconds()//3600)
    rd=float(f["reading"]); tr=float(f["truth"]); lag=273*max(rd,1000)**-0.394
    a=round(k-0.5-lag); b=round(k+0.36*lag-lag)
    base=EF.get(a); win=[EF[j] for j in range(a,b+2) if j in EF]
    if base is None or not win or efi(max(win))/efi(base)>=1.05: continue
    s0=S.get(k-1); sw=[S[j] for j in range(k-1,k+round(0.36*lag)+1) if j in S]
    if s0 is None or not sw: share["no creek"]+=1; continue
    frac=(max(sw)-s0)/(tr-rd)
    share["creeks explain >=50%" if frac>=0.5 else ("creeks explain 20-50%" if frac>=0.2 else "creeks explain <20%")]+=1
print("EF-flat failures, gauged Seneca+Broad Run+Goose rise as share of LF rise:", dict(share))
