#!/usr/bin/env python3
"""Mechanical comparison of the two analysts' output files of the creek look
(ANALYSIS_SPEC.md version 1.2, section 12, with the file list of section 9).

Usage:
    python3 -I tools/compare_analysts.py [PY_DIR R_DIR]      (defaults: ../py and ../r next to this tools/ folder)
    python3 -I tools/compare_analysts.py --self-test

Looks at the 20 .csv files of 9.2 in the two folders (other files are ignored; a .csv of another name on one side
only is a difference). Per file: presence, empty file, raw-byte guards (no BOM, no quote, no CR, final newline, UTF-8),
header, number of data rows, field count, key columns (expected values in the expected order, both sides), format guards
on every integer and decimal cell (blank, or an integer in an I column, or %.6f in a D column, never -0.000000, no
leading/trailing space), then the comparison: eight files must be equal as text (tolerance 0); the other twelve compare
integer and text columns as text and D columns within 0.01 absolute (a different number of decimals is a FORMAT
difference, a blank against a number a difference). listing_rows.csv has no fixed row count: the two sides must agree
and its keys must be allowed values in the stated order. After the files, if both checks.csv exist, one line reports
the rows with result F on each side (report only; it does not change AGREE or DIFFER).
Per file one line: IDENTICAL (byte for byte) | EQUAL WITHIN TOLERANCE | DIFFER, each with "BYTE-IDENTICAL: yes|no";
then a SUMMARY line; the last line is exactly AGREE or DIFFER. Exit status 0 only for AGREE, 1 for DIFFER, 2 for usage.
Standard library only.
"""
import argparse
import contextlib
import io
import os
import re
import sys
import tempfile

TOL_MICRO = 10000   # 0.01 in units of 1e-6
RE_INT = re.compile(r"^-?[0-9]+$")
RE_DEC = re.compile(r"^-?[0-9]+\.[0-9]{6}$")
RE_NEGZERO = re.compile(r"(?<![0-9.])-0\.000000(?![0-9])")
RE_PREDTS = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00\.000Z$")
BAD_TOKENS = {"na", "nan", "-nan", "+nan", "nan(ind)", "inf", "-inf", "+inf", "infinity", "-infinity", "+infinity",
              "null", "n/a"}
MAXPRINT = 8

# ---------------------------------------------------------------- expected structure (sections 2.5, 3.2, 6, 7, 8, 9, 10, 11)
PERIODS = ["design", "test"]
CLOCKS = ["central", "long", "short"]
SCENARIOS = ["floor", "central", "ceiling"]
GROUPS7 = ["all", "lf_rising", "falls_rising", "creek_hours", "rl_large", "rl_large_creekfed", "rl_large_notcreek"]
GROUPS8 = GROUPS7 + ["rl_large_shareunk"]
SOURCES = ["real", "p1", "p2"]
NUMBERS = ["shown", "precap"]
STATS9 = ["low_lf", "high_lf", "bias_lf", "low_falls", "high_falls", "bias_falls", "d_low", "d_high", "d_bias"]
STATS3 = ["d_low", "d_high", "d_bias"]
LAG_CASES = ["L1_k1", "L1_k2", "L3_k1", "L3_k2", "L5_k1", "L5_k2"]
MAIN_CASES = [c + "_" + s for c in CLOCKS for s in SCENARIOS]
ENDS = ["2026-11-27T12:00:00.000Z", "2026-11-28T00:00:00.000Z"]
# the 58 runs of the log from 2026-11-25T18:00 on (data/tick_log_event.csv, md5 46c312dc..., 64 rows, the first 6 dropped)
TICKS = ("2026-11-25T18:01:06.831Z 2026-11-25T19:01:03.896Z 2026-11-25T20:01:04.893Z 2026-11-25T21:01:02.037Z "
         "2026-11-25T22:01:02.108Z 2026-11-25T23:01:01.791Z 2026-11-26T00:01:00.905Z 2026-11-26T01:01:00.777Z "
         "2026-11-26T02:00:58.801Z 2026-11-26T03:00:58.453Z 2026-11-26T04:00:57.933Z 2026-11-26T05:01:01.132Z "
         "2026-11-26T06:00:59.869Z 2026-11-26T07:01:01.602Z 2026-11-26T08:01:00.380Z 2026-11-26T09:01:00.664Z "
         "2026-11-26T10:00:59.550Z 2026-11-26T11:01:02.751Z 2026-11-26T12:01:01.509Z 2026-11-26T13:01:00.551Z "
         "2026-11-26T14:01:03.210Z 2026-11-26T15:01:02.222Z 2026-11-26T16:01:04.006Z 2026-11-26T17:01:00.939Z "
         "2026-11-26T18:01:00.117Z 2026-11-26T19:01:01.938Z 2026-11-26T20:01:00.396Z 2026-11-26T21:00:59.823Z "
         "2026-11-26T22:01:01.177Z 2026-11-26T23:01:02.592Z 2026-11-27T00:01:01.602Z 2026-11-27T01:01:02.107Z "
         "2026-11-27T02:01:01.947Z 2026-11-27T03:01:03.934Z 2026-11-27T04:01:03.509Z 2026-11-27T05:01:02.808Z "
         "2026-11-27T06:01:04.823Z 2026-11-27T07:01:01.468Z 2026-11-27T08:01:03.063Z 2026-11-27T09:01:03.033Z "
         "2026-11-27T10:01:02.895Z 2026-11-27T11:01:04.268Z 2026-11-27T12:01:02.823Z 2026-11-27T13:01:03.228Z "
         "2026-11-27T14:01:03.582Z 2026-11-27T15:01:06.502Z 2026-11-27T16:01:06.969Z 2026-11-27T17:01:05.712Z "
         "2026-11-27T18:01:07.138Z 2026-11-27T19:01:04.159Z 2026-11-27T20:01:04.968Z 2026-11-27T21:01:03.020Z "
         "2026-11-27T22:01:02.008Z 2026-11-27T23:01:02.266Z 2026-11-28T00:01:03.677Z 2026-11-28T01:01:02.558Z "
         "2026-11-28T02:01:02.593Z 2026-11-28T03:01:01.661Z").split()
