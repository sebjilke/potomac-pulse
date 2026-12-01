#!/usr/bin/env python3
"""
Builds the tables of REPORT.md from the analysts' files (py/*.csv; r/ is byte-identical).
Writes report_tables.md: one block per table, each under a line `<!-- NAME -->`.
Display only: it formats numbers the analysts computed; the only arithmetic is rounding for display
and, where marked "outside the plan", one position figure.

Run from analysis/sealed_rise_2026-11-30/:  python3 -I make_report_tables.py
"""
import csv

def load(name):
    with open("py/" + name, newline="") as f:
        return list(csv.DictReader(f))

runs = {(r["window"], r["hour"]): r for r in load("runs.csv")}
cells = load("cells.csv")
labels = load("labels.csv")
counts_a = load("counts_a.csv")
counts_b = load("counts_b.csv")
counts_c = load("counts_c.csv")
counts_class = load("counts_class.csv")

CELLS = ["y1_central", "y1_long", "y1_short", "y2_central", "y2_long", "y2_short"]
CELL_NAME = {"y1_central": "yardstick 1, central clock", "y1_long": "yardstick 1, slower water", "y1_short": "yardstick 1, faster water",
             "y2_central": "yardstick 2, central clock", "y2_long": "yardstick 2, slower water", "y2_short": "yardstick 2, faster water"}
SET_NAME = {"not_seen": "not seen before", "all": "whole rise", "seen": "seen before"}

def n0(x):
    return f"{int(round(float(x))):,}"

def pct(x):
    v = float(x)
    return f"{v:+.1f}%"

def hour_text(h):
    # 2026-11-29T02 -> 29 Nov 02:01 is the run; show day and hour
    return f"{int(h[8:10])} Nov {h[11:13]}:01"

out = []

# --- LABELS
out.append("<!-- LABELS -->")
out.append("| Yardstick and clock | Runs not seen before: capped runs | card nearer | model nearer | ties | label | Whole rise: capped runs | card nearer | model nearer | ties | label |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|")
lab = {(r["set"], r["cell"]): r for r in labels}
for c in CELLS:
    a, b = lab[("not_seen", c)], lab[("all", c)]
    out.append(f"| {CELL_NAME[c]} | {a['n']} | {a['A']} | {a['B']} | {a['tie']} | {a['label']} | {b['n']} | {b['A']} | {b['B']} | {b['tie']} | {b['label']} |")
out.append("")

# --- SPLIT (counts_a)
out.append("<!-- SPLIT -->")
out.append("| Yardstick and clock | Set | Capped runs | Little Falls later at or below the cap | Little Falls later above the cap | of those above: card nearer | model nearer | Capped runs with Little Falls rising at the run |")
out.append("|---|---|---|---|---|---|---|---|")
ca = {(r["set"], r["cell"], r["group"]): r for r in counts_a}
for c in CELLS:
    for s in ("not_seen", "seen", "all"):
        out.append(f"| {CELL_NAME[c]} | {SET_NAME[s]} | {ca[(s,c,'all')]['n']} | {ca[(s,c,'below')]['n']} | {ca[(s,c,'above')]['n']} | {ca[(s,c,'above')]['A']} | {ca[(s,c,'above')]['B']} | {ca[(s,c,'rising')]['n']} |")
out.append("")

# --- CAPPED RUNS, per run, central clock, yardstick 1 (and long clock beside it)
out.append("<!-- CAPPED_RUNS -->")
out.append("| Run (UTC) | Little Falls at the run | Card | Model before the cap | Little Falls later (central) | Card error | Model error | Little Falls later (slower water) | Card error | Model error | Seen before (central) |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|")
cell_of = {(c["window"], c["hour"], c["cell"]): c for c in cells}
for (w, h), r in runs.items():
    if w != "main" or r["capped"] != "1":
        continue
    cc, cl = cell_of[(w, h, "y1_central")], cell_of[(w, h, "y1_long")]
    out.append(f"| {hour_text(h)} | {n0(r['L'])} | {n0(r['P'])} | {n0(r['N'])} | {n0(cc['T'])} | {pct(cc['e_P'])} | {pct(cc['e_N'])} | {n0(cl['T'])} | {pct(cl['e_P'])} | {pct(cl['e_N'])} | {'yes' if cc['seen']=='1' else 'no'} |")
out.append("")

