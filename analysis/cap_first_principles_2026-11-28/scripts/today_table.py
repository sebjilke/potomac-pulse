"""Today's rise, hour by hour, from the 15-minute USGS readings (provisional).
For each hour t: LF reading at t-0.5h; cap = 1.2 x that; EF stage; EF-implied (app law, cold if water <= 10 C: today 8.4 C);
EF-ratio nowcast = LF(t) x EFimp(t - 0.64 lag)/EFimp(t - lag), lag = 273 Q^-0.394 (clock study fit);
stand-in truth = LF at t + 0.36 lag (central) and t + 0.45 lag (long-end stand-in), when already observed.
Usage: python3 -I today_table.py <raw_dir> <out_csv>   (uses iv_flow_P8D.json, iv_stage_P8D.json and the newest followup/*.json)
First look, not audited."""
import json, sys, glob, os, datetime as dt, bisect
raw, out = sys.argv[1], sys.argv[2]
S = {}
def load(fn):
    j = json.load(open(fn))
    for ts in j["value"]["timeSeries"]:
        site = ts["sourceInfo"]["siteCode"][0]["value"]; code = ts["variable"]["variableCode"][0]["value"]
        for v in ts["values"][0]["value"]:
            try: x = float(v["value"])
            except: continue
            if x <= -999: continue
            t = dt.datetime.fromisoformat(v["dateTime"]).astimezone(dt.timezone.utc)
            S.setdefault((site, code), {})[t] = x
load(f"{raw}/iv_flow_P8D.json"); load(f"{raw}/iv_stage_P8D.json")
fu = sorted(glob.glob(f"{raw}/followup/*.json"))
for f in fu: load(f)
ser = {k: sorted(v.items()) for k, v in S.items()}
def at(key, t):
    s = ser.get(key); 
    if not s: return None
    ts = [p[0] for p in s]; i = bisect.bisect_left(ts, t)
    if i < len(ts) and ts[i] == t: return s[i][1]
    if i == 0 or i >= len(ts): return None
    (t0, a), (t1, b) = s[i-1], s[i]
    if (t1 - t0) > dt.timedelta(hours=1): return None
    return a + (b - a) * (t - t0).total_seconds() / (t1 - t0).total_seconds()
LFq = ("01646500","00060"); EFh = ("01644148","00065"); PoR = ("01638500","00060")
efi = lambda h: 160 * h ** 2.36
lag = lambda q: 273 * max(q, 1000) ** -0.394
H = dt.timedelta(hours=1)
last_lf = ser[LFq][-1][0]
print("newest LF reading:", last_lf, ser[LFq][-1][1], " newest EF:", ser[EFh][-1][0], ser[EFh][-1][1], " followup files:", len(fu))
t = dt.datetime(2026, 11, 28, 10, 0, tzinfo=dt.timezone.utc)
rows = []
while t <= last_lf:
    lf_read = at(LFq, t - 0.5*H); lf_now = at(LFq, t)
    if lf_read and lf_now:
        lg = lag(lf_now); e_gf = at(EFh, t - 0.64*lg*H); e_lf = at(EFh, t - lg*H)
        nc = lf_now * efi(e_gf) / efi(e_lf) if (e_gf and e_lf) else None
        tc = at(LFq, t + 0.36*lg*H) if t + 0.36*lg*H <= last_lf else None
        tl = at(LFq, t + 0.45*lg*H) if t + 0.45*lg*H <= last_lf else None
        h = at(EFh, t)
        rows.append([t.strftime("%m-%d %H:%M"), round(lf_read), round(1.2*lf_read), h, round(efi(h)) if h else "", round(at(PoR, t) or 0),
                     round(0.36*lg, 1), round(nc) if nc else "", round(tc) if tc else "", round(tl) if tl else "",
                     ("ABOVE" if tc > 1.2*lf_read else "below") if tc else ""])
    t += H
hdr = ["utc","lf_reading_t-30min","cap_1.2xLF","ef_stage_ft","ef_implied_cfs","por_cfs","gf_to_lf_h_central","ef_ratio_nowcast","lf_at_t+central","lf_at_t+longend","truth_vs_cap"]
with open(out, "w") as f:
    f.write(",".join(hdr) + "\n")
    for r in rows: f.write(",".join(str(x) for x in r) + "\n")
for r in rows: print(r)
