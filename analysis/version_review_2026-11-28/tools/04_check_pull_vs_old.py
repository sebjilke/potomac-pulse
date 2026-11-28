#!/usr/bin/env python3
"""Checks of the new pull against the pre-correction archive (reading by reading, time stamps in UTC) and against the
v39 hourly file. Writes data/check_pull_vs_old.json. Run: python3 -I 04_check_pull_vs_old.py"""
import csv, glob, json, os, sys
from collections import defaultdict
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE); DATA = os.path.join(WORK, "data"); ANALYSIS = os.path.dirname(WORK)
ARCH = os.path.join(ANALYSIS, "por_revision_and_wave_2026-11-22", "data", "raw", "archive_old")
V39 = os.path.join(ANALYSIS, "rising-limb-travel-backtest", "hourly_backtest_data_v39.csv")
sys.path.insert(0, HERE)
import importlib.util
spec = importlib.util.spec_from_file_location("b3", os.path.join(HERE, "03_build_inputs.py")); b3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b3)
START = datetime(2026, 10, 8, tzinfo=timezone.utc); END = datetime(2026, 11, 10, tzinfo=timezone.utc)
out = {}
new = defaultdict(dict)
for row in csv.DictReader(open(os.path.join(DATA, "readings_new_pull.csv"))):
    t = datetime.strptime(row["time_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    new[row["series"]][t] = float(row["value"])
for key, lab in b3.SITEPARAM.items():
    old = {}
    for p in sorted(glob.glob(os.path.join(ARCH, key + "_*.json"))):
        for dt, v, n, q in b3.parse_answer(open(p, "rb").read()):
            if START <= dt < END:
                old[dt] = v
    nw = {t: v for t, v in new[lab].items() if START <= t < END}
    common = set(old) & set(nw)
    diff = [t for t in common if old[t] != nw[t]]
    out[lab] = {"old_readings_oct8_to_nov9": len(old), "new_readings_same_window": len(nw), "times_in_both": len(common),
                "times_only_old": len(set(old) - set(nw)), "times_only_new": len(set(nw) - set(old)),
                "values_differ": len(diff),
                "first_differ": min(diff).strftime("%Y-%m-%dT%H:%MZ") if diff else None}
    if lab == "por_discharge":
        ds = sorted(diff)
        out[lab]["ratio_new_over_old_first_last_differing"] = [round(nw[ds[0]] / old[ds[0]], 4), round(nw[ds[-1]] / old[ds[-1]], 4)] if ds else None
        out[lab]["times_equal_before_first_differ"] = len([t for t in common if t < ds[0]]) if ds else None
        out[lab]["last_time_equal"] = max(t for t in common if old[t] == nw[t]).strftime("%Y-%m-%dT%H:%MZ") if ds else None
# hourly new pull vs v39 columns, stamps 2026-10-08 00:00 .. 2026-11-09 23:00
v39 = {r["timestamp"]: r for r in csv.DictReader(open(V39))}
hp = {r["timestamp"]: r for r in csv.DictReader(open(os.path.join(DATA, "hourly_new_pull.csv")))}
cols = {"ef_stage": "ef_stage", "lf_discharge": "lf_discharge", "lf_stage": "lf_stage", "water_temp_c": "por_temp", "monocacy": "monocacy", "goose": "goose", "broad_run": "broad_run", "seneca": "seneca"}
res = {}
for c, lab in cols.items():
    n = d = 0; ex = []
    for k, r in v39.items():
        if "2026-10-08 00:00" <= k <= "2026-11-09 23:00":
            a = r[c]; b = hp[k][lab] if k in hp else ""
            n += 1
            if a != b:
                d += 1
                if len(ex) < 5: ex.append((k, a, b))
    res[c] = {"hours": n, "differing": d, "examples": ex}
out["hourly_new_pull_vs_v39_other_columns"] = res
ks = [k for k in v39 if "2026-10-08 00:00" <= k <= "2026-11-09 23:00"]
out["v39_rows_in_window"] = len(ks)
out["new_pull_hours_in_window"] = sum(1 for k in hp if "2026-10-08 00:00" <= k <= "2026-11-09 23:00")
json.dump(out, open(os.path.join(DATA, "check_pull_vs_old.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
