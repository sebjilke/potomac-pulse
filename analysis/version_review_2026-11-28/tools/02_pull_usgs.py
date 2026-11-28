#!/usr/bin/env python3
"""
Read-only pull of USGS instantaneous values for the version review (2026-11-28).

Service and request pattern as in analysis/rising-limb-travel-backtest/fetch_hourly_backtest_data_v39.py
(https://waterservices.usgs.gov/nwis/iv/), with these differences, all toward LESS in the request:
  - no custom header at all (the v39 script sent User-Agent and Accept-Encoding; this sends neither of its own;
    Python's urllib adds its default User-Agent, which cannot be removed)
  - no siteStatus parameter. The request holds only: sites, parameterCd, startDT, endDT, format=json
    (format=json is needed to get JSON back).
One request at a time, at least 1 s apart. Every raw answer is saved as received, byte for byte.
Run:  python3 -I 02_pull_usgs.py
Reruns reuse saved files (no second request for a file already saved).
"""
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "data", "raw", "usgs")
MANIFEST = os.path.join(OUT, "PULL_MANIFEST.json")
IV_URL = "https://waterservices.usgs.gov/nwis/iv/"
START = datetime(2026, 10, 8, 0, 0, tzinfo=timezone.utc)
CHUNK_DAYS = 30
PAUSE_S = 1.0
SERIES = [
    ("01638500", "00060", "por_discharge"),
    ("01638500", "00010", "por_temp"),
    ("01643000", "00060", "monocacy"),
    ("01644000", "00060", "goose"),
    ("01644280", "00060", "broad_run"),
    ("01645000", "00060", "seneca"),
    ("01644148", "00065", "ef_stage"),
    ("01646500", "00060", "lf_discharge"),
    ("01646500", "00065", "lf_stage"),
]


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def main():
    os.makedirs(OUT, exist_ok=True)
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {"end_utc": None, "files": {}}
    if man["end_utc"] is None:
        now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        man["end_utc"] = iso(now)
    end = datetime.strptime(man["end_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    # chunks: [START, START+30d) ... last chunk ends at END (inclusive). Non-final chunks end one minute before the next start.
    chunks = []
    s = START
    while s < end:
        e = min(s + timedelta(days=CHUNK_DAYS), end)
        last = (e == end)
        chunks.append((s, e if last else e - timedelta(minutes=1)))
        s = e
    last_req = 0.0
    for site, param, label in SERIES:
        for s, e in chunks:
            fn = f"{site}_{param}_{s:%Y%m%dT%H%M}_{e:%Y%m%dT%H%M}.json"
            path = os.path.join(OUT, fn)
            if os.path.exists(path) and fn in man["files"]:
                continue
            q = {"sites": site, "parameterCd": param, "startDT": iso(s), "endDT": iso(e), "format": "json"}
            url = IV_URL + "?" + urllib.parse.urlencode(q)
            for attempt in range(5):
                wait = PAUSE_S - (time.time() - last_req)
                if wait > 0:
                    time.sleep(wait)
                last_req = time.time()
                t0 = datetime.now(timezone.utc)
                try:
                    req = urllib.request.Request(url)
                    with urllib.request.urlopen(req, timeout=120) as r:
                        body = r.read()
                        status = r.status
                        hdr = {k: v for k, v in r.headers.items() if k.lower() in ("date", "content-type", "content-encoding")}
                    if hdr.get("Content-Encoding"):
                        raise RuntimeError("unexpected content-encoding " + hdr["Content-Encoding"])
                    json.loads(body)
                except Exception as ex:  # noqa
                    print(f"attempt {attempt} failed for {fn}: {ex}", file=sys.stderr)
                    time.sleep(2.0 * (attempt + 1))
                    continue
                with open(path, "wb") as f:
                    f.write(body)
                man["files"][fn] = {"series": label, "url": url, "request_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                    "status": status, "headers": hdr, "bytes": len(body),
                                    "sha256": hashlib.sha256(body).hexdigest()}
                with open(MANIFEST, "w") as f:
                    json.dump(man, f, indent=1, sort_keys=True)
                print(f"saved {fn} {len(body)} bytes")
                break
            else:
                raise RuntimeError("giving up on " + url)
    with open(MANIFEST, "w") as f:
        json.dump(man, f, indent=1, sort_keys=True)
    print("done; end_utc", man["end_utc"], "files", len(man["files"]))


if __name__ == "__main__":
    sys.exit(main())