# the 86 rises of units.csv (kind event or small, file order; clock_study_2026-11-27/py/units.csv, sha256 9f912c54...)
UNIT_IDS = (["E%d" % i for i in range(1, 54)]
            + ("S3 S6 S9 S12 S14 S15 S16 S24 S26 S27 S39 S40 S41 S42 S43 S44 S45 S53 S54 S58 S59 S61 S63 S64 S65 "
               "S67 S71 S73 S74 S76 S79 S81 S82").split())
A4_SERIES = [("01638500", "00060"), ("01643000", "00060"), ("01644000", "00060"), ("01644148", "00065"),
             ("01644280", "00060"), ("01645000", "00060"), ("01646000", "00060"), ("01646305", "00060"),
             ("01646500", "00060"), ("01646500", "00065")]
A3_SERIES = ["Dead Run", "Difficult Run", "Seneca Creek", "Broad Run"]

# the 100 ids of checks.csv in the order of the table of section 11
CHECK_IDS = (
    "U01_round U02_key U03_time U04_percentile U05_mic U06_hourly_read U07_event_read U08_clock U09_tau_lags U10_B "
    "U11_floor U12_error U13_cap U14_classes U15_volume U16_placebo U17_resample U18_boot_index U19_periods U20_dead "
    "U21_refute U22_shares U23_label U24_creek_group "
    "S01_sha_hourly S02_sha_drh S03_sha_shadow S04_sha_units S05_sha_boot S06_sha_event S07_sha_ticks S08_sha_events "
    "S09_sha_ticks_md5 S10_shadow_rows S11_shadow_fields S12_shadow_grid S13_shadow_header S14_hourly_rows "
    "S15_hourly_form S16_drh_rows S17_drh_form S18_drh_blank S19_units_rows S20_units_kinds S21_units_periods "
    "S22_boot S23_events_rows S24_event_rows S25_event_series S26_event_form S27_ticks_rows S28_ticks_form "
    "E01_log_lf_value E02_log_dr_value E03_log_lf_absent E04_dead_scale E05_dead_grid E06_dead_volume E07_a2_grid "
    "E08_a1_rows E09_p0 "
    "G01_design_all G02_test_all G03_design_lf_rising G04_test_lf_rising G05_design_rl_large G06_test_rl_large "
    "G07_design_rl_large_creekfed G08_test_rl_large_creekfed G09_design_rl_large_notcreek G10_test_rl_large_notcreek "
    "G11_design_rl_large_shareunk G12_test_rl_large_shareunk G13_rises G14_limb_overlap "
    "B01_lfcap_lfq B02_shown_recomputed B03_est_counts B04_partition B05_accounting_steps B06_floor_partition "
    "B07_b_monotone B08_set_nesting B09_creek_nonneg B10_interval_order B11_reading_counts B12_both_labels "
    "I01_hard_flag_old I02_b_missing I03_impossible I04_placebo_sets "
    "M01_err15_margin M02_err15_exact M03_cap_margin M04_floor_margin M05_round_margin M06_tau_margin "
    "M07_lfrise_margin M08_creek_margin M09_fallsrise_margin").split()
assert len(CHECK_IDS) == 100 and len(set(CHECK_IDS)) == 100

ACC_COND = ["read", "no_estimate", "burn_in", "lf_truth_missing", "lf_truth_out_of_range", "b_missing",
            "t_falls_not_positive"]
ACC_SCOPES = [s + "_" + c for s in SOURCES for c in MAIN_CASES + LAG_CASES]


def _acc_keys():
    out = [(sc, str(i)) for sc in ACC_SCOPES for i in range(7)]
    return out + [("event_a1", "0"), ("event_a1", "1")]


def _rr_keys():
    out = []
    for n in NUMBERS:
        out += [("case_main", n, c, s) for c in CLOCKS for s in SCENARIOS]
    for n in NUMBERS:
        out += [("case_lag", n, "central", L) for L in LAG_CASES]
    for n in NUMBERS:
        out += [("label", n, "", c) for c in ("main", "main_central", "L1", "L3", "L5")]
    return out


def _spec(header, keycols, nrows, exact, keys):
    return dict(header=header, keycols=keycols, nrows=nrows, exact=exact, keys=keys)


