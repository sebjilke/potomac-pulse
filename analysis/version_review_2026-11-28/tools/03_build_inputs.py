#!/usr/bin/env python3
"""
Build, from the saved USGS pull (data/raw/usgs), the tick log (data/raw/supabase/tick_log.json) and the
v39 hourly file:
  data/readings_new_pull.csv   every reading of the new pull, time in UTC (long format)
  data/hourly_new_pull.csv     hourly values by the v39 rule (median of all readings in [T, T+1h), UTC) + counts
  data/hourly_S.csv            file S (Point of Rocks as the app saw it)
  data/hourly_R.csv            file R (corrected Point of Rocks all along)
  data/build_log.json          every number the README and report quote
Run:  python3 -I 03_build_inputs.py
Standard library only.
"""
import csv
import glob
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
DATA = os.path.join(WORK, "data")
ANALYSIS = os.path.dirname(WORK)
V39 = os.path.join(ANALYSIS, "rising-limb-travel-backtest", "hourly_backtest_data_v39.csv")
ARCHIVE = os.path.join(ANALYSIS, "por_revision_and_wave_2026-11-22", "data", "raw", "archive_old")
TICK = os.path.join(DATA, "raw", "supabase", "tick_log.json")
UTC = timezone.utc

LABELS = ["por_discharge", "por_temp", "monocacy", "goose", "broad_run", "seneca", "ef_stage", "lf_discharge", "lf_stage"]
SITEPARAM = {"01638500_00060": "por_discharge", "01638500_00010": "por_temp", "01643000_00060": "monocacy",
             "01644000_00060": "goose", "01644280_00060": "broad_run", "01645000_00060": "seneca",
             "01644148_00065": "ef_stage", "01646500_00060": "lf_discharge", "01646500_00065": "lf_stage"}
# v39 column -> (series label, decimals)
V39COL = {"por_now": ("por_discharge", 1), "ef_stage": ("ef_stage", 2), "lf_discharge": ("lf_discharge", 1),
          "lf_stage": ("lf_stage", 2), "water_temp_c": ("por_temp", 1), "monocacy": ("monocacy", 1),
          "goose": ("goose", 1), "broad_run": ("broad_run", 1), "seneca": ("seneca", 1)}
FIELDNAMES = ["timestamp", "por_now", "por_lagged", "ef_stage", "lf_discharge", "lf_stage", "water_temp_c",
              "monocacy", "goose", "broad_run", "seneca", "travel_time_h"]
PULL_START = datetime(2026, 10, 8, tzinfo=UTC)
V39_LAST = "2026-11-09 23:00"
R_FIRST = "2026-10-08 21:00"
SWITCH_LAST_OLD = "2026-11-13 17:00"     # last stamp whose S value is a pre-correction value
LOG_OLD_LAST_RUN = "2026-11-13 19:00"    # last run (hour) that still held an old reading (earlier study, REPORT s.3)

LOG = {}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse_answer(body):
    """-> list of (utc datetime, float value, timeSeries name, qualifiers tuple). Each reading's own offset is used."""
    out = []
    for ts in json.loads(body).get("value", {}).get("timeSeries", []):
        for blk in ts.get("values", []):
            for v in blk.get("value", []):
                try:
                    val = float(v["value"])
                except (ValueError, KeyError, TypeError):
                    continue
                if val <= -999990:
                    continue
                dt = datetime.fromisoformat(v["dateTime"])
                if dt.tzinfo is None:
                    raise RuntimeError("reading without offset: " + str(v))
                out.append((dt.astimezone(UTC), val, ts.get("name", ""), ",".join(v.get("qualifiers", []))))
    return out


def hourly_median(recs):
    b = defaultdict(list)
    for dt, val in recs:
        b[dt.replace(minute=0, second=0, microsecond=0)].append(val)
    return {k: (median(v), len(v)) for k, v in b.items()}


def cell(v, nd):
    return round(v, nd) if v is not None else ""