# --- ABOVE THE CAP (counts_b), both windows
for w, tag in (("main", "ABOVE_MAIN"), ("creek", "ABOVE_CREEK")):
    out.append(f"<!-- {tag} -->")
    out.append("| Yardstick and clock | Runs | Little Falls later above the cap | of them not seen before | of them with the cap holding | 5% or more above | 10% or more | 15% or more | Largest excess | at the run of (UTC) |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    cb = {(r["window"], r["set"], r["cell"]): r for r in counts_b}
    for c in CELLS:
        a = cb[(w, "all", c)]
        ns = cb[(w, "not_seen", c)]
        capped_above = sum(1 for x in cells if x["window"] == w and x["cell"] == c and x["excess_pct"] != "" and x["capped"] == "1")
        mx = "" if a["max_excess"] == "" else f"{float(a['max_excess']):.1f}%"
        tk = "" if a["max_excess_tick"] == "" else hour_text(a["max_excess_tick"][:13])
        out.append(f"| {CELL_NAME[c]} | {a['n_set']} | {a['n_above']} | {ns['n_above']} | {capped_above} | {a['n_ge5']} | {a['n_ge10']} | {a['n_ge15']} | {mx} | {tk} |")
    out.append("")

# --- CLASSES (description), main, the three lines
out.append("<!-- CLASSES -->")
out.append("| Yardstick and clock | Set | Line | Capped runs | Both within | Model badly off, card within | Card badly off, model within | Both badly off | Card badly low | Card badly high | Model badly low | Model badly high |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in counts_class:
    if r["set"] == "seen":
        continue
    out.append(f"| {CELL_NAME[r['cell']]} | {SET_NAME[r['set']]} | {r['line']}% | {r['n']} | {r['both_within']} | {r['rescued']} | {r['spoiled']} | {r['both_off']} | {r['p_low']} | {r['p_high']} | {r['n_low']} | {r['n_high']} |")
out.append("")

# --- ALL NUMBERS (counts_c), line 15, both windows
NUM_NAME = {"P": "P, the card", "N": "N, the model before the cap", "Y0": "Y0, Little Falls now", "Y1": "Y1, Little Falls now plus its rise",
            "YE": "YE, the Edwards Ferry estimate", "CEF": "CEF, the cap that reads Edwards Ferry", "C125": "C125, a cap at 125%", "F0": "F0, the larger of card and Little Falls now"}
for w, sets, tag in (("main", ("all", "not_seen"), "NUMBERS_MAIN"), ("creek", ("all",), "NUMBERS_CREEK")):
    out.append(f"<!-- {tag} -->")
    head = "| Number | Set |" + "".join(f" {CELL_NAME[c]}: within / low / high |" for c in CELLS)
    out.append(head)
    out.append("|---|---|" + "---|" * len(CELLS))
    cc_ = {(r["window"], r["set"], r["cell"], r["number"], r["line"]): r for r in counts_c}
    for num in ("P", "N", "Y0", "Y1", "YE", "CEF", "C125", "F0"):
        for s in sets:
            row = f"| {NUM_NAME[num]} | {SET_NAME[s]} (n = {cc_[(w,s,'y1_central',num,'15')]['n']}, {cc_[(w,s,'y1_long',num,'15')]['n']}, {cc_[(w,s,'y1_short',num,'15')]['n']} by clock) |"
            for c in CELLS:
                r = cc_[(w, s, c, num, "15")]
                row += f" {r['within']} / {r['low']} / {r['high']} |"
            out.append(row)
    out.append("")

# --- OUTSIDE THE PLAN: how far the yardstick came from the card toward the model (0 = at the card, 1 = at the model)
out.append("<!-- POSITION (outside the plan) -->")
out.append("| Yardstick and clock | Capped runs | Farthest the yardstick came from the card toward the model | at the run of (UTC) | seen before |")
out.append("|---|---|---|---|---|")
for c in CELLS:
    best = None
    n = 0
    for x in cells:
        if x["window"] == "main" and x["cell"] == c and x["capped"] == "1" and x["in_set"] == "1":
            n += 1
            r = runs[("main", x["hour"])]
            P, N, T = float(r["P"]), float(r["N"]), float(x["T"])
            pos = (T - P) / (N - P)
            if best is None or pos > best[0]:
                best = (pos, x["hour"], x["seen"])
    txt = f"{best[0] * 100:.0f}% of the way" if best[0] > 0 else "never above the card"
    when = hour_text(best[1]) if best[0] > 0 else ""
    seen = ("yes" if best[2] == "1" else "no") if best[0] > 0 else ""
    out.append(f"| {CELL_NAME[c]} | {n} | {txt} | {when} | {seen} |")
out.append("")

with open("report_tables.md", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out))
print("report_tables.md written,", len(out), "lines")