# header strings carry the types of 9.2: T text, I integer, D decimal (%.6f)
FILES = {
    "A1_event_rows.csv": _spec(
        "tick:T,clock:T,c_hours:D,tau:T,lf_q:D,lf_age_min:D,lf_at_t:D,lf_rising:I,dr_q:D,dr_age_min:D,dr_part:D,"
        "n_part:D,t_lf:D,m24:D,shown:D,precap:D,ceil_lim:D,capped:I,b_floor:D,share_floor:D,tf_floor:D,state_floor:T,"
        "b_central:D,share_central:D,tf_central:D,state_central:T,b_ceiling:D,share_ceiling:D,tf_ceiling:D,"
        "state_ceiling:T,e_shown_lf:D,e_precap_lf:D,e_shown_falls_floor:D,e_precap_falls_floor:D,"
        "e_shown_falls_central:D,e_precap_falls_central:D,e_shown_falls_ceiling:D,e_precap_falls_ceiling:D",
        ["tick", "clock"], 232, False, [(t, c) for t in TICKS for c in CLOCKS + ["app"]]),
    "A1_deadshape_rows.csv": _spec(
        "tick:T,clock:T,c_hours:D,tau:T,t_lf:D,n_dead:D,b_central:D,share_central:D,tf_central:D,state_central:T,"
        "e_shown_falls_central:D,e_precap_falls_central:D,b_ceiling:D,share_ceiling:D,tf_ceiling:D,state_ceiling:T,"
        "e_shown_falls_ceiling:D,e_precap_falls_ceiling:D",
        ["tick", "clock"], 232, False, [(t, c) for t in TICKS for c in CLOCKS + ["app"]]),
    "A2_volume_share.csv": _spec(
        "end:T,clock:T,scenario:T,n_grid:I,n_skipped:I,v_lf:D,v_b:D,share:D,refuted:I",
        ["end", "clock", "scenario"], 18, False, [(e, c, s) for e in ENDS for c in CLOCKS for s in SCENARIOS]),
    "A3_per_sqmi.csv": _spec(
        "series:T,site:T,area_sqmi:D,n_grid:I,n_skipped:I,v_cfs_hours:D,per_sqmi_cfs_hours:D",
        ["series"], 4, False, [(s,) for s in A3_SERIES]),
    "A4_peaks.csv": _spec(
        "site:T,parameter:T,n_readings:I,first_time:T,last_time:T,peak_value:D,peak_time:T,peak_is_last:I",
        ["site", "parameter"], 10, False, list(A4_SERIES)),
    "A5_refuted.csv": _spec(
        "view:T,clock:T,scenario:T,n_outside:I,n_missing:I,n_eval:I,n_below:I,minutes_below:I,n_below_lf_alone:I,"
        "n_below_truthgrid:I,p0:D,min_tf:D,min_tau:T,refuted:I",
        ["view", "clock", "scenario"], 15, True,
        [("main", c, s) for c in CLOCKS for s in SCENARIOS]
        + [("dead_shape", c, s) for c in CLOCKS for s in ("central", "ceiling")]),
    "groups.csv": _spec(
        "period:T,group:T,n_base:I,n_central_floor:I,n_central_central:I,n_central_ceiling:I,n_long_floor:I,"
        "n_long_central:I,n_long_ceiling:I,n_short_floor:I,n_short_central:I,n_short_ceiling:I",
        ["period", "group"], 16, True, [(p, g) for p in PERIODS for g in GROUPS8]),
    "floor_check.csv": _spec(
        "period:T,group:T,clock:T,scenario:T,n_impossible:I,n_set:I,n_floor_ok:I,n_floor_break:I,n_floor_unknown:I,"
        "n_break_lf_also_below:I",
        ["period", "group", "clock", "scenario"], 126, True,
        [(p, g, c, s) for p in PERIODS for g in GROUPS7 for c in CLOCKS for s in SCENARIOS]),
    "listing_rows.csv": _spec(
        "kind:T,clock:T,scenario:T,period:T,predTs:T,t_lf:D,b:D,t_falls:D,m24:D,shown:D,e_lf:D,e_falls:D,"
        "lf_also_below:I",
        ["kind", "clock", "scenario", "period", "predTs"], None, False, None),
    "B1_share.csv": _spec(
        "source:T,period:T,group:T,scenario:T,note_id:T,n:I,median:D,mean:D,p90:D,p99:D,n_ge5:I,n_ge10:I,n_ge20:I,"
        "share_ge5:D,share_ge10:D,share_ge20:D",
        ["source", "period", "group", "scenario"], 126, False,
        [(o, p, g, s) for o in SOURCES for p in PERIODS for g in GROUPS7 for s in SCENARIOS]),
    "B2_errors.csv": _spec(
        "source:T,period:T,group:T,number:T,clock:T,scenario:T,note_id:T,refuted_event:I,n:I,n_capped:I,low_lf:D,"
        "high_lf:D,bias_lf:D,low_falls:D,high_falls:D,bias_falls:D,d_low:D,d_high:D,d_bias:D",
        ["source", "period", "group", "number", "clock", "scenario"], 756, False,
        [(o, p, g, n, c, s) for o in SOURCES for p in PERIODS for g in GROUPS7 for n in NUMBERS for c in CLOCKS
         for s in SCENARIOS]),
    "B2_envelope.csv": _spec(
        "period:T,group:T,number:T,stat:T,n_cases:I,min_all:D,max_all:D,n_cases_unrefuted:I,min_unrefuted:D,"
        "max_unrefuted:D",
        ["period", "group", "number", "stat"], 252, False,
        [(p, g, n, t) for p in PERIODS for g in GROUPS7 for n in NUMBERS for t in STATS9]),
    "B2_intervals.csv": _spec(
        "period:T,group:T,number:T,scenario:T,stat:T,n:I,point:D,lo:D,hi:D,n_valid:I,n_skipped:I",
        ["period", "group", "number", "scenario", "stat"], 168, False,
        [(p, g, n, s, t) for p in PERIODS for g in GROUPS7 for n in NUMBERS for s in ("floor", "central")
         for t in STATS3]),
    "B3_transition.csv": _spec(
        "source:T,period:T,group:T,number:T,clock:T,scenario:T,note_id:T,refuted_event:I,n:I,n_bl:I,n_bl_capped:I,"
        "n_stays_low:I,n_explained:I,n_within_breaks_floor:I,n_turns_high:I,n_within_lf:I,n_within_turn_high:I,"
        "n_within_breaks_floor_lf_below:I,share_stays_low:D,share_explained:D,share_within_breaks_floor:D,"
        "share_turns_high:D,share_within_turn_high:D",
        ["source", "period", "group", "number", "clock", "scenario"], 324, True,
        [(o, p, g, n, c, s) for o in SOURCES for p in PERIODS for g in ("lf_rising", "falls_rising", "creek_hours")
         for n in NUMBERS for c in CLOCKS for s in SCENARIOS]),
    "B4_level.csv": _spec(
        "source:T,period:T,clock:T,scenario:T,n:I,mean_share:D,ratio_of_means:D",
        ["source", "period", "clock", "scenario"], 54, False,
        [(o, p, c, s) for o in SOURCES for p in PERIODS for c in CLOCKS for s in SCENARIOS]),
    "B5_rises.csv": _spec(
        "unit_id:T,kind:T,period:T,clock:T,scenario:T,n_hours:I,status:T,v_lf:D,v_creeks:D,v_b:D,b_share:D,b_ge10:I,"
        "b_ge25:I,break:I,rhs_negative:I",
        ["unit_id", "clock", "scenario"], 774, False,
        [(u, c, s) for u in UNIT_IDS for c in CLOCKS for s in SCENARIOS]),
    "B5_summary.csv": _spec(
        "period:T,clock:T,scenario:T,n_rises:I,n_usable:I,n_unusable:I,n_b_ge10:I,n_b_ge25:I,n_break:I,"
        "n_rhs_negative:I",
        ["period", "clock", "scenario"], 18, True, [(p, c, s) for p in PERIODS for c in CLOCKS for s in SCENARIOS]),
    "reading_rule.csv": _spec(
        "row_type:T,number:T,clock:T,scenario:T,lag_h:I,n_bl:I,n_expl:I,explained_share:D,n_bl_p1:I,n_expl_p1:I,"
        "p1_share:D,n_bl_p2:I,n_expl_p2:I,p2_share:D,net_share:D,refuted_event:I,label:T,label_differs:I,"
        "label_differs_number:I,label_differs_central:I",
        ["row_type", "number", "clock", "scenario"], 40, True, _rr_keys()),
    "checks.csv": _spec(
        "id:T,description:T,expected:T,got:T,result:T", ["id"], 100, True, [(i,) for i in CHECK_IDS]),
    "row_accounting.csv": _spec(
        "scope:T,step:I,condition:T,rows_in:I,rows_dropped:I,rows_left:I", ["scope", "step"], 317, True, _acc_keys()),
}
ORDER = ["A1_event_rows.csv", "A1_deadshape_rows.csv", "A2_volume_share.csv", "A3_per_sqmi.csv", "A4_peaks.csv",
         "A5_refuted.csv", "groups.csv", "floor_check.csv", "listing_rows.csv", "B1_share.csv", "B2_errors.csv",
         "B2_envelope.csv", "B2_intervals.csv", "B3_transition.csv", "B4_level.csv", "B5_rises.csv",
         "B5_summary.csv", "reading_rule.csv", "checks.csv", "row_accounting.csv"]
