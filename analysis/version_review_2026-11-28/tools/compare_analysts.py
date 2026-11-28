#!/usr/bin/env python3
"""Mechanical comparison of the two analysts' output files of the version review (step replay, S against R)
(ANALYSIS_SPEC.md version 1.1, section 12, with the file list of section 10).

Usage:
    python3 -I tools/compare_analysts.py [PY_DIR R_DIR]      (defaults: ../py and ../r next to this tools/ folder)
    python3 -I tools/compare_analysts.py --self-test

Looks at the 8 .csv files of 10 in the two folders (other files are ignored; a .csv of another name on one side
only is a difference). Per file: presence, empty file, raw-byte guards (no BOM, no quote, no CR, final newline, UTF-8),
header, number of data rows, field count, key columns (expected values in the expected order, both sides), format guards
on every integer and decimal cell (blank, or an integer in an I column, or %.6f in a D column, never -0.000000, no
leading/trailing space), then the comparison: checks.csv, row_accounting.csv and table5_outage.csv must be equal as
text (tolerance 0); the other five compare integer and text columns as text and D columns within 0.01 absolute (a
different number of decimals is a FORMAT difference, a blank against a number a difference). In table2_reading.csv
the columns measure, yardstick, n_S, n_R, fidelity_pass and label are text or integer columns and so are compared as
text; its decimal columns (mape_S, mape_R, ratio_R_over_S) get the tolerance. After the files, if both checks.csv
exist, one line reports the rows with result F on each side (report only; it does not change AGREE or DIFFER).
Per file one line: IDENTICAL (byte for byte) | EQUAL WITHIN TOLERANCE | DIFFER, each with "BYTE-IDENTICAL: yes|no";
then a SUMMARY line; the last line is exactly AGREE or DIFFER. Exit status 0 only for AGREE, 1 for DIFFER, 2 for usage.
Standard library only.
"""
import argparse
import contextlib
import datetime
import io
import os
import re
import sys
import tempfile

TOL_MICRO = 10000   # 0.01 in units of 1e-6
RE_INT = re.compile(r"^-?[0-9]+$")
RE_DEC = re.compile(r"^-?[0-9]+\.[0-9]{6}$")
RE_NEGZERO = re.compile(r"(?<![0-9.])-0\.000000(?![0-9])")
BAD_TOKENS = {"na", "nan", "-nan", "+nan", "nan(ind)", "inf", "-inf", "+inf", "infinity", "-infinity", "+infinity",
              "null", "n/a"}
MAXPRINT = 8

# ---------------------------------------------------------------- column types (12.1)
TEXT_COLS = set("scope key stretch run measure yardstick label day cell split variable item id description expected "
                "got result condition".split())
INT_COLS = set("n_hours n_y1 n_y2 n_capped n_S n_R fidelity_pass count_end n_scored n_hard_skipped n pass step "
               "rows_in rows_dropped rows_left".split())

# ---------------------------------------------------------------- expected structure (sections 4 to 8, 10, 11, 13)
def _dates(first, last):
    d, out = first, []
    while d <= last:
        out.append(d.isoformat())
        d += datetime.timedelta(days=1)
    return out


DAYS_T1 = _dates(datetime.date(2026, 10, 1), datetime.date(2026, 11, 28))     # 59 days
DAYS_T3 = _dates(datetime.date(2026, 10, 8), datetime.date(2026, 11, 28))     # 52 days
RUNS = ["S", "R"]
CELLS = ("0-3000_rising 0-3000_steady 0-3000_falling 3000-6000_rising 3000-6000_steady 3000-6000_falling "
         "6000-12000_rising 6000-12000_steady 6000-12000_falling 12000-25000_rising 12000-25000_steady "
         "12000-25000_falling 25000-50000_steady 25000-50000_falling").split()
SPLITS = ["all", "before_switch", "switch_to_nov26", "nov27_28"]
VARIABLES = ["model_before_correction", "little_falls_held", "point_of_rocks", "number_shown", "correction_cfs"]
OUTAGE_ITEMS = ["runs", "runs_failed", "runs_predicted", "hours_in_window", "hours_without_predicted_run",
                "scored_in_window_S", "hard_skipped_in_window_S"]
CHECK_IDS = (
    "U01_shown_cap U02_error U03_stretch U04_label U05_clock U06_truth U07_stats U08_mic "
    "S01_sha_shadow_S S02_sha_shadow_R S03_sha_learn_S S04_sha_learn_R S05_sha_bins_S S06_sha_bins_R "
    "S07_sha_hourly_S S08_sha_hourly_R S09_sha_fidelity S10_sha_tick_log "
    "S11_headers S12_rows S13_grid S14_hourly_lf_equal "
    "B01_est_sets_equal B02_shown_rule B03_fidelity_join E01_equal_before_change E02_first_differing_hour "
    "G01_hours_s1 G02_hours_s2 G03_hours_s3 G04_hours_oct1_7 G05_cells "
    "T01_learn_scored T02_bins_reconcile T03_equal_oct1_7 T04_cells_rule T05_outage_sum T06_totals_reconcile "
    "F01_fidelity_base_n F02_fidelity_median F03_fidelity_pass F04_runs_failed F05_label").split()
ACC_STEPS = ([("shadow_S", 3), ("shadow_R", 3), ("y1_S", 3), ("y1_R", 3), ("y2_S", 4), ("y2_R", 4),
              ("learn_S", 3), ("learn_R", 3), ("fidelity", 4)])
ACC_COND = {"shadow": ["read", "no_estimate", "before_2026-10-01"],
            "y1": ["start", "y1_missing", "y1_out_of_range"],
            "y2": ["start", "lfcap_blank", "y2_missing", "y2_out_of_range"],
            "learn": ["read", "before_2026-10-08", "after_2026-11-28"],
            "fidelity": ["read", "before_2026-11-10_21:00", "log_not_predicted", "no_replay_estimate"]}


def _t1_keys():
    out = [("day", d, r) for d in DAYS_T1 for r in RUNS]
    return out + [("stretch", s, r) for s in "123" for r in RUNS]


def _spec(cols, keycols, nrows, exact, keys):
    return dict(cols=cols.split(","), keycols=keycols, nrows=nrows, exact=exact, keys=keys)


