import math
from bisect import bisect_left


class Stop(Exception):
    pass


def stop(msg):
    raise Stop(msg)


# ---------- input ----------
def read_csv(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        text = f.read()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    out = []
    for ln in lines:
        if ln == "":
            stop("empty line in " + path)
        out.append(ln.split(","))
    header = out[0]
    for r in out[1:]:
        if len(r) != len(header):
            stop("field count in " + path)
    return header, out[1:]


# ---------- time ----------
def days_from_civil(Y, M, D):
    y = Y - (1 if M <= 2 else 0)
    era = y // 400
    yoe = y - era * 400
    mm = M + 9 if M <= 2 else M - 3
    doy = (153 * mm + 2) // 5 + D - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def parse_time(s):
    Y = int(s[0:4]); M = int(s[5:7]); D = int(s[8:10])
    HH = int(s[11:13]); MM = int(s[14:16]); SS = int(s[17:19]); mmm = int(s[20:23])
    days = days_from_civil(Y, M, D)
    ms = ((days * 86400 + HH * 3600 + MM * 60 + SS) * 1000) + mmm
    return float(ms), days * 24 + HH


def epoch_ms(s):
    return parse_time(s)[0]


def iso(x):
    m = int(math.floor(x))
    ms = m % 86400000
    days = m // 86400000
    HH = ms // 3600000
    MM = (ms % 3600000) // 60000
    SS = (ms % 60000) // 1000
    mmm = ms % 1000
    z = days + 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    mo = mp + 3 if mp < 10 else mp - 9
    if mo <= 2:
        y = y + 1
    return "%04d-%02d-%02dT%02d:%02d:%02d.%03dZ" % (y, mo, d, HH, MM, SS, mmm)


SEEN_MS = epoch_ms("2026-11-29T01:50:00.000Z")
FALL_START_MS = epoch_ms("2026-11-28T12:00:00.000Z")
FALL_END_MS = epoch_ms("2026-11-30T18:00:00.000Z")
FALL_CUT_MS = epoch_ms("2026-11-30T00:00:00.000Z")


# ---------- formats ----------
def fI(x):
    if x is None:
        return ""
    if x != math.floor(x):
        stop("non-whole value for I: %r" % (x,))
    return "%d" % int(x)


def fD(x):
    if x is None:
        return ""
    s = "%.6f" % x
    if s == "-0.000000":
        s = "0.000000"
    return s


def fB(x):
    return fI(x)


def rnd(x):
    return float(math.floor(x + 0.5))


# ---------- series ----------
class Series:
    def __init__(self, pairs):
        pairs = sorted(pairs, key=lambda p: p[0])
        self.r = [p[0] for p in pairs]
        self.v = [p[1] for p in pairs]
        self.d = {}
        for r, v in pairs:
            if r in self.d:
                stop("duplicate r in series")
            self.d[r] = v

    def R(self, x):
        rs = self.r
        i = bisect_left(rs, x)
        if i < len(rs) and rs[i] == x:
            return self.v[i]
        if len(rs) == 0 or x < rs[0] or x > rs[-1]:
            return None
        j = i - 1
        rj = rs[j]; rk = rs[i]
        if (rk - rj) > 3600000.0:
            return None
        vj = self.v[j]; vk = self.v[i]
        return vj + ((vk - vj) * ((x - rj) / (rk - rj)))

    def X(self, x):
        return self.d.get(x)


def build():
    th, trows = read_csv("data/tick_log_rise.csv")
    rh, rrows = read_csv("data/readings_rise.csv")
    ti = {n: i for i, n in enumerate(th)}
    ri = {n: i for i, n in enumerate(rh)}
    needed = ["tick", "lf_q", "lf_qT", "ef_h", "ef_hT", "corr_unc", "ceil_lim", "ceil_bound",
              "final_cfs", "out", "in_tC", "ef_type"]
    for n in needed:
        if n not in ti:
            stop("missing column " + n)
    for n in ["t_ms", "site", "parameter", "value"]:
        if n not in ri:
            stop("missing column " + n)
    pl = {"LF": [], "DR": [], "EF": []}
    for r in rrows:
        v = r[ri["value"]]
        if v == "":
            continue
        key = (r[ri["site"]], r[ri["parameter"]])
        name = {("01646500", "00060"): "LF", ("01646000", "00060"): "DR",
                ("01644148", "00065"): "EF"}.get(key)
        if name is None:
            continue
        pl[name].append((float(r[ri["t_ms"]]), float(v)))
    series = {k: Series(v) for k, v in pl.items()}
    rows = []
    for r in trows:
        d = {n: r[ti[n]] for n in needed}
        rows.append(d)
    rows.sort(key=lambda d: d["tick"])
    for d in rows:
        if d["out"] == "predicted":
            for f in ["lf_q", "lf_qT", "corr_unc", "ceil_lim", "ceil_bound", "final_cfs"]:
                if d[f] == "":
                    stop("empty field %s on predicted row %s" % (f, d["tick"]))
            if d["ceil_bound"] not in ("true", "false"):
                stop("ceil_bound")
    return rows, series


# ---------- windows ----------
WINDOWS = ["main", "creek"]
RANGES = {
    "main": ("2026-11-28T12", "2026-11-30T12", ["2026-11-28T09", "2026-11-28T10", "2026-11-28T11"]),
    "creek": ("2026-11-26T12", "2026-11-27T18", ["2026-11-26T09", "2026-11-26T10", "2026-11-26T11"]),
}


def classify(h):
    for w in WINDOWS:
        a, b, lead = RANGES[w]
        if a <= h <= b:
            return w, "window"
        if h in lead:
            return w, "lead"
    return None


def hour_name_of_key(k):
    return iso(float(k * 3600000))[0:13]


def expected_hours(w):
    a, b, lead = RANGES[w]
    ka = parse_time(a + ":00:00.000Z")[1]
    kb = parse_time(b + ":00:00.000Z")[1]
    return list(range(ka - 3, kb + 1))


CLOCKS = ["central", "long", "short"]
NUMS = ["P", "N", "Y0", "Y1", "YE", "CEF", "C125", "F0"]
CELLS = []
for ys in (1, 2):
    for ck in CLOCKS:
        CELLS.append(("y%d_%s" % (ys, ck), ys, ck))
SETS = ["all", "seen", "not_seen"]


def main():
    rows, S = build()
    LF, DR, EF = S["LF"], S["DR"], S["EF"]

    # group rows by hour
    kept = {}      # hour key -> row (kept)
    dups = []      # unused rows
    for d in rows:
        cl = classify(d["tick"][0:13])
        if cl is None:
            stop("hour outside windows: " + d["tick"])
        t, hk = parse_time(d["tick"])
        d["t"] = t
        d["hk"] = hk
        d["hour"] = d["tick"][0:13]
        d["win"], d["kind"] = cl
        if hk in kept:
            dups.append(d)
        else:
            kept[hk] = d

    left_out = []  # (winidx, hour, tick, clockidx, window, clock, reason)

    def add_left(w, hour, tick, clock, reason):
        left_out.append((WINDOWS.index(w), hour, tick, ["", "central", "long", "short"].index(clock),
                         w, clock, reason))

    for w in WINDOWS:
        for hk in expected_hours(w):
            if hk not in kept:
                add_left(w, hour_name_of_key(hk), "", "", "no_log_row")
    for d in dups:
        add_left(d["win"], d["hour"], d["tick"], "", "duplicate_hour")

    # per-run quantities
    runs = {"main": [], "creek": []}
    for d in sorted(kept.values(), key=lambda d: d["tick"]):
        if d["kind"] == "window":
            runs[d["win"]].append(d)

    for w in WINDOWS:
        for d in runs[w]:
            d["known_app"] = 1 if d["hour"] in ("2026-11-28T12", "2026-11-28T13", "2026-11-28T20") else 0
            d["est"] = d["out"] == "predicted"
            if not d["est"]:
                add_left(w, d["hour"], d["tick"], "", "no_estimate")
                continue
            t = d["t"]
            L = float(d["lf_q"]); u = float(d["corr_unc"]); cap = float(d["ceil_lim"])
            lfqT = float(d["lf_qT"])
            d["L"] = L; d["u"] = u; d["cap"] = cap
            d["capped"] = 1 if d["ceil_bound"] == "true" else 0
            prev = kept.get(d["hk"] - 3)
            L3 = None
            if prev is not None and prev["lf_q"] != "":
                L3 = float(prev["lf_q"])
            d["L3"] = L3
            d["rising"] = 1 if (L3 is not None and L > L3) else 0
            Qc = min(max(L, 1400.0), 20000.0)
            c0 = 98.2 * (Qc ** -0.3935)
            d["c0"] = c0
            d["clock"] = {"central": c0, "long": 1.23 * c0, "short": 0.30 * c0}
            a = (t - lfqT) / 3600000.0
            d["age"] = a
            P = float(d["final_cfs"])
            N = rnd(u)
            Y0 = rnd(L)
            if L3 is None:
                Y1 = Y0
            else:
                Y1 = rnd(L + max(0.0, ((L - L3) / 3.0) * (c0 + a)))
            C125 = rnd(min(u, 1.25 * L))
            F0 = max(P, Y0)
            Qe = min(max(L, 1400.0), 12050.0)
            lag = math.exp(5.268869 + ((-0.352907) * math.log(Qe)))
            tauS1 = t - ((0.64 * lag) * 3600000.0)
            tauS2 = lfqT - (lag * 3600000.0)
            S1 = EF.R(tauS1)
            S2 = EF.R(tauS2)
            if d["in_tC"] != "" and float(d["in_tC"]) <= 10.0:
                k = 2.36
            else:
                k = 2.46
            def usable(v):
                return v is not None and 2.5 <= v <= 20.0
            if usable(S1) and usable(S2):
                rho = (S1 / S2) ** k
                fb = 0
            else:
                rho = 1.0
                fb = 1
            YE = rnd(L * rho)
            CEF = rnd(min(u, (1.2 * L) * max(1.0, rho)))
            d.update(P=P, N=N, Y0=Y0, Y1=Y1, C125=C125, F0=F0, lag=lag, S1=S1, S2=S2, k=k,
                     rho=rho, fb=fb, YE=YE, CEF=CEF)
            # clocks
            d["cl"] = {}
            for ck in CLOCKS:
                c = d["clock"][ck]
                tq = t + (c * 3600000.0)
                xdr = tq - (((7.3 / 9.1) * c) * 3600000.0)
                if w == "main":
                    seen = 1 if tq <= SEEN_MS else 0
                else:
                    seen = 1
                y1 = LF.R(tq)
                Dv = DR.R(xdr)
                y2 = (y1 - Dv) if (y1 is not None and Dv is not None) else None
                reason = ""
                if y1 is not None and (500.0 <= y1 <= 500000.0) and y2 is not None and y2 > 0.0:
                    in_set = 1
                else:
                    in_set = 0
                    if tq > LF.r[-1]:
                        reason = "no_yardstick"
                    elif y1 is None:
                        reason = "y1_missing"
                    elif not (500.0 <= y1 <= 500000.0):
                        reason = "y1_out_of_range"
                    elif Dv is None:
                        reason = "dr_missing"
                    else:
                        reason = "y2_not_above_zero"
                    add_left(w, d["hour"], d["tick"], ck, reason)
                d["cl"][ck] = dict(c=c, tq=tq, xdr=xdr, seen=seen, y1=y1, Dv=Dv, y2=y2,
                                   in_set=in_set, reason=reason)

    # per run-cell evaluation
    def evaluate(d, cell):
        cid, ys, ck = cell
        cl = d["cl"][ck]
        res = dict(in_set=cl["in_set"], seen=cl["seen"])
        if not cl["in_set"]:
            return res
        T = cl["y1"] if ys == 1 else cl["y2"]
        res["T"] = T
        e = {}
        for n in NUMS:
            e[n] = ((d[n] - T) / T) * 100.0
        res["e"] = e
        res["excess"] = ((T - d["cap"]) / d["cap"]) * 100.0 if T > d["cap"] else None
        if d["capped"]:
            dP = abs(d["P"] - T); dN = abs(d["N"] - T)
            res["nearer"] = "P" if dP < dN else ("N" if dN < dP else "tie")
            res["below"] = 1 if T <= d["cap"] else 0
        return res

    ev = {}  # (window, tick, cid) -> res
    for w in WINDOWS:
        for d in runs[w]:
            if d["est"]:
                for cell in CELLS:
                    ev[(w, d["tick"], cell[0])] = evaluate(d, cell)

    def set_runs(w, cell, sname):
        out = []
        for d in runs[w]:
            if not d["est"]:
                continue
            r = ev[(w, d["tick"], cell[0])]
            if not r["in_set"]:
                continue
            if sname == "all" or (sname == "seen" and r["seen"] == 1) or (sname == "not_seen" and r["seen"] == 0):
                out.append((d, r))
        return out

    def off(e, q):
        return (e <= -q), (e >= q)

    out_files = []

    # ---- runs.csv
    hdr = ["window", "hour", "tick", "t_ms", "out", "known_app", "L", "age_h", "L3", "c0", "c_central",
           "c_long", "c_short", "P", "N", "cap", "capped", "rising", "Y0", "Y1", "lag", "S1", "S2", "k",
           "rho", "rho_fallback", "YE", "CEF", "C125", "F0", "lf1_central", "lf1_long", "lf1_short"]
    lines = [",".join(hdr)]
    for w in WINDOWS:
        for d in runs[w]:
            row = [w, d["hour"], d["tick"], fI(d["t"]), d["out"], fB(d["known_app"])]
            if not d["est"]:
                row += [""] * (len(hdr) - len(row))
            else:
                row += [fI(d["L"]), fD(d["age"]), fI(d["L3"]), fD(d["c0"]),
                        fD(d["clock"]["central"]), fD(d["clock"]["long"]), fD(d["clock"]["short"]),
                        fI(d["P"]), fI(d["N"]), fD(d["cap"]), fB(d["capped"]), fB(d["rising"]),
                        fI(d["Y0"]), fI(d["Y1"]), fD(d["lag"]), fD(d["S1"]), fD(d["S2"]), fD(d["k"]),
                        fD(d["rho"]), fB(d["fb"]), fI(d["YE"]), fI(d["CEF"]), fI(d["C125"]), fI(d["F0"]),
                        fD(d["cl"]["central"]["y1"]), fD(d["cl"]["long"]["y1"]), fD(d["cl"]["short"]["y1"])]
            lines.append(",".join(row))
    out_files.append(("runs.csv", lines))

    # ---- cells.csv
    chdr = ["window", "hour", "cell", "yardstick", "clock", "c_h", "tq_ms", "tq_iso", "seen", "dr_ms",
            "dr_iso", "D", "y1", "y2", "in_set", "reason", "T", "e_P", "e_N", "e_Y0", "e_Y1", "e_YE",
            "e_CEF", "e_C125", "e_F0", "capped", "rising", "excess_pct", "nearer", "at_or_below_cap",
            "class15", "side_P", "side_N"]
    lines = [",".join(chdr)]
    for w in WINDOWS:
        for d in runs[w]:
            for cell in CELLS:
                cid, ys, ck = cell
                row = {h: "" for h in chdr}
                row.update(window=w, hour=d["hour"], cell=cid, yardstick=fI(ys), clock=ck)
                if not d["est"]:
                    row["in_set"] = "0"
                    row["reason"] = "no_estimate"
                else:
                    cl = d["cl"][ck]
                    r = ev[(w, d["tick"], cid)]
                    row.update(c_h=fD(cl["c"]), tq_ms=fD(cl["tq"]), tq_iso=iso(cl["tq"]), seen=fB(cl["seen"]),
                               dr_ms=fD(cl["xdr"]), dr_iso=iso(cl["xdr"]), D=fD(cl["Dv"]), y1=fD(cl["y1"]),
                               y2=fD(cl["y2"]), in_set=fB(cl["in_set"]), reason=cl["reason"],
                               capped=fB(d["capped"]), rising=fB(d["rising"]))
                    if cl["in_set"]:
                        row["T"] = fD(r["T"])
                        for n in NUMS:
                            row["e_" + n] = fD(r["e"][n])
                        if r["excess"] is not None:
                            row["excess_pct"] = fD(r["excess"])
                        if d["capped"]:
                            row["nearer"] = r["nearer"]
                            row["at_or_below_cap"] = fB(r["below"])
                            eP = r["e"]["P"]; eN = r["e"]["N"]
                            pl, ph = off(eP, 15.0); nl, nh = off(eN, 15.0)
                            po = pl or ph; no = nl or nh
                            if not po and not no:
                                cls = "both_within"
                            elif no and not po:
                                cls = "rescued"
                            elif po and not no:
                                cls = "spoiled"
                            else:
                                cls = "both_off"
                            row["class15"] = cls
                            row["side_P"] = "low" if pl else ("high" if ph else "")
                            row["side_N"] = "low" if nl else ("high" if nh else "")
                lines.append(",".join(row[h] for h in chdr))
    out_files.append(("cells.csv", lines))

    # ---- counts_a, counts_class, labels (main only)
    GROUPS = ["all", "below", "above", "rising", "rising_below", "rising_above"]

    def grp_counts(items):
        res = {}
        for g in GROUPS:
            sel = []
            for d, r in items:
                if g == "all": ok = True
                elif g == "below": ok = r["below"] == 1
                elif g == "above": ok = r["below"] == 0
                elif g == "rising": ok = d["rising"] == 1
                elif g == "rising_below": ok = d["rising"] == 1 and r["below"] == 1
                else: ok = d["rising"] == 1 and r["below"] == 0
                if ok:
                    sel.append(r)
            res[g] = (len(sel), sum_int(1 for r in sel if r["nearer"] == "P"),
                      sum_int(1 for r in sel if r["nearer"] == "N"),
                      sum_int(1 for r in sel if r["nearer"] == "tie"))
        return res

    lines_a = ["set,cell,group,n,A,B,tie"]
    lines_c = ["set,cell,line,n,both_within,rescued,spoiled,both_off,p_low,p_high,n_low,n_high"]
    allcounts = {}
    for sname in SETS:
        for cell in CELLS:
            items = [(d, r) for d, r in set_runs("main", cell, sname) if d["capped"]]
            g = grp_counts(items)
            allcounts[(sname, cell[0])] = g
            for gn in GROUPS:
                n, A, B, tie = g[gn]
                lines_a.append(",".join([sname, cell[0], gn, fI(n), fI(A), fI(B), fI(tie)]))
    for sname in SETS:
        for cell in CELLS:
            items = [(d, r) for d, r in set_runs("main", cell, sname) if d["capped"]]
            for q in (15.0, 10.0, 25.0):
                cnt = {"both_within": 0, "rescued": 0, "spoiled": 0, "both_off": 0}
                pl_n = ph_n = nl_n = nh_n = 0
                for d, r in items:
                    pl, ph = off(r["e"]["P"], q); nl, nh = off(r["e"]["N"], q)
                    po = pl or ph; no = nl or nh
                    if not po and not no: cnt["both_within"] += 1
                    elif no and not po: cnt["rescued"] += 1
                    elif po and not no: cnt["spoiled"] += 1
                    else: cnt["both_off"] += 1
                    pl_n += 1 if pl else 0
                    ph_n += 1 if ph else 0
                    nl_n += 1 if nl else 0
                    nh_n += 1 if nh else 0
                lines_c.append(",".join([sname, cell[0], fI(q), fI(len(items)), fI(cnt["both_within"]),
                                         fI(cnt["rescued"]), fI(cnt["spoiled"]), fI(cnt["both_off"]),
                                         fI(pl_n), fI(ph_n), fI(nl_n), fI(nh_n)]))
    out_files.append(("counts_a.csv", lines_a))
    out_files.append(("counts_class.csv", lines_c))

    # ---- counts_b
    lines_b = ["window,set,cell,n_set,n_above,n_ge5,n_ge10,n_ge15,max_excess,max_excess_tick"]
    for w in WINDOWS:
        for sname in SETS:
            for cell in CELLS:
                items = set_runs(w, cell, sname)
                n_above = 0; g5 = g10 = g15 = 0
                mx = None; mxt = ""
                for d, r in items:
                    ex = r["excess"]
                    if ex is None:
                        continue
                    n_above += 1
                    if ex >= 5.0: g5 += 1
                    if ex >= 10.0: g10 += 1
                    if ex >= 15.0: g15 += 1
                    if mx is None or ex > mx:
                        mx = ex; mxt = d["tick"]
                lines_b.append(",".join([w, sname, cell[0], fI(len(items)), fI(n_above), fI(g5), fI(g10),
                                         fI(g15), fD(mx), mxt]))
    out_files.append(("counts_b.csv", lines_b))

    # ---- counts_c
    lines_cc = ["window,set,cell,number,line,n,within,low,high"]
    for w in WINDOWS:
        for sname in SETS:
            for cell in CELLS:
                items = set_runs(w, cell, sname)
                for nm in NUMS:
                    for q in (15.0, 10.0, 25.0):
                        within = low = high = 0
                        for d, r in items:
                            lo, hi = off(r["e"][nm], q)
                            if lo: low += 1
                            elif hi: high += 1
                            else: within += 1
                        lines_cc.append(",".join([w, sname, cell[0], nm, fI(q), fI(len(items)), fI(within),
                                                  fI(low), fI(high)]))
    out_files.append(("counts_c.csv", lines_cc))

    # ---- labels
    lines_l = ["set,cell,n,A,B,tie,label"]
    for sname in ("not_seen", "all"):
        for cell in CELLS:
            if (sname, cell[0]) in allcounts:
                g = allcounts[(sname, cell[0])]["all"]
            n, A, B, tie = g
            if n < 5: lab = "too few runs to say"
            elif 3 * A >= 2 * n: lab = "the cap helped"
            elif 3 * B >= 2 * n: lab = "the cap hurt"
            else: lab = "no clear difference"
            lines_l.append(",".join([sname, cell[0], fI(n), fI(A), fI(B), fI(tie), lab]))
    out_files.append(("labels.csv", lines_l))

    # ---- left_out
    left_out.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    lines_lo = ["window,hour,tick,clock,reason"]
    for x in left_out:
        lines_lo.append(",".join([x[4], x[1], x[2], x[5], x[6]]))
    out_files.append(("left_out.csv", lines_lo))

    # ---- checks
    lines_k = ["check,item,a,b,diff,result"]

    def ck(check, item, a="", b="", diff="", result=""):
        lines_k.append(",".join([check, item, a, b, diff, result]))

    ck("log_rows", "all", fI(len(rows)), fI(86), "", "equal" if len(rows) == 86 else "different")
    cnt = {"main": 0, "main_lead_in": 0, "creek": 0, "creek_lead_in": 0}
    for d in kept.values():
        cnt[d["win"] + ("" if d["kind"] == "window" else "_lead_in")] += 1
    for item, exp in (("main", 49), ("main_lead_in", 3), ("creek", 31), ("creek_lead_in", 3)):
        ck("run_count", item, fI(cnt[item]), fI(exp), "", "equal" if cnt[item] == exp else "different")
    pred = [d for d in rows if d["out"] == "predicted"]
    for d in pred:
        u = float(d["corr_unc"]); cp = float(d["ceil_lim"])
        a = 1 if d["ceil_bound"] == "true" else 0
        b = 1 if u > cp else 0
        diff = abs(u - cp)
        if a == b: res = "ok"
        elif abs(rnd(10.0 * u) - rnd(10.0 * cp)) <= 1.0: res = "tie_reported"
        else: res = "disagree"
        ck("cap_bound", d["tick"], fB(a), fB(b), fD(diff), res)
    for d in pred:
        a = float(d["ceil_lim"]); b = 1.2 * float(d["lf_q"])
        diff = abs(a - b)
        ck("cap_vs_lf", d["tick"], fD(a), fD(b), fD(diff), "ok" if diff <= 0.05 else "off")
    for d in pred:
        if d["ceil_bound"] == "true":
            a = float(d["final_cfs"]); b = rnd(float(d["ceil_lim"]))
            diff = abs(a - b)
            ck("cap_final", d["tick"], fD(a), fD(b), fD(diff), "ok" if diff <= 1.0 else "off")
        else:
            ck("cap_final", d["tick"], "", "", "", "not_capped")

    def at_time(check, vf, tf, ser):
        for d in rows:
            if d[vf] == "" or d[tf] == "":
                ck(check, d["tick"], "", "", "", "no_log_value")
                continue
            a = float(d[vf])
            b = ser.X(float(d[tf]))
            if b is None:
                ck(check, d["tick"], fD(a), "", "", "no_reading")
            else:
                ck(check, d["tick"], fD(a), fD(b), fD(b - a), "equal" if b == a else "different")
    at_time("lf_at_qT", "lf_q", "lf_qT", LF)
    at_time("ef_at_hT", "ef_h", "ef_hT", EF)
    for d in rows:
        if d["ef_h"] != "" and 2.5 <= float(d["ef_h"]) <= 20.0:
            if d["in_tC"] != "":
                exp = "cold" if float(d["in_tC"]) <= 10.0 else "default"
            else:
                exp = "default-no-temp"
            ck("ef_type", d["tick"], d["ef_type"], exp, "", "equal" if d["ef_type"] == exp else "different")
        else:
            ck("ef_type", d["tick"], "", "", "", "not_checked")
    for item, num in (("2026-11-28T23:10", 13400), ("2026-11-28T23:15", 13500), ("2026-11-28T23:50", 13900),
                      ("2026-11-29T00:45", 14900), ("2026-11-29T01:50", 16500)):
        x = epoch_ms(item + ":00.000Z")
        b = LF.X(x)
        a = float(num)
        if b is None:
            ck("written_28nov", item, fI(a), "", "", "no_reading")
        else:
            ck("written_28nov", item, fI(a), fD(b), fD(b - a), "equal" if b == a else "different")
    ent = [(r, v) for r, v in zip(LF.r, LF.v) if FALL_START_MS <= r <= FALL_END_MS]
    if not ent:
        ck("falling_side", "max_value")
        ck("falling_side", "max_count", fI(0))
        ck("falling_side", "max_first_ms")
        ck("falling_side", "max_last_ms")
        ck("falling_side", "not_covered")
    else:
        mv = ent[0][1]
        for r, v in ent:
            if v > mv: mv = v
        rr = [r for r, v in ent if v == mv]
        ck("falling_side", "max_value", fD(mv))
        ck("falling_side", "max_count", fI(len(rr)))
        ck("falling_side", "max_first_ms", fI(min(rr)), iso(min(rr)))
        ck("falling_side", "max_last_ms", fI(max(rr)), iso(max(rr)))
        ck("falling_side", "not_covered", fB(1 if max(rr) >= FALL_CUT_MS else 0))
    out_files.append(("checks.csv", lines_k))
    return out_files


def sum_int(it):
    n = 0
    for x in it:
        if x:
            n += 1
    return n


if __name__ == "__main__":
    try:
        files = main()
    except Stop as e:
        print("STOP: " + str(e))
        raise SystemExit(1)
    order = ["runs.csv", "cells.csv", "counts_a.csv", "counts_class.csv", "counts_b.csv", "counts_c.csv",
             "labels.csv", "left_out.csv", "checks.csv"]
    fm = dict(files)
    for name in order:
        text = "\n".join(fm[name]) + "\n"
        with open("py/" + name, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
