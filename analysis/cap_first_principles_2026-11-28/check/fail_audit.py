"""Checker: classify the failing hours (central clock) to see whether they are real rises or data artefacts.
For each fail hour: is the reading a dip (LF 3 h and 6 h earlier both > 1.05 x reading, i.e. the 'rise' is a recovery
from a dip)? is the truth a spike (LF 6 h after the truth point < 0.9 x truth and LF 6 h before the reading lower)?
cold months (Dec-Feb) and temp <= 1 C (possible ice). Also prints a random sample.
Usage: python3 -I fail_audit.py <v39 csv> <fails_central.csv>"""
import csv, sys, math, datetime as dt, random, collections
T0=None; LF={}; TEMP={}; STG={}
for r in csv.DictReader(open(sys.argv[1])):
    t=dt.datetime.strptime(r["timestamp"],"%Y-%m-%d %H:%M"); T0=T0 or t
    k=int((t-T0).total_seconds()//3600)
    if r["lf_discharge"]: LF[k]=float(r["lf_discharge"])
    if r["water_temp_c"]: TEMP[k]=float(r["water_temp_c"])
F=list(csv.DictReader(open(sys.argv[2])))
cat=collections.Counter(); keys=[]
for f in F:
    t=dt.datetime.strptime(f["utc"],"%Y-%m-%d %H:%M"); k=int((t-T0).total_seconds()//3600)
    rd=float(f["reading"]); tr=float(f["truth"]); tau=0.36*273*max(rd,1000)**-0.394
    b3=LF.get(k-3); b6=LF.get(k-6); a6=LF.get(k+math.ceil(tau)+6); a12=LF.get(k+math.ceil(tau)+12)
    dip = b3 is not None and b6 is not None and b3>1.05*rd and b6>1.05*rd
    spike = a6 is not None and a12 is not None and a6<0.9*tr and a12<0.9*tr
    cold = t.month in (12,1,2); ice = (TEMP.get(k) is not None and TEMP[k]<=1.0)
    c = "dip-recovery" if dip else ("short spike" if spike else "monotone rise")
    cat[c]+=1; cat["cold months"]+=cold; cat["temp<=1C"]+=ice
    keys.append((f["utc"],rd,tr,c,b6,a6,TEMP.get(k)))
print(len(F), dict(cat))
random.seed(7)
for x in sorted(random.sample(keys,20)): print(x)
print("largest ratios:")
for x in sorted(keys,key=lambda z:-z[2]/z[1])[:15]: print(x)
