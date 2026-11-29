"""Checker: print 15-min USGS readings for a site/param from one or more IV json files, within a UTC window.
Usage: python3 -I read_iv.py site param from_utc to_utc file1 [file2...]   (times like 2026-11-28T20:00)"""
import json, sys, datetime as dt
site, par, a, b = sys.argv[1:5]
a = dt.datetime.fromisoformat(a).replace(tzinfo=dt.timezone.utc); b = dt.datetime.fromisoformat(b).replace(tzinfo=dt.timezone.utc)
S = {}
for fn in sys.argv[5:]:
    j = json.load(open(fn))
    for ts in j["value"]["timeSeries"]:
        if ts["sourceInfo"]["siteCode"][0]["value"] != site or ts["variable"]["variableCode"][0]["value"] != par: continue
        for v in ts["values"][0]["value"]:
            t = dt.datetime.fromisoformat(v["dateTime"]).astimezone(dt.timezone.utc)
            if a <= t <= b: S.setdefault(t, set()).add((v["value"], ",".join(v.get("qualifiers", []))))
for t in sorted(S): print(t.strftime("%m-%d %H:%M"), sorted(S[t]))
