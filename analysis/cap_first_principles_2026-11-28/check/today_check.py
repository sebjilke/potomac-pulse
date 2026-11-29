"""Checker: hour-by-hour from the raw USGS files (memo's data/raw + its followup + my check/raw), own code.
Columns: cap reading LF(t-age), cap 1.2x, EF-ratio estimate LF(t-0.5) x EFi(t-0.64L)/EFi(t-L) (cold law, water 8 C),
truth LF(t+0.36L) and LF(t+0.45L) where observed, Difficult Run at t, flags.
Usage: python3 -I today_check.py <from_utc> <to_utc> <age_h> file...   Latest readings only (later files win)."""
import json, sys, datetime as dt, bisect
a, b, age = sys.argv[1], sys.argv[2], float(sys.argv[3])
U = dt.timezone.utc
a = dt.datetime.fromisoformat(a).replace(tzinfo=U); b = dt.datetime.fromisoformat(b).replace(tzinfo=U)
S = {}
for fn in sys.argv[4:]:
    for ts in json.load(open(fn))["value"]["timeSeries"]:
        key = (ts["sourceInfo"]["siteCode"][0]["value"], ts["variable"]["variableCode"][0]["value"])
        for v in ts["values"][0]["value"]:
            try: x = float(v["value"])
            except ValueError: continue
            if x <= -999: continue
            S.setdefault(key, {})[dt.datetime.fromisoformat(v["dateTime"]).astimezone(U)] = x
ser = {k: sorted(v.items()) for k, v in S.items()}
def at(key, t):
    s = ser.get(key)
    if not s: return None
    ts = [p[0] for p in s]; i = bisect.bisect_left(ts, t)
    if i < len(ts) and ts[i] == t: return s[i][1]
    if i == 0 or i >= len(ts) or ts[i] - ts[i-1] > dt.timedelta(hours=1): return None
    (t0, x0), (t1, x1) = s[i-1], s[i]
    return x0 + (x1 - x0) * (t - t0) / (t1 - t0)
LF = ("01646500", "00060"); EF = ("01644148", "00065"); DR = ("01646000", "00060")
efi = lambda h: 160 * h ** 2.36
H = dt.timedelta(hours=1)
print("newest LF", ser[LF][-1], "newest EF", ser[EF][-1])
print("utc        read   cap   EFest  truthC  truthL  DR   C:truth/cap")
t = a
while t <= b:
    rd = at(LF, t - age * H); l5 = at(LF, t - 0.5 * H)
    if rd and l5:
        L = 273 * l5 ** -0.394
        eg, el = at(EF, t - 0.64 * L * H), at(EF, t - L * H)
        est = l5 * efi(eg) / efi(el) if eg and el else None
        tc, tl = at(LF, t + 0.36 * L * H), at(LF, t + 0.45 * L * H)
        dr = at(DR, t)
        f = lambda x: f"{x:7.0f}" if x else "     --"
        print(t.strftime("%d %H:%M"), f(rd), f(1.2 * rd), f(est), f(tc), f(tl), f(dr), f"{tc/(1.2*rd):.3f}" if tc else "--")
    t += H