assert sorted(ORDER) == sorted(FILES) and len(ORDER) == 20
EXACT_FILES = {"checks.csv", "row_accounting.csv", "groups.csv", "floor_check.csv", "A5_refuted.csv",
               "B5_summary.csv", "reading_rule.csv", "B3_transition.csv"}
for _f, _d in FILES.items():
    _pairs = [c.split(":") for c in _d["header"].split(",")]
    _d["cols"] = [p[0] for p in _pairs]
    _d["types"] = [p[1] for p in _pairs]
    _d["header"] = ",".join(_d["cols"])
    assert _d["exact"] == (_f in EXACT_FILES), _f
    assert all(k in _d["cols"] for k in _d["keycols"]), _f
    if _d["keys"] is not None:
        assert len(_d["keys"]) == _d["nrows"], (_f, len(_d["keys"]), _d["nrows"])
        assert len(set(_d["keys"])) == len(_d["keys"]), _f
        assert all(len(k) == len(_d["keycols"]) for k in _d["keys"]), _f
assert [FILES[f]["nrows"] for f in ORDER] == [232, 232, 18, 4, 10, 15, 16, 126, None, 126, 756, 252, 168, 324, 54,
                                              774, 18, 40, 100, 317]
assert len(TICKS) == 58 and len(UNIT_IDS) == 86 and len(set(UNIT_IDS)) == 86 and len(_acc_keys()) == 317
# listing_rows.csv: allowed values and the stated order (kind, clock, scenario, period, then file order = predTs)
LISTING_RANK = [{"impossible": 0, "within_breaks_floor": 1}, {c: i for i, c in enumerate(CLOCKS)},
                {s: i for i, s in enumerate(SCENARIOS)}, {p: i for i, p in enumerate(PERIODS)}]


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


def listing_key_problem(key, prev):
    """Why a listing_rows.csv key is not allowed here, or None. key and prev are 5-tuples (prev may be None)."""
    for i, rank in enumerate(LISTING_RANK):
        if key[i] not in rank:
            return "value not allowed"
    if not RE_PREDTS.match(key[4]):
        return "predTs not of the form YYYY-MM-DDTHH:00:00.000Z"
    cur = tuple(LISTING_RANK[i][key[i]] for i in range(4)) + (key[4],)
    if prev is not None:
        pv = tuple(LISTING_RANK[i][prev[i]] for i in range(4)) + (prev[4],)
        if cur <= pv:
            return "not after the previous key in the order kind, clock, scenario, period, predTs"
    return None


def check_side(fname, rows, side, probs, keyprobs):
    """Header, row count, field count, key and format guards of one side. True when cells can be compared."""
    spec = FILES[fname]
    header = spec["cols"]
    if rows[0] != header:
        probs.append(("-", "header", ",".join(rows[0]), ",".join(header),
                      "%s file has a different header than expected" % side))
        return False
    data = rows[1:]
    if spec["nrows"] is not None and len(data) != spec["nrows"]:
        probs.append(("-", "rows", str(len(data)), str(spec["nrows"]),
                      "%s file has %d data rows, %d expected" % (side, len(data), spec["nrows"])))
    ok = True
    kidx = [header.index(c) for c in spec["keycols"]]
    prev = None
    for i, r in enumerate(data):
        if len(r) != len(header):
            probs.append(("row %d" % (i + 1), "-", str(len(r)), str(len(header)),
                          "%s wrong number of fields" % side))
            ok = False
            prev = None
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
        if spec["keys"] is None:     # listing_rows.csv: allowed values in the stated order
            why = listing_key_problem(kt, prev)
            if why:
                keyprobs.setdefault(i + 1, []).append((side, key, "an allowed key in the stated order (" + why + ")"))
            prev = kt if not why or why.startswith("not after") else None
        elif i < len(spec["keys"]):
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
    spec = FILES[fname]
    kpa, kpb = {}, {}
    oka = check_side(fname, A, "first-folder", probs, kpa)
    okb = check_side(fname, B, "second-folder", probs, kpb)
    for i in sorted(set(kpa) | set(kpb)):
        for side, found, exp in kpa.get(i, []) + kpb.get(i, []):
            probs.append(("row %d" % i, "key", found, exp,
                          "%s key is not the expected key (expected values and order of 9.2 and 12)" % side))
    keymismatch = False
    if spec["keys"] is None and oka and okb and A[0] == B[0]:   # listing: the two sides must agree on the keys
        kidx = [spec["cols"].index(c) for c in spec["keycols"]]
        for i in range(1, min(len(A), len(B))):
            ka = "|".join(A[i][j] for j in kidx)
            kb = "|".join(B[i][j] for j in kidx)
            if ka != kb:
                probs.append(("row %d" % i, "key", ka, kb, "the two sides have different keys (they must agree)"))
                keymismatch = True
    if len(A) != len(B):
        probs.append(("-", "rows", str(len(A) - 1), str(len(B) - 1), "the two files have different numbers of data rows"))
    elif oka and okb and not kpa and not kpb and not keymismatch:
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
def listing_keys(n):
    """n valid listing keys in the stated order (kind, clock, scenario, period, predTs)."""
    out = []
    for kd in ("impossible", "within_breaks_floor"):
        for c in CLOCKS:
            for s in SCENARIOS:
                for p in PERIODS:
                    for h in (3, 4):
                        out.append((kd, c, s, p, "2015-06-20T%02d:00:00.000Z" % (h + (12 if p == "test" else 0))))
    return out[:n]


