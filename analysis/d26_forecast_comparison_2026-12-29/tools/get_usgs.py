"""Pull 15-minute flow (00060) for Little Falls and Point of Rocks from the keyless USGS OGC API.
Usage: python3 -I get_usgs.py <outdir> <start ISO> <end ISO>
Writes lf.json and por.json: {"site","pulled_utc","url","rows":[[time,value,qualifier,approval]...]} sorted by time."""
import json, sys, urllib.request, datetime
out, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items"
for name, site in (("lf", "01646500"), ("por", "01638500")):
    url = (f"{BASE}?f=json&monitoring_location_id=USGS-{site}&parameter_code=00060"
           f"&time={start}/{end}&limit=10000&properties=time,value,qualifier,approval_status")
    rows, nxt = [], url
    while nxt:
        with urllib.request.urlopen(nxt, timeout=60) as r:
            j = json.load(r)
        for f in j.get("features", []):
            p = f["properties"]
            rows.append([p["time"], p["value"], p.get("qualifier"), p.get("approval_status")])
        nxt = next((l["href"] for l in j.get("links", []) if l.get("rel") == "next"), None)
    rows.sort(key=lambda x: x[0])
    json.dump({"site": site, "pulled_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "url": url, "rows": rows}, open(f"{out}/{name}.json", "w"))
    print(name, len(rows), rows[0][:2], rows[-1][:2])
