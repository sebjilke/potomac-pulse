"""Turn the raw USGS IV JSON files into an hourly table (top-of-hour UTC, last reading at or before the hour).
Usage: python3 -I hourly_from_usgs.py <raw_dir> <out_csv>"""
import json, sys, datetime as dt
raw, out = sys.argv[1], sys.argv[2]
series = {}
for fn, code in (("iv_flow_P8D.json","q"),("iv_stage_P8D.json","h")):
    j = json.load(open(f"{raw}/{fn}"))
    for ts in j["value"]["timeSeries"]:
        site = ts["sourceInfo"]["siteCode"][0]["value"]
        pts = []
        for v in ts["values"][0]["value"]:
            try: x = float(v["value"])
            except: continue
            if x <= -999: continue
            t = dt.datetime.fromisoformat(v["dateTime"]).astimezone(dt.timezone.utc)
            pts.append((t, x, ",".join(v.get("qualifiers",[]))))
        series[f"{site}_{code}"] = sorted(pts)
keys = sorted(series)
t0 = max(min(p[0] for p in series[k]) for k in keys if series[k]).replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
t1 = max(p[-1][0] for p in [series[k] for k in keys if series[k]])
rows=[]; t=t0
while t <= t1:
    r={"t":t.strftime("%Y-%m-%dT%H:%MZ")}
    for k in keys:
        prev=[p for p in series[k] if p[0]<=t and (t-p[0]).total_seconds()<=3600]
        r[k]= prev[-1][1] if prev else ""
    rows.append(r); t+=dt.timedelta(hours=1)
with open(out,"w") as f:
    f.write(",".join(["t"]+keys)+"\n")
    for r in rows: f.write(",".join(str(r[c]) for c in ["t"]+keys)+"\n")
for k in keys:
    s=series[k]; print(k, len(s), s[0][0] if s else None, s[-1][0] if s else None, s[-1][1] if s else None, s[-1][2] if s else None)