FILES = {
    "table1_daily_stretch.csv": _spec(
        "scope,key,stretch,run,n_hours,n_y1,shown_y1_ratio_median,shown_y1_ratio_mean,shown_y1_mape,"
        "raw_y1_ratio_median,raw_y1_ratio_mean,raw_y1_mape,n_y2,shown_y2_ratio_median,shown_y2_ratio_mean,"
        "shown_y2_mape,raw_y2_ratio_median,raw_y2_ratio_mean,raw_y2_mape,n_capped,cap_share,corr_mean",
        ["scope", "key", "run"], 124, False, _t1_keys()),
    "table2_reading.csv": _spec(
        "measure,yardstick,n_S,n_R,mape_S,mape_R,ratio_R_over_S,fidelity_pass,label",
        ["measure", "yardstick"], 4, False,
        [("shown", "y1"), ("shown", "y2"), ("raw", "y1"), ("raw", "y2")]),
    "table3_learning_path.csv": _spec(
        "day,cell,run,ema_end,count_end,n_scored,n_hard_skipped",
        ["day", "cell", "run"], 1456, False, [(d, c, r) for d in DAYS_T3 for c in CELLS for r in RUNS]),
    "table3_stretch_totals.csv": _spec(
        "cell,stretch,run,n_scored,n_hard_skipped",
        ["cell", "stretch", "run"], 84, False, [(c, s, r) for c in CELLS for s in "123" for r in RUNS]),
    "table4_fidelity.csv": _spec(
        "split,variable,n,median,p90,max,pass",
        ["split", "variable"], 20, False, [(s, v) for s in SPLITS for v in VARIABLES]),
    "table5_outage.csv": _spec(
        "item,value", ["item"], 7, True, [(i,) for i in OUTAGE_ITEMS]),
    "checks.csv": _spec(
        "id,description,expected,got,result", ["id"], 43, True, [(i,) for i in CHECK_IDS]),
    "row_accounting.csv": _spec(
        "scope,step,condition,rows_in,rows_dropped,rows_left", ["scope", "step"], 30, True,
        [(sc, str(i)) for sc, n in ACC_STEPS for i in range(n)]),
}
ORDER = ["table1_daily_stretch.csv", "table2_reading.csv", "table3_learning_path.csv", "table3_stretch_totals.csv",
         "table4_fidelity.csv", "table5_outage.csv", "checks.csv", "row_accounting.csv"]
EXACT_FILES = {"checks.csv", "row_accounting.csv", "table5_outage.csv"}
assert sorted(ORDER) == sorted(FILES) and len(ORDER) == 8
for _f, _d in FILES.items():
    # types from the lists of 12.1: text columns, integer columns (and `value` of Table 5), all others %.6f
    _d["types"] = [("T" if c in TEXT_COLS else "I" if (c in INT_COLS or (c == "value" and _f == "table5_outage.csv"))
                    else "D") for c in _d["cols"]]
    assert _d["exact"] == (_f in EXACT_FILES), _f
    assert all(k in _d["cols"] for k in _d["keycols"]), _f
    assert len(_d["keys"]) == _d["nrows"], (_f, len(_d["keys"]), _d["nrows"])
    assert len(set(_d["keys"])) == len(_d["keys"]), _f
    assert all(len(k) == len(_d["keycols"]) for k in _d["keys"]), _f
assert [FILES[f]["nrows"] for f in ORDER] == [124, 4, 1456, 84, 20, 7, 43, 30]
assert len(DAYS_T1) == 59 and len(DAYS_T3) == 52 and len(CELLS) == 14 and len(CHECK_IDS) == 43
assert len(set(CHECK_IDS)) == 43 and sum(n for _, n in ACC_STEPS) == 30
# exactly these columns are decimals (%.6f) in the file table
assert {f: [c for c, t in zip(d["cols"], d["types"]) if t == "D"] for f, d in FILES.items()}["table2_reading.csv"] == \
    ["mape_S", "mape_R", "ratio_R_over_S"]
assert FILES["table5_outage.csv"]["types"] == ["T", "I"] and FILES["table4_fidelity.csv"]["types"][2:] == \
    ["I", "D", "D", "D", "I"]


def col_type(fname, col):
    s = FILES[fname]
    return s["types"][s["cols"].index(col)]


# ---------------------------------------------------------------- cell helpers
def micro(s):
    neg = s.startswith("-")
    a, b = s.lstrip("-").split(".")
    v = int(a) * 1000000 + int(b)
    return -v if neg else v


def kind(v):
    if v == "":
        return "blank"
    if RE_DEC.match(v):
        return "dec"
    if RE_INT.match(v):
        return "int"
    return "text"


def guard(v, ct):
    """Format problem of one integer or decimal cell (ct 'I' or 'D'), or None."""
    if v == "":
        return None
    if v == "-0.000000":
        return "negative zero (-0.000000)"
    if ct == "I" and RE_INT.match(v):
        return None
    if ct == "D" and RE_DEC.match(v):
        return None
    if v.lower() in BAD_TOKENS:
        return "missing-value token"
    if ct == "I" and RE_DEC.match(v):
        return "integer column holds a decimal (counts and flags are plain integers)"
    if ct == "D" and RE_INT.match(v):
        return "decimal column holds an integer (decimals are written %.6f)"
    return "numeric cell is not blank, an integer or %.6f (exponent, plus sign, wrong number of decimals, text)"