def synth_rows(fname, nlist=5):
    spec = FILES[fname]
    keys = spec["keys"] if spec["keys"] is not None else listing_keys(nlist)
    rows = []
    for i, key in enumerate(keys):
        kv = dict(zip(spec["keycols"], key))
        r = []
        for c, t in zip(spec["cols"], spec["types"]):
            if c in kv:
                r.append(kv[c])
            elif fname == "checks.csv":
                r.append(key[0] if c == "description" else {"expected": "0", "got": "0", "result": "P"}[c])
            elif fname == "row_accounting.csv" and c == "condition":
                r.append(ACC_COND[int(kv["step"])] if kv["scope"] != "event_a1" else ["read", "before_first_run"][int(kv["step"])])
            elif t == "T":
                r.append("ok")
            elif t == "I":
                r.append("1")
            else:
                r.append("0.500000")
        rows.append(r)
    if fname == "A1_event_rows.csv":   # blanks on both sides must compare equal
        for c in ("b_floor", "m24", "lf_rising"):
            rows[3][spec["cols"].index(c)] = ""
    return rows


def make_folder(d, nlist=5):
    os.makedirs(d, exist_ok=True)
    for fname in ORDER:
        with open(os.path.join(d, fname), "w", encoding="utf-8", newline="") as f:
            f.write(",".join(FILES[fname]["cols"]) + "\n")
            for r in synth_rows(fname, nlist):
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


