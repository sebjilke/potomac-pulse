#!/usr/bin/env python3
"""
Fetch the USGS readings for the opening of the rise of 28 to 29 November 2026 and write one tidy file.
Plan: analysis/sealed_rise_2026-11-30/PLAN.md, section 3 (2).

Three series: Little Falls flow (01646500, 00060), Difficult Run flow (01646000, 00060),
Edwards Ferry stage (01644148, 00065).

Source: the public service waterservices.usgs.gov/nwis/iv. If a series fails twice there (an error or
an empty series), the new public service api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items
is asked instead, without a key, and its rows are converted by the rules of
netlify/functions/shared/usgs-adapter.js (statistic 00011 only, sorted by time, a missing value becomes
-999999, ICE and EQUIP become Ice and Eqp, a paged answer or two series stop the work).
No key, no custom header; a request carries only the site number, the parameter code and times.
Raw answers are saved as received, with the fetch time in the file name; nothing is overwritten.

Parse rule (plan section 3): a value of -999999, a value that is not a number, or a qualifier Ice or Eqp
counts as absent (column `value` is then empty; `value_raw` keeps what was received).
More than one series for a gauge and parameter stops the work.

Modes:
  python3 -I fetch_rise.py dry        days 2026-11-20 to 2026-11-22 (outside both windows), old service
  python3 -I fetch_rise.py dry new    the same days from the new service (tests the fallback path)
  python3 -I fetch_rise.py real       from 2026-11-25 00:00 UTC, no end time. Run ONCE: it refuses to run
                                      again when readings_rise.csv exists.

Output columns: time_utc, t_ms, site, parameter, value, value_raw, qualifier, service
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
IV_URL = "https://waterservices.usgs.gov/nwis/iv/"
NEW_URL = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items"
NEW_PROPS = "monitoring_location_id,parameter_code,statistic_id,time,value,approval_status,qualifier,last_modified,time_series_id"
PAUSE_S = 1.0
NO_DATA = "-999999"

SERIES = [
    ("01646500", "00060", "Little Falls flow"),
    ("01646000", "00060", "Difficult Run flow"),
    ("01644148", "00065", "Edwards Ferry stage"),
]

MODES = {
    "dry": {"start": "2026-11-20T00:00Z", "end": "2026-11-22T00:00Z", "raw": "raw_dryrun",
            "out": "readings_dryrun.csv", "tag": "from20261120to20261122"},
    "real": {"start": "2026-11-25T00:00Z", "end": None, "raw": "raw",
             "out": "readings_rise.csv", "tag": "from20261125"},
}


def stop(msg):
    print("STOP:", msg)
    sys.exit(2)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url), timeout=120) as r:
        return r.read()


def save_raw(raw_dir, name, body):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(raw_dir, f"{name}_fetched{stamp}.json")
    with open(path, "xb") as f:
        f.write(body)
    return path


def utc_ms(text):
    dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        stop(f"a reading time without a zone: {text}")
    dt = dt.astimezone(timezone.utc)
    return int(round(dt.timestamp() * 1000)), dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def old_service(site, param, mode, raw_dir):
    """Returns (rows, raw path) or raises. rows: list of (dateTime text, value text, [qualifiers])."""
    q = {"sites": site, "parameterCd": param, "startDT": mode["start"], "format": "json"}
    if mode["end"]:
        q["endDT"] = mode["end"]
    url = IV_URL + "?" + urllib.parse.urlencode(q)
    body = get(url)
    data = json.loads(body)
    path = save_raw(raw_dir, f"{site}_{param}_{mode['tag']}_old", body)
    tss = data.get("value", {}).get("timeSeries", [])
    if len(tss) > 1:
        stop(f"{site} {param}: {len(tss)} series in the old service's answer")
    if len(tss) == 0:
        raise RuntimeError("empty series (no timeSeries)")
    blocks = tss[0].get("values", [])
    if len(blocks) > 1:
        stop(f"{site} {param}: {len(blocks)} value blocks (two series) in the old service's answer")
    vals = blocks[0].get("value", []) if blocks else []
    if not vals:
        raise RuntimeError("empty series (no values)")
    rows = [(v["dateTime"], "" if v.get("value") is None else str(v.get("value")), list(v.get("qualifiers", []))) for v in vals]
    return rows, path, url


def new_service(site, param, mode, raw_dir):
    """Fallback. Conversion by the rules of netlify/functions/shared/usgs-adapter.js."""
    start = mode["start"].replace("Z", ":00Z")
    end = mode["end"].replace("Z", ":00Z") if mode["end"] else ".."
    q = {"f": "json", "monitoring_location_id": f"USGS-{site}", "parameter_code": param,
         "time": f"{start}/{end}", "limit": "50000", "skipGeometry": "true", "properties": NEW_PROPS}
    url = NEW_URL + "?" + urllib.parse.urlencode(q, safe=",/:")
    body = get(url)
    data = json.loads(body)
    path = save_raw(raw_dir, f"{site}_{param}_{mode['tag']}_new", body)
    feats = data.get("features")
    if not isinstance(feats, list):
        raise RuntimeError("malformed answer (no features array)")
    if any(isinstance(l, dict) and l.get("rel") == "next" for l in data.get("links", []) or []):
        stop(f"{site} {param}: the new service's answer is paged; refusing a truncated answer")
    qmap = {"ICE": "Ice", "EQUIP": "Eqp"}
    amap = {"Provisional": "P", "Approved": "A"}
    series_ids = set()
    rows = []
    for f in feats:
        p = f.get("properties") or {}
        if p.get("statistic_id") != "00011":
            continue
        series_ids.add("" if p.get("time_series_id") is None else str(p.get("time_series_id")))
        quals = []
        if p.get("approval_status") in amap:
            quals.append(amap[p["approval_status"]])
        ql = p.get("qualifier")
        if isinstance(ql, str):
            ql = [ql]
        for code in ql or []:
            if isinstance(code, str) and code:
                quals.append(qmap.get(code, code))
        rows.append((p["time"], NO_DATA if p.get("value") is None else str(p.get("value")), quals))
    if len(series_ids) > 1:
        stop(f"{site} {param}: {len(series_ids)} series in the new service's answer")
    if not rows:
        raise RuntimeError("empty series (no rows with statistic 00011)")
    return rows, path, url


def fetch(site, param, label, mode, raw_dir, force_new):
    errors = []
    if not force_new:
        for attempt in (1, 2):
            try:
                rows, path, url = old_service(site, param, mode, raw_dir)
                time.sleep(PAUSE_S)
                return rows, "old", path, url, errors
            except SystemExit:
                raise
            except Exception as ex:  # noqa
                errors.append(f"old service, attempt {attempt}: {ex}")
                time.sleep(3.0 * attempt)
    for attempt in (1, 2):
        try:
            rows, path, url = new_service(site, param, mode, raw_dir)
            time.sleep(PAUSE_S)
            return rows, "new", path, url, errors
        except SystemExit:
            raise
        except Exception as ex:  # noqa
            errors.append(f"new service, attempt {attempt}: {ex}")
            time.sleep(3.0 * attempt)
    stop(f"{label}: no answer from either service: {errors}")


def main():
    args = sys.argv[1:]
    if not args or args[0] not in MODES:
        stop("usage: fetch_rise.py dry | dry new | real")
    mode = MODES[args[0]]
    force_new = len(args) > 1 and args[1] == "new"
    if force_new and args[0] != "dry":
        stop("'new' is for the dry run only")
    out_name = mode["out"] if not force_new else "readings_dryrun_new.csv"
    out_path = os.path.join(HERE, out_name)
    if args[0] == "real" and os.path.exists(out_path):
        stop("readings_rise.csv exists; the real request is made once")
    raw_dir = os.path.join(HERE, mode["raw"])
    os.makedirs(raw_dir, exist_ok=True)

    out = []
    for site, param, label in SERIES:
        rows, service, path, url, errors = fetch(site, param, label, mode, raw_dir, force_new)
        for e in errors:
            print("  note:", e)
        seen = set()
        n_absent = 0
        kept = []
        for date_time, raw_value, quals in rows:
            t_ms, t_iso = utc_ms(date_time)
            if t_ms in seen:
                stop(f"{label}: two readings at {t_iso}")
            seen.add(t_ms)
            absent = False
            try:
                x = float(raw_value)
                if x != x or x == float(NO_DATA):
                    absent = True
            except (TypeError, ValueError):
                absent = True
            if "Ice" in quals or "Eqp" in quals:
                absent = True
            n_absent += absent
            kept.append((t_iso, t_ms, site, param, "" if absent else raw_value, raw_value, ";".join(quals), service))
        kept.sort(key=lambda r: r[1])
        out.extend(kept)
        print(f"{label}: service {service}, {len(kept)} readings ({n_absent} absent), "
              f"{kept[0][0]} to {kept[-1][0]}, raw file {os.path.basename(path)}")
        print("  request:", url)

    with open(out_path, "x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["time_utc", "t_ms", "site", "parameter", "value", "value_raw", "qualifier", "service"])
        w.writerows(out)
    print("rows", len(out), "->", out_name)


if __name__ == "__main__":
    sys.exit(main())
