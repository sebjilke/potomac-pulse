#!/usr/bin/env python3
"""
Stopping checks 1 to 4 of the plan (analysis/sealed_rise_2026-11-30/PLAN.md, section 9) on the pulled log,
and the two row counts. Reads only tick_log_rise.csv and the creek look's tick_log_event.csv.

Run:  python3 -I check_pull.py      (exit 0 = all stopping checks pass; exit 1 = stop)
"""
import csv
import hashlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "tick_log_rise.csv")
CREEK = os.path.join(HERE, "..", "..", "creek_look_2026-11-27", "data", "tick_log_event.csv")
MD5_RETURNED = "071ce797e01a272bb3fe8f629c6564b5"


def rnd(x):
    return math.floor(x + 0.5)


def hours(first, last):
    """Hour names from first to last, both included, e.g. 2026-11-28T12."""
    from datetime import datetime, timedelta
    a = datetime.strptime(first, "%Y-%m-%dT%H")
    b = datetime.strptime(last, "%Y-%m-%dT%H")
    out = []
    while a <= b:
        out.append(a.strftime("%Y-%m-%dT%H"))
        a += timedelta(hours=1)
    return out


fails = []
notes = []

# 1. MD5
with open(LOG, "rb") as f:
    md5 = hashlib.md5(f.read()).hexdigest()
print("check 1: md5 of the saved file", md5, "returned", MD5_RETURNED, "->", "pass" if md5 == MD5_RETURNED else "FAIL")
if md5 != MD5_RETURNED:
    fails.append("check 1")

with open(LOG, newline="") as f:
    rows = list(csv.DictReader(f))
print("rows:", len(rows))

# counts per window and the hours present
by_hour = {}
for r in rows:
    by_hour.setdefault(r["tick"][:13], []).append(r)
for name, first, last, want in (("creek-fed window with its three runs before", "2026-11-26T09", "2026-11-27T18", 34),
                                ("main-stem window with its three runs before", "2026-11-28T09", "2026-11-30T12", 52)):
    hs = hours(first, last)
    have = [h for h in hs if h in by_hour]
    missing = [h for h in hs if h not in by_hour]
    double = [h for h in hs if len(by_hour.get(h, [])) > 1]
    n = sum(len(by_hour.get(h, [])) for h in hs)
    print(f"{name}: {n} rows (expected {want}); hours with a run {len(have)} of {len(hs)}; missing {missing}; two rows in one hour {double}")
outside = [r["tick"] for r in rows if r["tick"][:13] not in set(hours("2026-11-26T09", "2026-11-27T18") + hours("2026-11-28T09", "2026-11-30T12"))]
print("rows outside both windows:", outside)
print("out values:", sorted({r["out"] for r in rows}))

# 2. the run of hour 2026-11-28T20
r20 = by_hour.get("2026-11-28T20", [])
if len(r20) != 1:
    fails.append("check 2 (no single row for hour 2026-11-28T20)")
else:
    r = r20[0]
    c2 = [
        ("rnd(raw.cfs) = 20541", rnd(float(r["raw_cfs"])) == 20541),
        ("rnd(corr.c) = 4062", rnd(float(r["corr_c"])) == 4062),
        ("corr.unc within 1.0 of 16479", abs(float(r["corr_unc"]) - 16479) <= 1.0),
        ("in.lf.q = 12400", float(r["lf_q"]) == 12400),
        ("ceil.lim = 14880", float(r["ceil_lim"]) == 14880),
        ("final.cfs = 14880", float(r["final_cfs"]) == 14880),
        ("ceil.bound true", r["ceil_bound"] == "true"),
    ]
    for label, ok in c2:
        print("check 2:", label, "->", "pass" if ok else "FAIL")
        if not ok:
            fails.append("check 2: " + label)

# 3. creek-fed rows equal the creek look's file on every shared column
with open(CREEK, newline="") as f:
    creek = {r["tick"]: r for r in csv.DictReader(f)}
shared = None
n_cmp = 0
n_diff = 0
n_absent = 0
for r in rows:
    if not ("2026-11-26T09" <= r["tick"][:13] <= "2026-11-27T18"):
        continue
    c = creek.get(r["tick"])
    if c is None:
        n_absent += 1
        continue
    if shared is None:
        shared = [k for k in r.keys() if k in c]
    n_cmp += 1
    for k in shared:
        if r[k] != c[k]:
            n_diff += 1
            print("check 3: difference", r["tick"], k, repr(c[k]), "->", repr(r[k]))
print(f"check 3: {n_cmp} creek-fed rows compared on {len(shared or [])} shared columns; differences {n_diff}; rows not in the creek look's file {n_absent} ->",
      "pass" if (n_diff == 0 and n_absent == 0 and n_cmp == 34) else "FAIL")
if not (n_diff == 0 and n_absent == 0 and n_cmp == 34):
    fails.append("check 3")

# 4. the cap fields agree with each other on every run with an estimate
n4 = 0
bad4 = []
near = []
for r in rows:
    if r["out"] != "predicted":
        continue
    n4 += 1
    unc, lim, lf, fin = float(r["corr_unc"]), float(r["ceil_lim"]), float(r["lf_q"]), float(r["final_cfs"])
    bound = r["ceil_bound"] == "true"
    if bound != (unc > lim):
        if abs(unc - lim) <= 0.1:
            near.append((r["tick"], unc, lim, bound))
        else:
            bad4.append((r["tick"], "bound against corr.unc > ceil.lim", unc, lim, bound))
    if abs(lim - 1.2 * lf) > 0.05:
        bad4.append((r["tick"], "ceil.lim against 1.2 x lf", lim, 1.2 * lf))
    if bound and abs(fin - rnd(lim)) > 1:
        bad4.append((r["tick"], "final against rnd(ceil.lim) on a capped run", fin, rnd(lim)))
print(f"check 4: {n4} runs with an estimate; failures {len(bad4)}; within 0.1 and disagreeing (reported, not stopping) {len(near)} ->",
      "pass" if not bad4 else "FAIL")
for b in bad4:
    print("  ", b)
for b in near:
    print("   near:", b)
if bad4:
    fails.append("check 4")

# for the record: capped runs per window (a count of rows, not a result)
for name, lo, hi in (("creek-fed window", "2026-11-26T12", "2026-11-27T18"), ("main-stem window", "2026-11-28T12", "2026-11-30T12")):
    w = [r for r in rows if lo <= r["tick"][:13] <= hi]
    print(f"{name}: {len(w)} runs, cap holding on {sum(r['ceil_bound'] == 'true' for r in w)}")

print("STOP:" if fails else "all stopping checks 1 to 4 pass", fails if fails else "")
sys.exit(1 if fails else 0)
