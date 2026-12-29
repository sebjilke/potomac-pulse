import json,math,datetime as dt,sys
from collections import defaultdict
def hourly(f):
    b=defaultdict(list)
    for t,v in json.load(open(f)):
        if v is None: continue
        x=dt.datetime.fromisoformat(t); b[x.replace(minute=0,second=0)].append(float(v))
    return {k:sum(v)/len(v) for k,v in b.items()}
for name in ['por','lf']:
    h=hourly(name+'.json'); ks=sorted(h)
    lg={k:math.log(h[k]) for k in ks}
    res={}
    for k in ks:
        w=[lg[k+dt.timedelta(hours=i)] for i in range(-12,13) if k+dt.timedelta(hours=i) in lg]
        if len(w)>=23: res[k]=lg[k]-sum(w)/len(w)
    print(name,'day(ET)  meanQ  p2t%  peakHrET  (3-day 24h-harmonic fit)')
    day0=dt.date(2026,11,2)
    while day0<=dt.date(2026,12,24):
        pts=[(k,r) for k,r in res.items() if abs(((k-dt.timedelta(hours=5)).date()-day0).days)<=1]
        if len(pts)>48:
            a=sum(r*math.cos(2*math.pi*(k.hour-5)/24) for k,r in pts)*2/len(pts)
            b=sum(r*math.sin(2*math.pi*(k.hour-5)/24) for k,r in pts)*2/len(pts)
            amp=math.hypot(a,b); ph=(math.degrees(math.atan2(b,a))/15)%24
            q=[h[k] for k,_ in pts]
            print(f"{day0} {sum(q)/len(q):7.0f} {200*amp:5.1f} {ph:5.1f}")
        day0+=dt.timedelta(days=1)