def read_raw(path, side, probs):
    """Rows (list of field lists) of one side, or None when unusable. Adds raw-byte problems to probs."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        probs.append(("-", "-", "", "", "cannot read %s file: %s" % (side, e)))
        return None, b""
    if len(raw) == 0:
        probs.append(("-", "-", "", "", "%s file is empty" % side))
        return None, raw
    if raw.startswith(b"\xef\xbb\xbf"):
        probs.append(("-", "-", "", "", "%s file starts with a byte-order mark" % side))
    if b'"' in raw:
        probs.append(("-", "-", "", "", "%s file contains a quote character" % side))
    if b"\r" in raw:
        probs.append(("-", "-", "", "", "%s file contains a CR character" % side))
    if not raw.endswith(b"\n"):
        probs.append(("-", "-", "", "", "%s file has no final newline" % side))
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        probs.append(("-", "-", "", "", "%s file is not valid UTF-8" % side))
        return None, raw
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [ln.split(",") for ln in lines], raw


def check_side(fname, rows, side, probs, keyprobs):
    """Header, row count, field count, key and format guards of one side. True when cells can be compared."""
    spec = FILES[fname]
    header = spec["cols"]
    if rows[0] != header:
        probs.append(("-", "header", ",".join(rows[0]), ",".join(header),
                      "%s file has a different header than expected" % side))
        return False
    data = rows[1:]
    if len(data) != spec["nrows"]:
        probs.append(("-", "rows", str(len(data)), str(spec["nrows"]),
                      "%s file has %d data rows, %d expected" % (side, len(data), spec["nrows"])))
    ok = True
    kidx = [header.index(c) for c in spec["keycols"]]
    for i, r in enumerate(data):
        if len(r) != len(header):
            probs.append(("row %d" % (i + 1), "-", str(len(r)), str(len(header)),
                          "%s wrong number of fields" % side))
            ok = False
            continue
        key = "|".join(r[j] for j in kidx)
        for j, v in enumerate(r):
            col = header[j]
            if v != v.strip():
                probs.append((key, col, v, "", "%s leading or trailing space" % side))
            if RE_NEGZERO.search(v):
                probs.append((key, col, v, "", "%s negative zero (-0.000000)" % side))
            elif spec["types"][j] != "T":
                g = guard(v, spec["types"][j])
                if g:
                    probs.append((key, col, v, "", "%s format: %s" % (side, g)))
        kt = tuple(r[j] for j in kidx)
        if i < len(spec["keys"]):
            exp = spec["keys"][i]
            if kt != exp:
                keyprobs.setdefault(i + 1, []).append((side, key, "|".join(exp)))
        else:
            keyprobs.setdefault(i + 1, []).append((side, key, "<no row expected>"))
    return ok


def compare_cells(fname, A, B, probs, diffcols):
    spec = FILES[fname]
    header = spec["cols"]
    kidx = [header.index(c) for c in spec["keycols"]]
    for i in range(1, min(len(A), len(B))):
        ra, rb = A[i], B[i]
        key = "|".join(ra[j] for j in kidx)
        for j, col in enumerate(header):
            a, b = ra[j], rb[j]
            if a == b:
                continue
            ct = spec["types"][j]
            ka, kb = kind(a), kind(b)
            if "blank" in (ka, kb):
                probs.append((key, col, a, b, "blank against a value"))
            elif {ka, kb} == {"dec", "int"}:
                probs.append((key, col, a, b, "FORMAT difference (different number of decimals)"))
            elif spec["exact"]:
                probs.append((key, col, a, b, "must be equal as text (tolerance 0)"))
            elif ct != "D" or ka != "dec" or kb != "dec":
                probs.append((key, col, a, b, "%s column must be equal as text" % ("text" if ct == "T" else
                                                                                 "integer" if ct == "I" else
                                                                                 "decimal")))
            else:
                d = abs(micro(a) - micro(b))
                if d <= TOL_MICRO:
                    c = diffcols.setdefault(col, [0, 0, ""])
                    c[0] += 1
                    if d > c[1] or not c[2]:
                        c[1], c[2] = d, key
                else:
                    probs.append((key, col, a, b, "decimals differ by %.6f, more than 0.01" % (d / 1e6)))


def compare_file(fname, da, db):
    """(status, probs, diffcols, byte_identical); status in IDENTICAL, WITHIN, DIFFER."""
    probs, diffcols = [], {}
    pa, pb = os.path.join(da, fname), os.path.join(db, fname)
    ea, eb = os.path.isfile(pa), os.path.isfile(pb)
    if not ea or not eb:
        side = "both folders" if not ea and not eb else ("the second folder" if ea else "the first folder")
        probs.append(("-", "-", "", "", "file missing in " + side))
        return "DIFFER", probs, diffcols, False
    A, rawa = read_raw(pa, "first-folder", probs)
    B, rawb = read_raw(pb, "second-folder", probs)
    if A is None or B is None:
        return "DIFFER", probs, diffcols, False
    kpa, kpb = {}, {}
    oka = check_side(fname, A, "first-folder", probs, kpa)
    okb = check_side(fname, B, "second-folder", probs, kpb)
    for i in sorted(set(kpa) | set(kpb)):
        for side, found, exp in kpa.get(i, []) + kpb.get(i, []):
            probs.append(("row %d" % i, "key", found, exp,
                          "%s key is not the expected key (expected values and order of 10 and 12.2)" % side))
    if len(A) != len(B):
        probs.append(("-", "rows", str(len(A) - 1), str(len(B) - 1), "the two files have different numbers of data rows"))
    elif oka and okb and not kpa and not kpb:
        compare_cells(fname, A, B, probs, diffcols)
    same = rawa == rawb
    if probs:
        return "DIFFER", probs, diffcols, same
    if same:
        return "IDENTICAL", probs, diffcols, True
    if not diffcols:
        probs.append(("-", "-", "", "", "files differ as bytes but no cell differs"))
        return "DIFFER", probs, diffcols, False
    return "WITHIN", probs, diffcols, False


def count_failing(path):
    """(data rows, rows with result F) of a checks.csv, or None when it cannot be read as the table."""
    try:
        with open(path, "rb") as f:
            text = f.read().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or lines[0].split(",") != FILES["checks.csv"]["cols"]:
        return None
    rows = [ln.split(",") for ln in lines[1:]]
    return len(rows), sum(1 for r in rows if len(r) == 5 and r[4] == "F")


def checks_report(da, db):
    """The report line on the failing check rows of the two sides, or None when a checks.csv is absent."""
    pa, pb = os.path.join(da, "checks.csv"), os.path.join(db, "checks.csv")
    if not (os.path.isfile(pa) and os.path.isfile(pb)):
        return None
    ca, cb = count_failing(pa), count_failing(pb)

    def part(c, side):
        if c is None:
            return "%s folder: checks.csv not readable as the table" % side
        return "%s folder: %d of %d rows with result F" % (side, c[1], c[0])
    line = "CHECKS: " + "; ".join([part(ca, "first"), part(cb, "second")])
    if any(c is not None and c[1] > 0 for c in (ca, cb)):
        line = "WARNING (report only, the result below is decided by the files): a run with F rows stopped; " + line
    return line


def run(da, db):
    bad = False
    for d, side in ((da, "first"), (db, "second")):
        if not os.path.isdir(d):
            print("%s folder does not exist: %s" % (side, d))
            bad = True
    if bad:
        print("SUMMARY: folder missing")
        print("DIFFER")
        return 1
    n_ident = n_within = n_differ = 0
    for fname in ORDER:
        status, probs, diffcols, same = compare_file(fname, da, db)
        byte = "BYTE-IDENTICAL: %s" % ("yes" if same else "no")
        if status == "IDENTICAL":
            n_ident += 1
            print("%s: IDENTICAL (byte for byte)  %s" % (fname, byte))
        elif status == "WITHIN":
            n_within += 1
            cnt = sum(v[0] for v in diffcols.values())
            colname, (_, mx, mk) = max(diffcols.items(), key=lambda kv: kv[1][1])
            print("%s: EQUAL WITHIN TOLERANCE (%d decimal cells differ, columns %s; largest absolute difference "
                  "%.6f in column %s at key %s)  %s"
                  % (fname, cnt, ",".join(c for c in FILES[fname]["cols"] if c in diffcols), mx / 1e6, colname, mk,
                     byte))
        else:
            n_differ += 1
            print("%s: DIFFER (%d problem(s), first %d shown)  %s"
                  % (fname, len(probs), min(MAXPRINT, len(probs)), byte))
            for rowkey, col, a, b, msg in probs[:MAXPRINT]:
                print("    key=%s column=%s first=%r second=%r : %s" % (rowkey, col, a, b, msg))
    names = set(ORDER)
    one = [set(f for f in os.listdir(d) if f.endswith(".csv") and f not in names and os.path.isfile(os.path.join(d, f)))
           for d in (da, db)]
    extra = sorted(one[0] ^ one[1])
    for f in extra:
        print("%s: DIFFER (a .csv file of another name on the %s folder only)" % (f, "first" if f in one[0] else "second"))
    rep = checks_report(da, db)
    if rep:
        print(rep)
    allok = n_differ == 0 and not extra
    print("SUMMARY: %d files: %d IDENTICAL, %d EQUAL WITHIN TOLERANCE, %d DIFFER; %d extra .csv on one side only"
          % (len(ORDER), n_ident, n_within, n_differ, len(extra)))
    print("AGREE" if allok else "DIFFER")
    return 0 if allok else 1


# ---------------------------------------------------------------- self test
def synth_rows(fname):
    spec = FILES[fname]
    cols = spec["cols"]
    rows = []
    for i, key in enumerate(spec["keys"]):
        kv = dict(zip(spec["keycols"], key))
        r = []
        for c, t in zip(cols, spec["types"]):
            if c in kv:
                r.append(kv[c])
            elif fname == "checks.csv":
                r.append(key[0] if c == "description" else {"expected": "0", "got": "0", "result": "P"}[c])
            elif fname == "row_accounting.csv" and c == "condition":
                r.append(ACC_COND[kv["scope"].split("_")[0]][int(kv["step"])])
            elif fname == "table1_daily_stretch.csv" and c == "stretch":
                r.append(kv["key"] if kv["scope"] == "stretch" else
                         ("" if kv["key"] < "2026-10-08" else "1" if kv["key"] < "2026-11-14" else
                          "2" if kv["key"] < "2026-11-27" else "3"))
            elif fname == "table2_reading.csv" and c == "label":
                r.append("step did not cause it" if i == 0 else "")
            elif fname == "table4_fidelity.csv" and c == "pass":
                r.append("1" if i == 0 else "")
            elif t == "T":
                r.append("ok")
            elif t == "I":
                r.append("1")
            else:
                r.append("0.500000")
        rows.append(r)
    ix = {c: j for j, c in enumerate(cols)}
    if fname == "table1_daily_stretch.csv":   # blanks on both sides must compare equal (rows 4 and 5, 1-based lines 5, 6)
        rows[4][ix["shown_y1_mape"]] = ""
        rows[4][ix["raw_y2_ratio_median"]] = ""
    if fname == "table2_reading.csv":
        rows[3][ix["ratio_R_over_S"]] = ""
    if fname == "table3_learning_path.csv":
        for r in rows[:2]:
            r[ix["ema_end"]] = r[ix["count_end"]] = ""
    return rows


def make_folder(d):
    os.makedirs(d, exist_ok=True)
    for fname in ORDER:
        with open(os.path.join(d, fname), "w", encoding="utf-8", newline="") as f:
            f.write(",".join(FILES[fname]["cols"]) + "\n")
            for r in synth_rows(fname):
                f.write(",".join(r) + "\n")


def edit_lines(path, fn):
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")
    fn(lines)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def set_cell(path, line, col, value):
    ci = FILES[os.path.basename(path)]["cols"].index(col)

    def fn(lines):
        p = lines[line].split(",")
        p[ci] = value
        lines[line] = ",".join(p)
    edit_lines(path, fn)


def _swap(L_, i, j):
    L_[i], L_[j] = L_[j], L_[i]


def self_test():
    fails = 0
    ncase = 0
    # structural sanity of the tables against the contract
    assert FILES["table1_daily_stretch.csv"]["keys"][0] == ("day", "2026-10-01", "S")
    assert FILES["table1_daily_stretch.csv"]["keys"][117] == ("day", "2026-11-28", "R")
    assert FILES["table1_daily_stretch.csv"]["keys"][118] == ("stretch", "1", "S")
    assert FILES["table1_daily_stretch.csv"]["keys"][-1] == ("stretch", "3", "R")
    assert FILES["table3_learning_path.csv"]["keys"][0] == ("2026-10-08", "0-3000_rising", "S")
    assert FILES["table3_learning_path.csv"]["keys"][-1] == ("2026-11-28", "25000-50000_falling", "R")
    assert FILES["table3_stretch_totals.csv"]["keys"][5] == ("0-3000_rising", "3", "R")
    assert FILES["table4_fidelity.csv"]["keys"][5] == ("before_switch", "model_before_correction")
    assert FILES["checks.csv"]["keys"][0] == ("U01_shown_cap",) and FILES["checks.csv"]["keys"][-1] == ("F05_label",)
    assert FILES["row_accounting.csv"]["keys"][3] == ("shadow_R", "0") and FILES["row_accounting.csv"]["keys"][-1] == ("fidelity", "3")
    with tempfile.TemporaryDirectory() as tmp:
        def case(name, setup, want_code, want_in_output, not_in_output=()):
            nonlocal fails, ncase
            ncase += 1
            a, b = os.path.join(tmp, "a%d" % ncase), os.path.join(tmp, "b%d" % ncase)
            make_folder(a)
            make_folder(b)
            setup(a, b)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = run(a, b)
            out = buf.getvalue()
            ok = (code == want_code and all(w in out for w in want_in_output)
                  and not any(w in out for w in not_in_output)
                  and out.rstrip("\n").split("\n")[-1] == ("AGREE" if want_code == 0 else "DIFFER"))
            print("%-72s %s" % (name, "ok" if ok else "FAILED"))
            if not ok:
                fails += 1
                print("  expected code %d, wanted %r; got code %d:\n%s" % (want_code, list(want_in_output), code, out))

        P = os.path.join
        L = 3   # a data line (header is line 0)
        T1, T2, T3, T3S = ("table1_daily_stretch.csv", "table2_reading.csv", "table3_learning_path.csv",
                           "table3_stretch_totals.csv")
        T4, T5, CH, RA = "table4_fidelity.csv", "table5_outage.csv", "checks.csv", "row_accounting.csv"
        K3 = "day|2026-10-02|S"   # key of data line 3 of Table 1

        case("identical files", lambda a, b: None, 0,
             ["BYTE-IDENTICAL: yes", "SUMMARY: 8 files: 8 IDENTICAL, 0 EQUAL WITHIN TOLERANCE, 0 DIFFER"],
             ["BYTE-IDENTICAL: no"])
        case("blanks on both sides are equal (Table 1, 2, 3 synthetic blanks)", lambda a, b: None, 0,
             ["table1_daily_stretch.csv: IDENTICAL", "table2_reading.csv: IDENTICAL", "table3_learning_path.csv: IDENTICAL"])
        case("decimal difference 0.004 inside tolerance",
             lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "0.504000"), 0,
             ["table1_daily_stretch.csv: EQUAL WITHIN TOLERANCE (1 decimal cells differ, columns shown_y1_mape; largest "
              "absolute difference 0.004000 in column shown_y1_mape at key " + K3, "BYTE-IDENTICAL: no",
              "1 EQUAL WITHIN TOLERANCE"])
        case("decimal difference exactly 0.01 is at the tolerance, accepted",
             lambda a, b: set_cell(P(b, T3), L, "ema_end", "0.510000"), 0,
             ["table3_learning_path.csv: EQUAL WITHIN TOLERANCE", "0.010000"])
        case("decimal difference 0.009999 inside tolerance",
             lambda a, b: set_cell(P(b, T4), 2, "median", "0.509999"), 0,
             ["table4_fidelity.csv: EQUAL WITHIN TOLERANCE", "0.009999"])
        case("negative decimals inside tolerance (-0.495 vs -0.5)",
             lambda a, b: (set_cell(P(a, T1), L, "corr_mean", "-0.500000"), set_cell(P(b, T1), L, "corr_mean", "-0.495000")), 0,
             ["table1_daily_stretch.csv: EQUAL WITHIN TOLERANCE", "0.005000"])
        case("two columns inside tolerance, largest reported",
             lambda a, b: (set_cell(P(b, T1), L, "cap_share", "0.502000"), set_cell(P(b, T1), L + 1, "corr_mean", "0.508000")), 0,
             ["columns cap_share,corr_mean", "0.008000 in column corr_mean"])
        case("decimal difference 0.010001 outside tolerance",
             lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "0.510001"), 1,
             ["table1_daily_stretch.csv: DIFFER", "more than 0.01", "key=" + K3, "first='0.500000' second='0.510001'"])
        case("decimal difference 0.02 outside tolerance (Table 3 ema_end)",
             lambda a, b: set_cell(P(b, T3), L, "ema_end", "0.520000"), 1,
             ["table3_learning_path.csv: DIFFER", "more than 0.01"])
        case("decimal difference 0.02 outside tolerance (Table 4 p90)",
             lambda a, b: set_cell(P(b, T4), 3, "p90", "0.480000"), 1, ["table4_fidelity.csv: DIFFER", "more than 0.01"])
        case("integer column differs by 1 (Table 1 n_hours)",
             lambda a, b: set_cell(P(b, T1), L, "n_hours", "2"), 1,
             ["table1_daily_stretch.csv: DIFFER", "integer column must be equal as text"])
        case("integer column differs (Table 3 count_end)",
             lambda a, b: set_cell(P(b, T3), L, "count_end", "2"), 1, ["table3_learning_path.csv: DIFFER", "integer column"])
        case("integer column differs (stretch totals n_scored)",
             lambda a, b: set_cell(P(b, T3S), 2, "n_scored", "2"), 1,
             ["table3_stretch_totals.csv: DIFFER", "integer column must be equal as text"])
        case("integer column differs (Table 4 n and pass)",
             lambda a, b: (set_cell(P(b, T4), 2, "n", "2"), set_cell(P(b, T4), 1, "pass", "0")), 1,
             ["table4_fidelity.csv: DIFFER", "2 problem(s)"])
        case("text difference (stretch of a day row, Table 1)",
             lambda a, b: set_cell(P(b, T1), 60, "stretch", "2"), 1,
             ["table1_daily_stretch.csv: DIFFER", "text column must be equal as text"])
        case("blank against a number (decimal column)",
             lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", ""), 1,
             ["table1_daily_stretch.csv: DIFFER", "blank against a value"])
        case("number against a blank (decimal column)",
             lambda a, b: set_cell(P(a, T3), L, "ema_end", ""), 1, ["blank against a value"])
        case("blank against an integer (count_end)",
             lambda a, b: set_cell(P(b, T3), L, "count_end", ""), 1, ["table3_learning_path.csv: DIFFER", "blank against"])
        case("integer against a blank (first blank row, n_scored)",
             lambda a, b: set_cell(P(a, T3S), 1, "n_scored", ""), 1, ["blank against a value"])
        case("blank cell filled on one side (the blank in Table 1 row 5)",
             lambda a, b: set_cell(P(b, T1), 5, "shown_y1_mape", "0.500000"), 1, ["blank against a value"])
        case("FORMAT difference: decimal against integer text",
             lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "1"), 1, ["FORMAT difference"])
        case("integer column written %.6f on both sides (type guard)",
             lambda a, b: [set_cell(P(d, T1), L, "n_hours", "1.000000") for d in (a, b)], 1,
             ["table1_daily_stretch.csv: DIFFER", "integer column holds a decimal"])
        case("decimal column written as integer on both sides (type guard)",
             lambda a, b: [set_cell(P(d, T1), L, "shown_y1_mape", "1") for d in (a, b)], 1,
             ["table1_daily_stretch.csv: DIFFER", "decimal column holds an integer"])

        # exact files
        case("exact file checks.csv text difference",
             lambda a, b: set_cell(P(b, CH), 40, "got", "1"), 1, ["checks.csv: DIFFER", "tolerance 0"])
        case("exact file checks.csv last digit of a written number (accepted risk shows as DIFFER)",
             lambda a, b: [set_cell(P(a, CH), 25, "got", "0.123456"), set_cell(P(b, CH), 25, "got", "0.123457")], 1,
             ["checks.csv: DIFFER", "tolerance 0"])
        case("exact file checks.csv result P against F",
             lambda a, b: set_cell(P(b, CH), 7, "result", "F"), 1, ["checks.csv: DIFFER", "tolerance 0"])
        case("exact file row_accounting.csv integer difference",
             lambda a, b: set_cell(P(b, RA), 5, "rows_left", "2"), 1, ["row_accounting.csv: DIFFER", "tolerance 0"])
        case("exact file row_accounting.csv condition text difference",
             lambda a, b: set_cell(P(b, RA), 5, "condition", "other"), 1, ["row_accounting.csv: DIFFER", "tolerance 0"])
        case("exact file table5_outage.csv value differs by 1",
             lambda a, b: set_cell(P(b, T5), 3, "value", "2"), 1, ["table5_outage.csv: DIFFER", "tolerance 0"])
        case("exact file table5_outage.csv value written as decimal (type guard)",
             lambda a, b: [set_cell(P(d, T5), 3, "value", "23.000000") for d in (a, b)], 1,
             ["table5_outage.csv: DIFFER", "integer column holds a decimal"])

        # table2_reading.csv: text and integer columns exact, decimal columns with tolerance
        case("table2: decimals mape_S, mape_R, ratio inside tolerance (0.004)",
             lambda a, b: (set_cell(P(b, T2), 1, "mape_S", "0.504000"), set_cell(P(b, T2), 2, "mape_R", "0.496000"),
                           set_cell(P(b, T2), 3, "ratio_R_over_S", "0.504000")), 0,
             ["table2_reading.csv: EQUAL WITHIN TOLERANCE (3 decimal cells differ, columns mape_S,mape_R,ratio_R_over_S",
              "0.004000"])
        case("table2: decimal outside tolerance (ratio 0.02)",
             lambda a, b: set_cell(P(b, T2), 1, "ratio_R_over_S", "0.520000"), 1,
             ["table2_reading.csv: DIFFER", "more than 0.01"])
        case("table2: label differs (text column, tolerance does not apply)",
             lambda a, b: set_cell(P(b, T2), 1, "label", "in between"), 1,
             ["table2_reading.csv: DIFFER", "text column must be equal as text"])
        case("table2: label written on a second row on one side",
             lambda a, b: set_cell(P(b, T2), 2, "label", "in between"), 1,
             ["table2_reading.csv: DIFFER", "blank against a value"])
        case("table2: n_S differs by 1 (integer column)",
             lambda a, b: set_cell(P(b, T2), 1, "n_S", "2"), 1,
             ["table2_reading.csv: DIFFER", "integer column must be equal as text"])
        case("table2: n_R differs by 1", lambda a, b: set_cell(P(b, T2), 2, "n_R", "2"), 1, ["integer column"])
        case("table2: fidelity_pass 1 against 0",
             lambda a, b: set_cell(P(b, T2), 2, "fidelity_pass", "0"), 1, ["table2_reading.csv: DIFFER", "integer column"])
        case("table2: blank ratio against a number",
             lambda a, b: set_cell(P(b, T2), 4, "ratio_R_over_S", "0.500000"), 1,
             ["table2_reading.csv: DIFFER", "blank against a value"])
        case("table2: number against a blank mape",
             lambda a, b: set_cell(P(a, T2), 2, "mape_R", ""), 1, ["blank against a value"])
        case("table2: decimal inside tolerance but label differs: DIFFER",
             lambda a, b: (set_cell(P(b, T2), 1, "ratio_R_over_S", "0.504000"), set_cell(P(b, T2), 1, "label", "in between")), 1,
             ["table2_reading.csv: DIFFER", "1 problem(s)"])
        case("table2: wrong row order (rows 1 and 2 swapped)",
             lambda a, b: edit_lines(P(b, T2), lambda L_: _swap(L_, 1, 2)), 1,
             ["table2_reading.csv: DIFFER", "key is not the expected key"])
        case("table2: measure wrong on both sides",
             lambda a, b: [set_cell(P(d, T2), 3, "measure", "raw_unc") for d in (a, b)], 1,
             ["table2_reading.csv: DIFFER", "key is not the expected key"])
        case("tolerance files accept 0.004 (Tables 1, 2, 3 path, 4): 4 within, 4 identical",
             lambda a, b: (set_cell(P(b, T1), 1, "corr_mean", "0.504000"), set_cell(P(b, T2), 1, "mape_S", "0.504000"),
                           set_cell(P(b, T3), 5, "ema_end", "0.504000"), set_cell(P(b, T4), 1, "max", "0.504000")), 0,
             ["4 EQUAL WITHIN TOLERANCE", "4 IDENTICAL"])
        case("decimal tolerance never applies to checks.csv, row_accounting.csv, table5_outage.csv",
             lambda a, b: (set_cell(P(b, CH), 3, "got", "0.504000"), set_cell(P(a, CH), 3, "got", "0.500000")), 1,
             ["checks.csv: DIFFER", "tolerance 0"])

        # presence
        case("missing file (second folder)", lambda a, b: os.remove(P(b, T3S)), 1,
             ["table3_stretch_totals.csv: DIFFER", "file missing in the second folder"])
        case("missing file (first folder)", lambda a, b: os.remove(P(a, T5)), 1,
             ["table5_outage.csv: DIFFER", "file missing in the first folder"])
        case("missing file on both sides", lambda a, b: (os.remove(P(a, T5)), os.remove(P(b, T5))), 1,
             ["file missing in both folders"])
        case("run stopped after checks.csv (other files missing)",
             lambda a, b: [os.remove(P(d, f)) for d in (a, b) for f in ORDER if f != CH], 1,
             ["table1_daily_stretch.csv: DIFFER", "checks.csv: IDENTICAL", "7 DIFFER"])
        case("extra .csv on one side only",
             lambda a, b: open(P(b, "scratch.csv"), "w").close(), 1,
             ["scratch.csv: DIFFER (a .csv file of another name on the second folder only)", "1 extra .csv"])
        case("extra .csv on the first side only",
             lambda a, b: open(P(a, "old_copy.csv"), "w").close(), 1, ["on the first folder only"])
        case("extra .csv on both sides and a non-csv file are ignored",
             lambda a, b: (open(P(a, "x.csv"), "w").close(), open(P(b, "x.csv"), "w").close(),
                           open(P(b, "notes.txt"), "w").close()), 0, ["0 extra .csv"])
        case("empty file", lambda a, b: open(P(b, T4), "w").close(), 1, ["table4_fidelity.csv: DIFFER", "is empty"])

        # row order and keys
        case("different row order (Table 1: S and R of one day swapped)",
             lambda a, b: edit_lines(P(b, T1), lambda L_: _swap(L_, 1, 2)), 1,
             ["table1_daily_stretch.csv: DIFFER", "key is not the expected key"])
        case("different row order (Table 1: stretch rows before day rows)",
             lambda a, b: edit_lines(P(b, T1), lambda L_: _swap(L_, 1, 119)), 1, ["key is not the expected key"])
        case("different row order (Table 3 path: two cells swapped)",
             lambda a, b: edit_lines(P(b, T3), lambda L_: _swap(L_, 3, 5)), 1,
             ["table3_learning_path.csv: DIFFER", "key is not the expected key"])
        case("different row order (stretch totals)",
             lambda a, b: edit_lines(P(b, T3S), lambda L_: _swap(L_, 1, 2)), 1,
             ["table3_stretch_totals.csv: DIFFER", "key is not the expected key"])
        case("different row order (Table 4)",
             lambda a, b: edit_lines(P(b, T4), lambda L_: _swap(L_, 1, 6)), 1,
             ["table4_fidelity.csv: DIFFER", "key is not the expected key"])
        case("different row order (Table 5)",
             lambda a, b: edit_lines(P(b, T5), lambda L_: _swap(L_, 1, 2)), 1,
             ["table5_outage.csv: DIFFER", "key is not the expected key"])
        case("different row order (checks.csv)",
             lambda a, b: edit_lines(P(b, CH), lambda L_: _swap(L_, 30, 31)), 1,
             ["checks.csv: DIFFER", "key is not the expected key"])
        case("different row order (row_accounting.csv)",
             lambda a, b: edit_lines(P(b, RA), lambda L_: _swap(L_, 2, 3)), 1,
             ["row_accounting.csv: DIFFER", "key is not the expected key"])
        case("row order wrong on both sides (they agree with each other)",
             lambda a, b: [edit_lines(P(d, T4), lambda L_: _swap(L_, 1, 2)) for d in (a, b)], 1,
             ["table4_fidelity.csv: DIFFER", "expected values and order"])
        case("a day missing on both sides (key out of the expected sequence)",
             lambda a, b: [set_cell(P(d, T3), 29, "day", "2026-10-10") for d in (a, b)], 1,
             ["table3_learning_path.csv: DIFFER", "key is not the expected key"])
        case("a cell name wrong on both sides",
             lambda a, b: [set_cell(P(d, T3S), 1, "cell", "0-3000_up") for d in (a, b)], 1,
             ["table3_stretch_totals.csv: DIFFER", "key is not the expected key"])
        case("run label wrong on both sides",
             lambda a, b: [set_cell(P(d, T1), 2, "run", "P") for d in (a, b)], 1,
             ["table1_daily_stretch.csv: DIFFER", "key is not the expected key"])
        case("check id wrong on both sides",
             lambda a, b: [set_cell(P(d, CH), 4, "id", "U04_x") for d in (a, b)], 1,
             ["checks.csv: DIFFER", "key is not the expected key"])

        # header and row counts
        case("different header (renamed column)",
             lambda a, b: edit_lines(P(b, T1), lambda L_: L_.__setitem__(0, L_[0].replace("corr_mean", "corr"))), 1,
             ["table1_daily_stretch.csv: DIFFER", "different header"])
        case("different header (columns swapped, both sides)",
             lambda a, b: [edit_lines(P(d, T5), lambda L_: L_.__setitem__(0, "value,item")) for d in (a, b)], 1,
             ["table5_outage.csv: DIFFER", "different header"])
        case("different header (Table 2 decimal column renamed)",
             lambda a, b: edit_lines(P(b, T2), lambda L_: L_.__setitem__(0, L_[0].replace("ratio_R_over_S", "ratio"))), 1,
             ["table2_reading.csv: DIFFER", "different header"])
        case("different number of data rows (last row dropped, one side)",
             lambda a, b: edit_lines(P(b, T4), lambda L_: (L_.pop(-1), L_.pop(-1), L_.append(""))), 1,
             ["table4_fidelity.csv: DIFFER", "different numbers of data rows", "19 data rows, 20 expected"])
        case("extra data row (one side)",
             lambda a, b: edit_lines(P(b, T5), lambda L_: L_.insert(-1, "extra,1")), 1,
             ["table5_outage.csv: DIFFER", "different numbers of data rows"])
        case("header only (run stopped early), both sides",
             lambda a, b: [edit_lines(P(d, CH), lambda L_: L_.__setitem__(slice(1, None), [""])) for d in (a, b)], 1,
             ["checks.csv: DIFFER", "0 data rows, 43 expected"])
        case("42 check rows on both sides (row count 43 required)",
             lambda a, b: [edit_lines(P(d, CH), lambda L_: (L_.pop(-1), L_.pop(-1), L_.append(""))) for d in (a, b)], 1,
             ["checks.csv: DIFFER", "42 data rows, 43 expected"])
        case("wrong field count", lambda a, b: edit_lines(P(b, T4), lambda L_: L_.__setitem__(3, L_[3] + ",1")), 1,
             ["table4_fidelity.csv: DIFFER", "wrong number of fields"])

        # format guards
        case("exponent notation", lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "1e-05"), 1,
             ["table1_daily_stretch.csv: DIFFER", "numeric cell is not blank"])
        case("NA in a numeric cell", lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "NA"), 1, ["missing-value token"])
        case("NaN and Inf", lambda a, b: (set_cell(P(a, T1), L, "shown_y1_mape", "NaN"),
                                          set_cell(P(b, T1), L, "shown_y1_mape", "Inf")), 1, ["missing-value token"])
        case("NA in an integer cell on both sides", lambda a, b: [set_cell(P(d, T1), L, "n_y1", "NA") for d in (a, b)], 1,
             ["missing-value token"])
        case("plus sign", lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "+0.500000"), 1, ["numeric cell is not blank"])
        case("wrong number of decimals (0.5000), both sides",
             lambda a, b: [set_cell(P(d, T1), L, "shown_y1_mape", "0.5000") for d in (a, b)], 1,
             ["table1_daily_stretch.csv: DIFFER", "numeric cell is not blank"])
        case("negative zero in a decimal cell", lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", "-0.000000"), 1,
             ["negative zero"])
        case("negative zero on both sides (identical bytes still fail)",
             lambda a, b: [set_cell(P(d, T1), L, "shown_y1_mape", "-0.000000") for d in (a, b)], 1,
             ["table1_daily_stretch.csv: DIFFER", "negative zero"], ["table1_daily_stretch.csv: IDENTICAL"])
        case("negative zero inside a text cell of checks.csv",
             lambda a, b: [set_cell(P(d, CH), 40, "got", "-0.000000:0.5") for d in (a, b)], 1,
             ["checks.csv: DIFFER", "negative zero"])
        case("BOM", lambda a, b: [edit_lines(P(d, T5), lambda L_: L_.__setitem__(0, "\ufeff" + L_[0])) for d in (a, b)], 1,
             ["table5_outage.csv: DIFFER", "byte-order mark"])
        case("quote character", lambda a, b: set_cell(P(b, CH), 3, "description", '"U03_stretch"'), 1, ["quote character"])
        case("CR character", lambda a, b: edit_lines(P(b, T5), lambda L_: L_.__setitem__(2, L_[2] + "\r")), 1,
             ["CR character"])
        case("no final newline", lambda a, b: edit_lines(P(b, T5), lambda L_: L_.pop()), 1, ["no final newline"])
        case("trailing space in a cell", lambda a, b: set_cell(P(b, CH), 3, "description", "U03_stretch "), 1,
             ["leading or trailing space"])
        case("leading space in a number", lambda a, b: set_cell(P(b, T1), L, "shown_y1_mape", " 0.500000"), 1,
             ["leading or trailing space"])
        case("invalid UTF-8", lambda a, b: open(P(b, T5), "ab").write(b"\xff\xfe\n"), 1, ["not valid UTF-8"])

        # summary counts and printing
        case("one file within tolerance and one differing: overall DIFFER, summary counts",
             lambda a, b: (set_cell(P(b, T1), L, "shown_y1_mape", "0.504000"), set_cell(P(b, T5), 5, "value", "9")), 1,
             ["table1_daily_stretch.csv: EQUAL WITHIN TOLERANCE", "table5_outage.csv: DIFFER",
              "6 IDENTICAL, 1 EQUAL WITHIN TOLERANCE, 1 DIFFER"])
        case("DIFFER lists at most the first cells with keys",
             lambda a, b: [set_cell(P(b, T1), i, "shown_y1_mape", "9.000000") for i in range(6, 40)], 1,
             ["34 problem(s), first 8 shown", "key=day|2026-10-03|R"])

        # checks.csv: failing result letters are reported (report only)
        def fail_both(a, b):
            for d in (a, b):
                set_cell(P(d, CH), 7, "result", "F")
        case("checks: the same failing row on both sides is reported, files agree",
             fail_both, 0, ["CHECKS: first folder: 1 of 43 rows with result F; second folder: 1 of 43 rows with result F",
                            "WARNING (report only", "checks.csv: IDENTICAL"])
        case("checks: clean run reports 0 and 0",
             lambda a, b: None, 0, ["CHECKS: first folder: 0 of 43 rows with result F; second folder: 0 of 43 rows with result F"],
             ["WARNING"])
        case("checks: failing row on one side only differs and is reported",
             lambda a, b: set_cell(P(b, CH), 7, "result", "F"), 1,
             ["checks.csv: DIFFER", "first folder: 0 of 43 rows with result F; second folder: 1 of 43"])

        def stopped_both(a, b):
            for d in (a, b):
                edit_lines(P(d, CH), lambda L_: L_.__setitem__(slice(11, None), [""]))
                set_cell(P(d, CH), 10, "result", "F")
                for f in ORDER:
                    if f != CH:
                        os.remove(P(d, f))
        case("checks: a stopped run (F row, other files missing) is DIFFER, never AGREE",
             stopped_both, 1, ["8 DIFFER", "checks.csv: DIFFER", "1 of 10 rows with result F; second folder: 1 of 10 rows with result F"])
        case("checks: only one checks.csv present gives no report line",
             lambda a, b: os.remove(P(b, CH)), 1, ["checks.csv: DIFFER"], ["CHECKS:"])
        case("checks: two F rows on each side counted",
             lambda a, b: [set_cell(P(d, CH), i, "result", "F") for d in (a, b) for i in (2, 9)], 0,
             ["first folder: 2 of 43 rows with result F; second folder: 2 of 43"])

        # command line behaviour without touching any real folder
        buf = io.StringIO()
        ncase += 1
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            c1 = main(["prog", "only_one_folder"])
            c2 = run(os.path.join(tmp, "no_such_a"), os.path.join(tmp, "no_such_b"))
            c3 = main(["prog", "--self-test", "extra"])
        dflt = default_dirs()
        tools = os.path.dirname(os.path.abspath(__file__))
        ok = (c1 == 2 and c2 == 1 and c3 == 2 and os.path.dirname(dflt[0]) == os.path.dirname(tools)
              and os.path.basename(dflt[0]) == "py" and os.path.dirname(dflt[1]) == os.path.dirname(tools)
              and os.path.basename(dflt[1]) == "r")
        print("%-72s %s" % ("usage error exits 2, missing folder exits 1, default folders py and r", "ok" if ok else "FAILED"))
        fails += 0 if ok else 1
    print("SELFTEST %d cases, %s" % (ncase, "ALL PASSED" if fails == 0 else "%d FAILED" % fails))
    return 0 if fails == 0 else 1


def default_dirs():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "py"), os.path.join(base, "r")


def main(argv):
    ap = argparse.ArgumentParser(prog="compare_analysts.py", add_help=True,
                                 usage="python3 -I compare_analysts.py [PY_DIR R_DIR] | --self-test")
    ap.add_argument("folders", nargs="*")
    ap.add_argument("--self-test", action="store_true")
    try:
        args = ap.parse_args(argv[1:])
    except SystemExit as e:
        return 2 if e.code else 0
    if args.self_test:
        return 2 if args.folders else self_test()
    if len(args.folders) == 0:
        return run(*default_dirs())
    if len(args.folders) != 2:
        print("usage: python3 -I compare_analysts.py [PY_DIR R_DIR] | --self-test")
        return 2
    return run(args.folders[0], args.folders[1])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