def hs(dt):
    return dt.strftime("%Y-%m-%d %H:%M")


def main():
    man = json.load(open(os.path.join(DATA, "raw", "usgs", "PULL_MANIFEST.json")))
    # ---------- 1. readings of the new pull ----------
    readings = defaultdict(list)   # label -> [(utc, val, name, qual)]
    outside = defaultdict(int)
    for fn, m in sorted(man["files"].items()):
        p = os.path.join(DATA, "raw", "usgs", fn)
        body = open(p, "rb").read()
        assert hashlib.sha256(body).hexdigest() == m["sha256"], fn
        label = SITEPARAM[fn[:14]]
        for r in parse_answer(body):
            if r[0] < PULL_START:
                outside[label] += 1      # asked window starts 2026-10-08 00:00Z; anything earlier is not used
                continue
            readings[label].append(r)
    end_utc = datetime.strptime(man["end_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
    over_end = {k: sum(1 for r in v if r[0] > end_utc) for k, v in readings.items()}
    LOG["pull_end_utc_requested"] = man["end_utc"]
    LOG["readings_before_window_dropped"] = dict(outside)
    LOG["readings_after_requested_end"] = over_end
    series_info = {}
    with open(os.path.join(DATA, "readings_new_pull.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["series", "time_utc", "value", "timeseries_name", "qualifiers"])
        for lab in LABELS:
            rs = sorted(readings[lab], key=lambda r: (r[0], r[2]))
            for dt, val, name, q in rs:
                w.writerow([lab, dt.strftime("%Y-%m-%dT%H:%M:%SZ"), repr(val) if val != int(val) else int(val), name, q])
            times = [r[0] for r in rs]
            alltimes = sorted(set(times))
            gaps = []   # gaps of more than 15 minutes between consecutive distinct times
            for a, b in zip(alltimes, alltimes[1:]):
                if b - a > timedelta(minutes=15):
                    gaps.append((a.strftime("%Y-%m-%dT%H:%M"), b.strftime("%Y-%m-%dT%H:%M"), int((b - a).total_seconds() // 60)))
            series_info[lab] = {"readings": len(rs), "distinct_times": len(alltimes),
                                "timeseries_names": sorted({r[2] for r in rs}),
                                "first_utc": alltimes[0].strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "last_utc": alltimes[-1].strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "dupe_time_readings": len(rs) - len(alltimes),
                                "gaps_over_15min": gaps,
                                "minutes_not_on_quarter_hour": sum(1 for t in alltimes if t.minute % 15 or t.second)}
    LOG["series"] = series_info
    # ---------- 2. hourly values, v39 rule ----------
    hourly = {lab: hourly_median([(r[0], r[1]) for r in readings[lab]]) for lab in LABELS}
    # last complete hour: min over series of the last reading; hour H complete if that min >= H + 45 min
    min_last = min(max(r[0] for r in readings[lab]) for lab in LABELS)
    fl = min_last.replace(minute=0, second=0, microsecond=0)
    last_complete = fl if min_last >= fl + timedelta(minutes=45) else fl - timedelta(hours=1)
    LOG["min_over_series_of_last_reading_utc"] = min_last.strftime("%Y-%m-%dT%H:%M:%SZ")
    LOG["last_complete_hour"] = hs(last_complete)
    all_hours = sorted(set().union(*[set(hourly[l]) for l in LABELS]))
    with open(os.path.join(DATA, "hourly_new_pull.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["timestamp"] + [c for l in LABELS for c in (l, "n_" + l)])
        for t in all_hours:
            row = [hs(t)]
            for lab in LABELS:
                nd = 2 if lab in ("ef_stage", "lf_stage") else 1
                if t in hourly[lab]:
                    row += [round(hourly[lab][t][0], nd), hourly[lab][t][1]]
                else:
                    row += ["", 0]
            w.writerow(row)
    LOG["hourly_new_pull_rows"] = len(all_hours)
    LOG["hourly_counts_per_hour_by_series"] = {l: dict(sorted(defaultdict(int, {n: sum(1 for t in hourly[l] if hourly[l][t][1] == n) for n in {v[1] for v in hourly[l].values()}}).items())) for l in LABELS}

    def new_cell(col, t):
        lab, nd = V39COL[col]
        v = hourly[lab].get(t)
        return cell(v[0], nd) if v else ""

    def new_row_base(t):
        """Row from the new pull in the v39 layout, row driver as in v39 (PoR>0 or LF>0). por_now = corrected value."""
        por = hourly["por_discharge"].get(t)
        lf = hourly["lf_discharge"].get(t)
        has_por = por is not None and por[0] > 0
        has_lf = lf is not None and lf[0] > 0
        if not has_por and not has_lf:
            return None
        return {"timestamp": hs(t), "por_now": cell(por[0], 1) if has_por else "", "por_lagged": "",
                "ef_stage": new_cell("ef_stage", t), "lf_discharge": cell(lf[0], 1) if has_lf else "",
                "lf_stage": new_cell("lf_stage", t), "water_temp_c": new_cell("water_temp_c", t),
                "monocacy": new_cell("monocacy", t), "goose": new_cell("goose", t),
                "broad_run": new_cell("broad_run", t), "seneca": new_cell("seneca", t), "travel_time_h": ""}

    # ---------- 3. pre-correction sources ----------
    # (a) archive_old: hourly medians of the pre-correction PoR flow record, v39 rule
    arch = []
    for p in sorted(glob.glob(os.path.join(ARCHIVE, "01638500_00060_*.json"))):
        arch += [(r[0], r[1]) for r in parse_answer(open(p, "rb").read())]
    arch_h = hourly_median(arch)
    arch_last = max(r[0] for r in arch)
    LOG["archive_old_por_flow"] = {"readings": len(arch), "first_utc": min(r[0] for r in arch).strftime("%Y-%m-%dT%H:%MZ"),
                                   "last_utc": arch_last.strftime("%Y-%m-%dT%H:%MZ")}
    v39_lines = open(V39, "rb").read().decode("utf-8").split("\n")
    assert v39_lines[-1] == ""
    v39_header, v39_rows = v39_lines[0], v39_lines[1:-1]
    assert v39_header == ",".join(FIELDNAMES)
    v39_por = {}
    for ln in v39_rows:
        c = ln.split(",")
        v39_por[c[0]] = c[1]
    assert v39_rows[-1].startswith(V39_LAST)
    # compare archive hourly medians with v39 por_now where archive covers the hour (2026-06-12 on)
    cmp_n = cmp_diff = 0
    diffs = []
    for t, (v, n) in sorted(arch_h.items()):
        k = hs(t)
        if k < "2026-07-21 00:00" or k > V39_LAST or k not in v39_por:
            continue
        cmp_n += 1
        a = cell(v, 1) if v > 0 else ""
        if str(a) != v39_por[k]:
            cmp_diff += 1
            diffs.append((k, a, v39_por[k]))
    LOG["archive_vs_v39_por_now"] = {"hours_compared_2026-07-21_to_2026-11-09": cmp_n, "differing": cmp_diff, "examples": diffs[:10]}
    # (b) job log
    tick = json.load(open(TICK))
    runs = []
    for r in tick:
        d = r["data"]
        por = d.get("in", {}).get("por") or {}
        runs.append({"created_at": r["created_at"], "run": d.get("at"), "q": por.get("q"), "qT": por.get("qT"), "src": d.get("src")})
    LOG["tick_log_rows"] = len(runs)
    # raw pull readings of PoR flow by exact time (all time series)
    por_by_time = defaultdict(list)
    for dt, val, name, q in readings["por_discharge"]:
        por_by_time[dt].append(val)
    logged = []   # old-phase logged readings
    for r in runs:
        qT = datetime.fromtimestamp(r["qT"] / 1000, UTC) if r["qT"] is not None else None
        run_hour = r["created_at"][:13].replace("T", " ") + ":00"
        r["qT_dt"] = qT
        new_at = por_by_time.get(qT)
        r["new_pull_value_at_qT"] = median(new_at) if new_at else None
        r["ratio_new_over_logged"] = (r["new_pull_value_at_qT"] / r["q"]) if (new_at and r["q"]) else None
        r["phase"] = "old" if run_hour <= LOG_OLD_LAST_RUN else "post"
    old_runs = [r for r in runs if r["phase"] == "old"]
    LOG["tick_log_old_phase_runs"] = len(old_runs)
    # ratio by day for old runs and for post runs near the switch
    bd = defaultdict(list)
    for r in old_runs:
        if r["ratio_new_over_logged"]:
            bd[r["qT_dt"].strftime("%Y-%m-%d")].append(r["ratio_new_over_logged"])
    LOG["logged_old_runs_ratio_new_over_logged_by_day"] = {d: {"n": len(v), "min": round(min(v), 4), "median": round(median(v), 4), "max": round(max(v), 4)} for d, v in sorted(bd.items())}
    LOG["logged_old_runs_without_new_pull_reading_at_qT"] = sum(1 for r in old_runs if r["ratio_new_over_logged"] is None)
    LOG["runs_around_switch"] = [{"created_at": r["created_at"], "qT": r["qT_dt"].strftime("%Y-%m-%d %H:%M"), "q_logged": r["q"], "new_pull_at_qT": r["new_pull_value_at_qT"], "ratio": None if r["ratio_new_over_logged"] is None else round(r["ratio_new_over_logged"], 4)}
                                 for r in runs if "2026-11-13 14:" <= r["created_at"][:16].replace("T", " ") <= "2026-11-13 22:"]
    post = [r for r in runs if r["phase"] == "post" and r["ratio_new_over_logged"] is not None]
    pr = [r["ratio_new_over_logged"] for r in post]
    LOG["logged_post_runs_ratio_new_over_logged"] = {"n": len(pr), "min": round(min(pr), 6), "median": round(median(pr), 6), "max": round(max(pr), 6),
                                                       "n_not_exactly_1": sum(1 for x in pr if abs(x - 1) > 1e-9)}
    # hour map for old-phase logged readings
    by_hour = defaultdict(dict)    # hour -> {qT: set(q)}
    for r in old_runs:
        if r["q"] is None or r["qT_dt"] is None:
            continue
        h = hs(r["qT_dt"].replace(minute=0, second=0, microsecond=0))
        by_hour[h].setdefault(r["qT_dt"], set()).add(r["q"])
    conflicts = [(h, {t.strftime("%H:%M:%S"): sorted(qs) for t, qs in d.items()}) for h, d in by_hour.items() if any(len(qs) > 1 for qs in d.values())]
    multi = [(h, {t.strftime("%H:%M:%S"): sorted(qs) for t, qs in d.items()}) for h, d in by_hour.items() if len(d) > 1]
    LOG["logged_same_reading_disagreement_hours"] = conflicts
    LOG["logged_hours_with_more_than_one_distinct_reading_time"] = multi
    if conflicts:
        LOG["STOP"] = "the same logged reading carries two different values"
        json.dump(LOG, open(os.path.join(DATA, "build_log.json"), "w"), indent=1, default=str)
        print("STOP: same reading time, two values; see build_log.json")
        return 2
    # Hours in which the log holds two DIFFERENT readings (different reading times, e.g. 11:25 and 11:55): the brief
    # expected the runs to agree; they cannot, they are different readings. Rule used (the v39 rule applied to the
    # logged readings): the median of the distinct logged readings of the hour (for two readings, their mean).
    log_hour_val = {}
    for h, d in by_hour.items():
        vals = [next(iter(qs)) for qs in d.values()]
        log_hour_val[h] = median(vals)
    LOG["rule_for_hours_with_two_distinct_logged_readings"] = "median of the distinct logged readings in the hour"
    LOG["logged_hours_with_a_reading"] = len(log_hour_val)
    LOG["logged_first_hour"] = min(log_hour_val)
    LOG["logged_last_hour"] = max(log_hour_val)

    # ---------- 4. new rows ----------
    first_new = datetime(2026, 11, 10, 0, 0, tzinfo=UTC)
    new_rows = []   # dicts with R's por (corrected) in por_now; S's por set below
    t = first_new
    while t <= last_complete:
        b = new_row_base(t)
        if b is not None:
            new_rows.append(b)
        t += timedelta(hours=1)
    s_blank_hours = []
    s_por = {}
    for b in new_rows:
        k = b["timestamp"]
        if k <= SWITCH_LAST_OLD:
            if k in log_hour_val:
                s_por[k] = log_hour_val[k]
            else:
                s_por[k] = ""
                s_blank_hours.append(k)
        else:
            s_por[k] = b["por_now"]
    # stamps in the new rows without any row (row driver) between first_new and last_complete
    LOG["new_rows"] = len(new_rows)
    LOG["new_rows_expected_hours"] = int((last_complete - first_new).total_seconds() // 3600) + 1
    LOG["S_por_now_blank_hours_pre_switch_no_logged_reading"] = {"count": len(s_blank_hours), "first": s_blank_hours[:1], "last": s_blank_hours[-1:], "all": s_blank_hours}
    # switch hour facts
    LOG["switch"] = {"last_stamp_with_pre_correction_value": SWITCH_LAST_OLD, "first_stamp_with_corrected_value": "2026-11-13 18:00",
                     "logged_reading_in_hour_2026-11-13 17:00": log_hour_val.get("2026-11-13 17:00"),
                     "logged_reading_in_hour_2026-11-13 18:00": log_hour_val.get("2026-11-13 18:00")}

    def fmt(vals, fl=None):
        return ",".join(str(vals[c]) for c in FIELDNAMES)

    def fmtlogged(q):
        return "" if q == "" else str(float(q))

    s_new_lines, r_new_lines = [], []
    for b in new_rows:
        k = b["timestamp"]
        rs = dict(b)
        rs["por_now"] = fmtlogged(s_por[k]) if k <= SWITCH_LAST_OLD else s_por[k]
        s_new_lines.append(fmt(rs))
        rr = dict(b)   # por_now corrected for all of the new rows
        r_new_lines.append(fmt(rr))
    # R: v39 rows with por_now replaced from R_FIRST to V39_LAST; new rows <= SWITCH_LAST_OLD already corrected (b["por_now"]); beyond: identical
    # In v39 range: R por = corrected hourly from new pull, using the same rows (row exists in v39)
    r_v39_lines = []
    r_missing = []
    changed_v39 = 0
    for ln in v39_rows:
        c = ln.split(",")
        k = c[0]
        if R_FIRST <= k <= V39_LAST:
            tt = datetime.strptime(k, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
            hv = hourly["por_discharge"].get(tt)
            if hv is None or not hv[0] > 0:
                r_missing.append(k)      # no corrected value: R keeps S's cell (reported)
            else:
                c[1] = str(cell(hv[0], 1))
                changed_v39 += 1
        r_v39_lines.append(",".join(c))
    LOG["R_v39_range_hours_without_corrected_value_keep_S_cell"] = r_missing
    # R rows <= SWITCH_LAST_OLD in new rows: corrected from new pull (b["por_now"]); if the corrected hour is blank
    # (row exists only by LF), R's cell is blank too (same as the pull).
    S_lines = [v39_header] + v39_rows + s_new_lines
    R_lines = [v39_header] + r_v39_lines + r_new_lines
    with open(os.path.join(DATA, "hourly_S.csv"), "w", newline="") as f:
        f.write("\n".join(S_lines) + "\n")
    with open(os.path.join(DATA, "hourly_R.csv"), "w", newline="") as f:
        f.write("\n".join(R_lines) + "\n")

    # ---------- 5. verification of S and R ----------
    S = [l.split(",") for l in S_lines[1:]]
    R = [l.split(",") for l in R_lines[1:]]
    assert len(S) == len(R)
    # S first rows equal v39 byte for byte
    assert S_lines[0:len(v39_rows) + 1] == [v39_header] + v39_rows
    assert open(os.path.join(DATA, "hourly_S.csv"), "rb").read().startswith(open(V39, "rb").read())
    LOG["S_prefix_is_v39_bytes"] = True
    diff_cells = []
    diff_rows_other = 0
    for s, r in zip(S, R):
        assert s[0] == r[0]
        for j, (a, b) in enumerate(zip(s, r)):
            if a != b:
                diff_cells.append((s[0], FIELDNAMES[j], a, b))
    LOG["S_rows"] = len(S)
    LOG["R_rows"] = len(R)
    LOG["diff_cells_total"] = len(diff_cells)
    LOG["diff_cells_columns"] = sorted({d[1] for d in diff_cells})
    LOG["diff_cells_first_stamp"] = min(d[0] for d in diff_cells)
    LOG["diff_cells_last_stamp"] = max(d[0] for d in diff_cells)
    LOG["diff_cells_outside_R_FIRST_to_SWITCH_LAST_OLD"] = [d for d in diff_cells if not (R_FIRST <= d[0] <= SWITCH_LAST_OLD)]
    LOG["diff_cells_S_blank"] = [d[0] for d in diff_cells if d[2] == ""]
    LOG["diff_cells_R_blank"] = [d[0] for d in diff_cells if d[3] == ""]
    # cells in the window R_FIRST..SWITCH_LAST_OLD that do NOT differ
    window = [(s, r) for s, r in zip(S, R) if R_FIRST <= s[0] <= SWITCH_LAST_OLD]
    LOG["rows_in_window"] = len(window)
    LOG["window_rows_por_identical"] = sum(1 for s, r in window if s[1] == r[1])
    # ratio R/S by week (Monday start), both non-blank and S > 0
    wk = defaultdict(list)
    for s, r in window:
        if s[1] != "" and r[1] != "" and float(s[1]) > 0:
            d = datetime.strptime(s[0], "%Y-%m-%d %H:%M")
            mon = (d - timedelta(days=d.weekday())).strftime("%Y-%m-%d")
            wk[mon].append(float(r[1]) / float(s[1]))
    LOG["ratio_R_over_S_by_week_monday_start"] = {w: {"n": len(v), "min": round(min(v), 4), "median": round(median(v), 4), "max": round(max(v), 4)} for w, v in sorted(wk.items())}
    # last 2 days before the window start and after: confirm identity before R_FIRST
    LOG["identical_before_R_FIRST"] = all(s == r for s, r in zip(S, R) if s[0] < R_FIRST)
    LOG["identical_after_SWITCH_LAST_OLD"] = all(s == r for s, r in zip(S, R) if s[0] > SWITCH_LAST_OLD)
    # blank counts in new rows
    for nm, rows in (("S", S), ("R", R)):
        new_part = [x for x in rows if x[0] >= "2026-11-10 00:00"]
        LOG[nm + "_new_rows_blank_by_column"] = {FIELDNAMES[j]: sum(1 for x in new_part if x[j] == "") for j in range(1, 12)}
    LOG["files"] = {n: {"sha256": sha(os.path.join(DATA, n)), "bytes": os.path.getsize(os.path.join(DATA, n)),
                        "lines": sum(1 for _ in open(os.path.join(DATA, n), "rb"))}
                    for n in ("readings_new_pull.csv", "hourly_new_pull.csv", "hourly_S.csv", "hourly_R.csv")}
    # logged-run detail table for S switch (kept in the log for audit)
    json.dump(LOG, open(os.path.join(DATA, "build_log.json"), "w"), indent=1, default=str)
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