def self_test():
    fails = 0
    ncase = 0
    # structural sanity of the tables against the contract
    assert FILES["checks.csv"]["keys"][0] == ("U01_round",) and FILES["checks.csv"]["keys"][-1] == ("M09_fallsrise_margin",)
    assert FILES["row_accounting.csv"]["keys"][7] == ("real_central_central", "0")
    assert FILES["row_accounting.csv"]["keys"][-1] == ("event_a1", "1")
    assert FILES["reading_rule.csv"]["keys"][18] == ("case_lag", "shown", "central", "L1_k1")
    assert FILES["A5_refuted.csv"]["keys"][9] == ("dead_shape", "central", "central")
    assert FILES["B2_intervals.csv"]["keys"][3] == ("design", "all", "shown", "central", "d_low")
    with tempfile.TemporaryDirectory() as tmp:
        def case(name, setup, want_code, want_in_output, not_in_output=(), nlist=5):
            nonlocal fails, ncase
            ncase += 1
            a, b = os.path.join(tmp, "a%d" % ncase), os.path.join(tmp, "b%d" % ncase)
            make_folder(a, nlist)
            make_folder(b, nlist)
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
        X = "B4_level.csv"   # a tolerance file with decimal columns (mean_share, ratio_of_means), integer n, text keys

        case("identical files", lambda a, b: None, 0,
             ["BYTE-IDENTICAL: yes", "SUMMARY: 20 files: 20 IDENTICAL, 0 EQUAL WITHIN TOLERANCE, 0 DIFFER"],
             ["BYTE-IDENTICAL: no"])
        case("decimal difference 0.004 inside tolerance",
             lambda a, b: set_cell(P(b, X), L, "mean_share", "0.504000"), 0,
             ["B4_level.csv: EQUAL WITHIN TOLERANCE (1 decimal cells differ, columns mean_share; largest absolute "
              "difference 0.004000 in column mean_share at key real|design|central|ceiling", "BYTE-IDENTICAL: no",
              "1 EQUAL WITHIN TOLERANCE"])
        case("decimal difference exactly 0.01 inside tolerance (A1 file)",
             lambda a, b: set_cell(P(b, "A1_event_rows.csv"), L, "lf_q", "0.510000"), 0,
             ["A1_event_rows.csv: EQUAL WITHIN TOLERANCE", "0.010000"])
        case("negative decimals inside tolerance (-0.495 vs -0.5)",
             lambda a, b: (set_cell(P(a, "B2_errors.csv"), L, "bias_lf", "-0.500000"),
                           set_cell(P(b, "B2_errors.csv"), L, "bias_lf", "-0.495000")), 0,
             ["B2_errors.csv: EQUAL WITHIN TOLERANCE", "0.005000"])
        case("two columns inside tolerance, largest reported",
             lambda a, b: (set_cell(P(b, X), L, "mean_share", "0.502000"),
                           set_cell(P(b, X), L + 1, "ratio_of_means", "0.508000")), 0,
             ["columns mean_share,ratio_of_means", "0.008000 in column ratio_of_means"])
        case("decimal difference 0.010001 outside tolerance",
             lambda a, b: set_cell(P(b, X), L, "mean_share", "0.510001"), 1,
             ["B4_level.csv: DIFFER", "more than 0.01", "key=real|design|central|ceiling", "first='0.500000' second='0.510001'"])
        case("decimal difference 0.02 outside tolerance (B2_intervals lo)",
             lambda a, b: set_cell(P(b, "B2_intervals.csv"), 2, "lo", "0.520000"), 1,
             ["B2_intervals.csv: DIFFER", "more than 0.01"])
        case("integer column differs by 1 (tolerance file)",
             lambda a, b: set_cell(P(b, X), L, "n", "2"), 1, ["B4_level.csv: DIFFER", "integer column must be equal as text"])
        case("text difference (state_central in A1)",
             lambda a, b: set_cell(P(b, "A1_event_rows.csv"), L, "state_central", "break"), 1,
             ["A1_event_rows.csv: DIFFER", "text column must be equal as text"])
        case("text difference (note_id in B1)",
             lambda a, b: set_cell(P(b, "B1_share.csv"), L, "note_id", "creek_by_construction"), 1,
             ["B1_share.csv: DIFFER", "text column"])
        case("blank against a number (decimal column)",
             lambda a, b: set_cell(P(b, X), L, "mean_share", ""), 1, ["B4_level.csv: DIFFER", "blank against a value"])
        case("number against a blank (decimal column)",
             lambda a, b: set_cell(P(a, X), L, "ratio_of_means", ""), 1, ["blank against a value"])
        case("blank against an integer",
             lambda a, b: set_cell(P(b, "A2_volume_share.csv"), 1, "n_grid", ""), 1,
             ["A2_volume_share.csv: DIFFER", "blank against"])
        case("blank on both sides is equal (A1 blanks in b_floor, m24, lf_rising)", lambda a, b: None, 0,
             ["A1_event_rows.csv: IDENTICAL"])
        case("FORMAT difference: decimal against integer text",
             lambda a, b: set_cell(P(b, X), L, "mean_share", "1"), 1, ["FORMAT difference"])
        case("integer column written %.6f on both sides (type guard)",
             lambda a, b: [set_cell(P(d, X), L, "n", "1.000000") for d in (a, b)], 1,
             ["B4_level.csv: DIFFER", "integer column holds a decimal"])
        case("decimal column written as integer on both sides (type guard)",
             lambda a, b: [set_cell(P(d, X), L, "mean_share", "1") for d in (a, b)], 1,
             ["B4_level.csv: DIFFER", "decimal column holds an integer"])
        case("exact file checks.csv text difference",
             lambda a, b: set_cell(P(b, "checks.csv"), 40, "got", "1"), 1, ["checks.csv: DIFFER", "tolerance 0"])
        case("exact file row_accounting.csv integer difference",
             lambda a, b: set_cell(P(b, "row_accounting.csv"), 5, "rows_left", "2"), 1,
             ["row_accounting.csv: DIFFER", "tolerance 0"])
        case("exact file groups.csv integer difference",
             lambda a, b: set_cell(P(b, "groups.csv"), 5, "n_base", "2"), 1, ["groups.csv: DIFFER", "tolerance 0"])
        case("exact file floor_check.csv integer difference",
             lambda a, b: set_cell(P(b, "floor_check.csv"), 5, "n_set", "2"), 1, ["floor_check.csv: DIFFER", "tolerance 0"])
        case("exact file A5_refuted.csv with 0.004 difference",
             lambda a, b: set_cell(P(b, "A5_refuted.csv"), 3, "p0", "0.504000"), 1, ["A5_refuted.csv: DIFFER", "tolerance 0"])
        case("exact file B5_summary.csv integer difference",
             lambda a, b: set_cell(P(b, "B5_summary.csv"), 3, "n_usable", "2"), 1, ["B5_summary.csv: DIFFER", "tolerance 0"])
        case("exact file reading_rule.csv text difference",
             lambda a, b: set_cell(P(b, "reading_rule.csv"), 38, "label", "large"), 1,
             ["reading_rule.csv: DIFFER", "tolerance 0"])
        case("exact file reading_rule.csv net_share 0.004 difference",
             lambda a, b: set_cell(P(b, "reading_rule.csv"), 3, "net_share", "0.504000"), 1,
             ["reading_rule.csv: DIFFER", "tolerance 0"])
        case("exact file B3_transition.csv 0.004 difference",
             lambda a, b: set_cell(P(b, "B3_transition.csv"), 3, "share_explained", "0.504000"), 1,
             ["B3_transition.csv: DIFFER", "tolerance 0"])
        case("tolerance files (not exact): A3, B1, B2_envelope, B5_rises accept 0.004",
             lambda a, b: (set_cell(P(b, "A3_per_sqmi.csv"), 1, "area_sqmi", "0.504000"),
                           set_cell(P(b, "B1_share.csv"), 1, "mean", "0.504000"),
                           set_cell(P(b, "B2_envelope.csv"), 1, "min_all", "0.504000"),
                           set_cell(P(b, "B5_rises.csv"), 1, "v_lf", "0.504000")), 0,
             ["4 EQUAL WITHIN TOLERANCE", "16 IDENTICAL"])
        case("missing file (second folder)", lambda a, b: os.remove(P(b, "A3_per_sqmi.csv")), 1,
             ["A3_per_sqmi.csv: DIFFER", "file missing in the second folder"])
        case("missing file (first folder)", lambda a, b: os.remove(P(a, "groups.csv")), 1,
             ["groups.csv: DIFFER", "file missing in the first folder"])
        case("missing file on both sides", lambda a, b: (os.remove(P(a, "groups.csv")), os.remove(P(b, "groups.csv"))), 1,
             ["file missing in both folders"])
        case("run stopped after checks.csv (other files missing)",
             lambda a, b: [os.remove(P(d, f)) for d in (a, b) for f in ORDER if f != "checks.csv"], 1,
             ["A1_event_rows.csv: DIFFER", "checks.csv: IDENTICAL", "19 DIFFER"])
        case("extra .csv on one side only",
             lambda a, b: open(P(b, "scratch.csv"), "w").close(), 1,
             ["scratch.csv: DIFFER (a .csv file of another name on the second folder only)", "1 extra .csv"])
        case("extra .csv on the first side only",
             lambda a, b: open(P(a, "old_copy.csv"), "w").close(), 1, ["on the first folder only"])
        case("extra .csv on both sides and a non-csv file are ignored",
             lambda a, b: (open(P(a, "x.csv"), "w").close(), open(P(b, "x.csv"), "w").close(),
                           open(P(b, "notes.txt"), "w").close()), 0, ["0 extra .csv"])
        case("empty file", lambda a, b: open(P(b, X), "w").close(), 1, ["B4_level.csv: DIFFER", "is empty"])

        def swap_rows(a, b):
            edit_lines(P(b, X), lambda L_: L_.__setitem__(slice(2, 4), [L_[3], L_[2]]))
        case("different row order (two rows swapped)", swap_rows, 1,
             ["B4_level.csv: DIFFER", "key is not the expected key"])
        case("different row order in an exact file", lambda a, b: edit_lines(
            P(b, "groups.csv"), lambda L_: L_.__setitem__(slice(1, 3), [L_[2], L_[1]])), 1,
             ["groups.csv: DIFFER", "key is not the expected key"])
        case("different row order in A1 (clocks swapped inside a run)", lambda a, b: edit_lines(
            P(b, "A1_event_rows.csv"), lambda L_: L_.__setitem__(slice(1, 3), [L_[2], L_[1]])), 1,
             ["A1_event_rows.csv: DIFFER", "key is not the expected key"])

        def shared_wrong_key(a, b):
            for d in (a, b):
                set_cell(P(d, X), 5, "scenario", "ceiling_x")
        case("key wrong on both sides (they agree with each other)", shared_wrong_key, 1,
             ["B4_level.csv: DIFFER", "expected values and order"])
        case("A1 tick wrong on both sides (not the log's tick)",
             lambda a, b: [set_cell(P(d, "A1_event_rows.csv"), 1, "tick", "2026-11-25T18:01:06.832Z") for d in (a, b)], 1,
             ["A1_event_rows.csv: DIFFER", "key is not the expected key"])
        case("B5_rises unit_id wrong on both sides",
             lambda a, b: [set_cell(P(d, "B5_rises.csv"), 1, "unit_id", "E999") for d in (a, b)], 1,
             ["B5_rises.csv: DIFFER", "key is not the expected key"])
        case("different header (renamed column)",
             lambda a, b: edit_lines(P(b, X), lambda L_: L_.__setitem__(0, L_[0].replace("mean_share", "mean"))), 1,
             ["B4_level.csv: DIFFER", "different header"])
        case("different header (columns swapped, both sides)",
             lambda a, b: [edit_lines(P(d, "groups.csv"), lambda L_: L_.__setitem__(
                 0, "period,group,n_base,n_central_central,n_central_floor,n_central_ceiling,n_long_floor,"
                    "n_long_central,n_long_ceiling,n_short_floor,n_short_central,n_short_ceiling")) for d in (a, b)], 1,
             ["groups.csv: DIFFER", "different header"])
        case("different number of data rows (last row dropped, one side)",
             lambda a, b: edit_lines(P(b, "A3_per_sqmi.csv"), lambda L_: (L_.pop(-1), L_.pop(-1), L_.append(""))), 1,
             ["A3_per_sqmi.csv: DIFFER", "different numbers of data rows", "3 data rows, 4 expected"])
        case("extra data row (one side)",
             lambda a, b: edit_lines(P(b, "A3_per_sqmi.csv"), lambda L_: L_.insert(-1, "Extra,1,1.000000,1,0,1.000000,1.000000")), 1,
             ["A3_per_sqmi.csv: DIFFER", "different numbers of data rows"])
        case("header only (run stopped early), both sides",
             lambda a, b: [edit_lines(P(d, "checks.csv"), lambda L_: L_.__setitem__(slice(1, None), [""])) for d in (a, b)], 1,
             ["checks.csv: DIFFER", "0 data rows, 100 expected"])
        case("wrong field count", lambda a, b: edit_lines(P(b, X), lambda L_: L_.__setitem__(3, L_[3] + ",1")), 1,
             ["B4_level.csv: DIFFER", "wrong number of fields"])
        case("exponent notation", lambda a, b: set_cell(P(b, X), L, "mean_share", "1e-05"), 1,
             ["B4_level.csv: DIFFER", "numeric cell is not blank"])
        case("NA in a numeric cell", lambda a, b: set_cell(P(b, X), L, "mean_share", "NA"), 1, ["missing-value token"])
        case("NaN and Inf", lambda a, b: (set_cell(P(a, X), L, "mean_share", "NaN"),
                                          set_cell(P(b, X), L, "mean_share", "Inf")), 1, ["missing-value token"])
        case("plus sign", lambda a, b: set_cell(P(b, X), L, "mean_share", "+0.500000"), 1, ["numeric cell is not blank"])
        case("wrong number of decimals (0.5000), both sides",
             lambda a, b: [set_cell(P(d, X), L, "mean_share", "0.5000") for d in (a, b)], 1,
             ["B4_level.csv: DIFFER", "numeric cell is not blank"])
        case("negative zero in a decimal cell", lambda a, b: set_cell(P(b, X), L, "mean_share", "-0.000000"), 1,
             ["negative zero"])
        case("negative zero on both sides (identical bytes still fail)",
             lambda a, b: [set_cell(P(d, X), L, "mean_share", "-0.000000") for d in (a, b)], 1,
             ["B4_level.csv: DIFFER", "negative zero"], ["B4_level.csv: IDENTICAL"])
        case("negative zero inside a text cell of checks.csv",
             lambda a, b: [set_cell(P(d, "checks.csv"), 40, "got", "-0.000000:0.5") for d in (a, b)], 1,
             ["checks.csv: DIFFER", "negative zero"])
        case("BOM", lambda a, b: [edit_lines(P(d, "groups.csv"), lambda L_: L_.__setitem__(0, "\ufeff" + L_[0])) for d in (a, b)], 1,
             ["groups.csv: DIFFER", "byte-order mark"])
        case("quote character", lambda a, b: set_cell(P(b, "checks.csv"), 3, "description", '"U03_time"'), 1,
             ["quote character"])
        case("CR character", lambda a, b: edit_lines(P(b, "groups.csv"), lambda L_: L_.__setitem__(2, L_[2] + "\r")), 1,
             ["CR character"])
        case("no final newline", lambda a, b: edit_lines(P(b, "groups.csv"), lambda L_: L_.pop()), 1, ["no final newline"])
        case("trailing space in a cell", lambda a, b: set_cell(P(b, "A1_event_rows.csv"), L, "state_floor", "ok "), 1,
             ["leading or trailing space"])
        case("leading space in a number", lambda a, b: set_cell(P(b, X), L, "mean_share", " 0.500000"), 1,
             ["leading or trailing space"])
        case("invalid UTF-8", lambda a, b: open(P(b, "groups.csv"), "ab").write(b"\xff\xfe\n"), 1, ["not valid UTF-8"])
        case("one file within tolerance and one differing: overall DIFFER, summary counts",
             lambda a, b: (set_cell(P(b, X), L, "mean_share", "0.504000"),
                           set_cell(P(b, "groups.csv"), 5, "n_base", "9")), 1,
             ["B4_level.csv: EQUAL WITHIN TOLERANCE", "groups.csv: DIFFER", "18 IDENTICAL, 1 EQUAL WITHIN TOLERANCE, 1 DIFFER"])
        case("tolerance-only differences in several files agree (exit 0)",
             lambda a, b: (set_cell(P(b, X), L, "mean_share", "0.504000"),
                           set_cell(P(b, "B2_errors.csv"), L, "low_lf", "0.499000"),
                           set_cell(P(b, "A2_volume_share.csv"), 1, "share", "0.500001")), 0,
             ["17 IDENTICAL, 3 EQUAL WITHIN TOLERANCE, 0 DIFFER"])
        case("DIFFER lists at most the first cells with keys",
             lambda a, b: [set_cell(P(b, "B2_errors.csv"), i, "low_lf", "9.000000") for i in range(1, 30)], 1,
             ["29 problem(s), first 8 shown", "key=real|design|all|shown|central|floor"])

        # listing_rows.csv: variable length, keys taken from the sides, order checked
        case("listing: zero rows on both sides (header only) agree", lambda a, b: None, 0,
             ["listing_rows.csv: IDENTICAL"], (), 0)
        case("listing: 5 rows on both sides agree", lambda a, b: None, 0, ["listing_rows.csv: IDENTICAL"], (), 5)
        case("listing: 17 rows on both sides agree (all kinds, clocks, scenarios, periods used)", lambda a, b: None, 0,
             ["listing_rows.csv: IDENTICAL"], (), 17)
        case("listing: different lengths (one extra row on the second side)",
             lambda a, b: edit_lines(P(b, "listing_rows.csv"), lambda L_: L_.insert(-1, ",".join(
                 ["within_breaks_floor", "short", "ceiling", "test", "2020-01-01T00:00:00.000Z"] + ["0.500000"] * 7 + ["1"]))),
             1, ["listing_rows.csv: DIFFER", "different numbers of data rows"])
        case("listing: different lengths (0 rows against 5)",
             lambda a, b: edit_lines(P(b, "listing_rows.csv"), lambda L_: L_.__setitem__(slice(1, None), [""])), 1,
             ["listing_rows.csv: DIFFER", "different numbers of data rows"])
        case("listing: same length, one key differs between the sides",
             lambda a, b: set_cell(P(b, "listing_rows.csv"), 2, "predTs", "2015-06-20T05:00:00.000Z"), 1,
             ["listing_rows.csv: DIFFER", "the two sides have different keys"])
        case("listing: same length, a different kind of row on one side",
             lambda a, b: set_cell(P(b, "listing_rows.csv"), 1, "kind", "within_breaks_floor"), 1,
             ["listing_rows.csv: DIFFER"])
        case("listing: keys equal but out of order on both sides",
             lambda a, b: [edit_lines(P(d, "listing_rows.csv"), lambda L_: L_.__setitem__(slice(1, 3), [L_[2], L_[1]]))
                           for d in (a, b)], 1, ["listing_rows.csv: DIFFER", "not after the previous key"])
        case("listing: duplicate key on both sides",
             lambda a, b: [edit_lines(P(d, "listing_rows.csv"), lambda L_: L_.__setitem__(2, L_[1])) for d in (a, b)], 1,
             ["listing_rows.csv: DIFFER", "not after the previous key"])
        case("listing: a kind that does not exist, both sides",
             lambda a, b: [set_cell(P(d, "listing_rows.csv"), 1, "kind", "floor_break") for d in (a, b)], 1,
             ["listing_rows.csv: DIFFER", "value not allowed"])
        case("listing: predTs of the wrong form, both sides",
             lambda a, b: [set_cell(P(d, "listing_rows.csv"), 1, "predTs", "2015-06-20 03:00") for d in (a, b)], 1,
             ["listing_rows.csv: DIFFER", "predTs not of the form"])
        case("listing: decimal 0.004 inside tolerance", lambda a, b: set_cell(P(b, "listing_rows.csv"), 2, "e_lf", "0.504000"), 0,
             ["listing_rows.csv: EQUAL WITHIN TOLERANCE", "0.004000"])
        case("listing: decimal 0.02 outside tolerance", lambda a, b: set_cell(P(b, "listing_rows.csv"), 2, "t_lf", "0.520000"), 1,
             ["listing_rows.csv: DIFFER", "more than 0.01"])
        case("listing: blank m24 against a number", lambda a, b: set_cell(P(b, "listing_rows.csv"), 2, "m24", ""), 1,
             ["listing_rows.csv: DIFFER", "blank against a value"])
        case("listing: lf_also_below blank on both sides is equal",
             lambda a, b: [set_cell(P(d, "listing_rows.csv"), 1, "lf_also_below", "") for d in (a, b)], 0,
             ["listing_rows.csv: IDENTICAL"])
        case("listing: wrong header", lambda a, b: edit_lines(P(b, "listing_rows.csv"), lambda L_: L_.__setitem__(
            0, L_[0].replace("predTs", "pred_ts"))), 1, ["listing_rows.csv: DIFFER", "different header"])

        # checks.csv: failing result letters are reported (report only)
        def fail_both(a, b):
            for d in (a, b):
                set_cell(P(d, "checks.csv"), 7, "result", "F")
        case("checks: the same failing row on both sides is reported, files agree",
             fail_both, 0, ["CHECKS: first folder: 1 of 100 rows with result F; second folder: 1 of 100 rows with result F",
                            "WARNING (report only", "checks.csv: IDENTICAL"])
        case("checks: clean run reports 0 and 0",
             lambda a, b: None, 0, ["CHECKS: first folder: 0 of 100 rows with result F; second folder: 0 of 100 rows with result F"],
             ["WARNING"])
        case("checks: failing row on one side only differs and is reported",
             lambda a, b: set_cell(P(b, "checks.csv"), 7, "result", "F"), 1,
             ["checks.csv: DIFFER", "first folder: 0 of 100 rows with result F; second folder: 1 of 100"])

        def stopped_both(a, b):
            for d in (a, b):
                edit_lines(P(d, "checks.csv"), lambda L_: L_.__setitem__(slice(11, None), [""]))
                set_cell(P(d, "checks.csv"), 10, "result", "F")
                for f in ORDER:
                    if f != "checks.csv":
                        os.remove(P(d, f))
        case("checks: a stopped run (F row, other files missing) is DIFFER, never AGREE",
             stopped_both, 1, ["20 DIFFER", "1 of 10 rows with result F; second folder: 1 of 10 rows with result F"])
        case("checks: only one checks.csv present gives no report line",
             lambda a, b: os.remove(P(b, "checks.csv")), 1, ["checks.csv: DIFFER"], ["CHECKS:"])
        case("checks: two F rows on each side counted",
             lambda a, b: [set_cell(P(d, "checks.csv"), i, "result", "F") for d in (a, b) for i in (2, 9)], 0,
             ["first folder: 2 of 100 rows with result F; second folder: 2 of 100"])

        # command line behaviour without touching any real folder
        buf = io.StringIO()
        ncase += 1
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            c1 = main(["prog", "only_one_folder"])
            c2 = run(os.path.join(tmp, "no_such_a"), os.path.join(tmp, "no_such_b"))
            c3 = main(["prog", "--self-test", "extra"])
        dflt = default_dirs()
        ok = (c1 == 2 and c2 == 1 and c3 == 2 and dflt[0].endswith(os.path.join("creek_look_2026-11-27", "py"))
              and dflt[1].endswith(os.path.join("creek_look_2026-11-27", "r")))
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
