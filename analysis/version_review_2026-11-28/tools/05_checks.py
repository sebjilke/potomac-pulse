#!/usr/bin/env python3
"""Checks after the replays (point 6). Writes data/fidelity_S_vs_log.csv and data/checks_replay.json.
Args: scratch folder holding the regression run of the original v39 file (regress_v39/).
Run: python3 -I 05_checks.py <scratch_regress_dir>"""
import csv, hashlib, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); DATA = os.path.join(WORK, "data"); ANALYSIS = os.path.dirname(WORK)
REG = sys.argv[1]
OLD = os.path.join(ANALYSIS, "onset_correction_2026-11-25", "replay_L")
S = os.path.join(WORK, "replay_S"); R = os.path.join(WORK, "replay_R")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
out = {}
# 1. regression: tool on original v39 file vs existing replay
out["regression_vs_onset_correction_replay_L"] = {n: {"scratch_sha256": sha(os.path.join(REG, n)), "existing_sha256": sha(os.path.join(OLD, n)), "identical": sha(os.path.join(REG, n)) == sha(os.path.join(OLD, n))} for n in ("shadow_L.csv", "learn_L.csv", "bins_L.csv")}
# 2. rows before 2026-10-01, S vs R vs existing; 3. first differing hour S vs R
def lines(p):
    with open(p, "rb") as f:
        for ln in f: yield ln
fS, fR, fO = lines(os.path.join(S, "shadow_L.csv")), lines(os.path.join(R, "shadow_L.csv")), lines(os.path.join(OLD, "shadow_L.csv"))
hS, hR, hO = next(fS), next(fR), next(fO)
out["shadow_header_S_equals_R_equals_existing"] = hS == hR == hO
header = hS.decode().rstrip("\n").split(",")
n_pre = bad_SR = bad_SO = 0
first_diff = None; first_diff_cols = None; n_rows_S = n_rows_R = 0; diff_rows = 0
last_pre_ts = None
# existing replay has no rows after 2026-11-09; stream S/R pairwise, existing only while it lasts
exist_done = False
nO = 0
for a, b in zip(fS, fR):
    n_rows_S += 1
    ts = a[:16].decode()
    assert ts == b[:16].decode(), (ts, b[:16])
    if ts < "2026-10-01":
        n_pre += 1
        o = next(fO)
        nO += 1
        if a != b: bad_SR += 1
        if a != o: bad_SO += 1
        last_pre_ts = ts
    if a != b:
        diff_rows += 1
        if first_diff is None:
            first_diff = ts
            ca, cb = a.decode().rstrip("\n").split(","), b.decode().rstrip("\n").split(",")
            first_diff_cols = [header[i] for i in range(len(ca)) if ca[i] != cb[i]]
out["rows_before_2026-10-01"] = {"count": n_pre, "S_differs_from_R": bad_SR, "S_differs_from_existing_replay": bad_SO, "last_ts": last_pre_ts}
out["first_differing_row_S_vs_R"] = {"predTs": first_diff, "columns_differing_in_that_row": first_diff_cols}
out["shadow_rows_S"] = n_rows_S; out["shadow_rows_differing_S_vs_R"] = diff_rows
# 6. fidelity table
want = {}
tick = json.load(open(os.path.join(DATA, "raw", "supabase", "tick_log.json")))
hours = set()
for r in tick:
    d = r["data"]; at = d.get("at") or r["created_at"]
    hours.add(datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%d %H:00"))
RCOLS = ["predTs", "status", "statusDetail", "lfQ", "lfSrcTs", "porQ", "porSrcTs", "rawFinalCFS", "rawUnc", "correctionApplied", "corrUsed", "predictedCFS", "ceilingApplied", "lfCap", "flowState", "flowBin"]
rep = {}
with open(os.path.join(S, "shadow_L.csv"), newline="") as f:
    rd = csv.DictReader(f)
    for row in rd:
        k = row["predTs"][:13].replace("T", " ") + ":00"
        if k in hours:
            rep[k] = {c: row[c] for c in RCOLS}
def g(d, *path):
    for p in path:
        if not isinstance(d, dict) or p not in d: return ""
        d = d[p]
    return "" if d is None else d
LC = [("log_in_lf_q", ("in", "lf", "q")), ("log_in_por_q", ("in", "por", "q")), ("log_raw_cfs", ("raw", "cfs")), ("log_corr_c", ("corr", "c")), ("log_corr_unc", ("corr", "unc")), ("log_final_cfs", ("final", "cfs")), ("log_ceil_bound", ("ceil", "bound")), ("log_corr_st", ("corr", "st")), ("log_corr_bin", ("corr", "bin"))]
nrows = nomatch = 0; status_counts = {}
with open(os.path.join(DATA, "fidelity_S_vs_log.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["run_at_utc", "run_hour", "log_out", "log_ver"] + [c for c, _ in LC] + ["replay_" + c for c in RCOLS])
    for r in tick:
        d = r["data"]; at = d.get("at") or r["created_at"]
        hr = datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%d %H:00")
        rp = rep.get(hr)
        nrows += 1
        if rp is None: nomatch += 1
        else: status_counts[rp["status"]] = status_counts.get(rp["status"], 0) + 1
        w.writerow([at, hr, g(d, "out"), g(d, "ver")] + [g(d, *p) for _, p in LC] + [(rp[c] if rp else "") for c in RCOLS])
out["fidelity_table"] = {"rows": nrows, "runs_without_replay_row": nomatch, "replay_row_status_counts": status_counts, "first_run": tick[0]["data"].get("at"), "last_run": tick[-1]["data"].get("at")}
# hashes
files = {}
for d, nm in ((S, "replay_S"), (R, "replay_R")):
    for n in ("shadow_L.csv", "learn_L.csv", "bins_L.csv", "counts_L.txt", "stdout.txt"):
        p = os.path.join(d, n); files[nm + "/" + n] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
for n in ("shadow_L.csv", "learn_L.csv", "bins_L.csv", "counts_L.txt", "stdout.txt"):
    p = os.path.join(REG, n); files["scratch_regress_v39/" + n] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
for n in ("fidelity_S_vs_log.csv",):
    p = os.path.join(DATA, n); files["data/" + n] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
out["files"] = files
json.dump(out, open(os.path.join(DATA, "checks_replay.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
