"""Checker: independent re-derivation of the Edwards Ferry ratio results (MEMO Part 3 A and B), plus sensitivity.
Estimate(t) = LF(t-0.5) * EFi(t - u*L_est) / EFi(t - L_est), L_est = m * 273 * LF(t-0.5)^-0.394, u = upstream share (0.64).
Truth(t) = LF(t + s_true * L_true), L_true = 273 * LF(t-0.5)^-0.394 (s_true 0.36 unless given).
EFi: cold law 160 h^2.36 when the hour's water temp is known and <= 10 C (temp 0 counted as cold here; the memo's script
treats temp <= 0 as unknown -> warm law), else 126 h^2.46.
Usage: python3 -I ef_check.py <v39 csv> [m] [u] [s_true] [tempzero_as_memo(0/1)]"""
import csv, sys, math, datetime as dt, statistics as st
a = sys.argv
m = float(a[2]) if len(a) > 2 else 1.0; u = float(a[3]) if len(a) > 3 else 0.64
s_true = float(a[4]) if len(a) > 4 else 0.36; memo_t = (a[5] == "1") if len(a) > 5 else True
T0 = None; LF = {}; EF = {}; TC = {}
for r in csv.DictReader(open(a[1])):
    t = dt.datetime.strptime(r["timestamp"], "%Y-%m-%d %H:%M"); T0 = T0 or t
    k = int((t - T0).total_seconds() // 3600)
    if r["lf_discharge"]: LF[k] = float(r["lf_discharge"])
    if r["ef_stage"]: EF[k] = float(r["ef_stage"])
    if r["water_temp_c"]:
        x = float(r["water_temp_c"])
        if not (memo_t and x <= 0): TC[k] = x
def val(S, x):
    i = math.floor(x); f = x - i
    if i not in S: return None
    if f == 0: return S[i]
    if i + 1 not in S: return None
    return S[i] * (1 - f) + S[i + 1] * f
def efi(k, x):
    h = val(EF, x)
    if h is None: return None
    tc = TC.get(k)
    return 160 * h ** 2.36 if (tc is not None and tc <= 10) else 126 * h ** 2.46
rows = []; dropped = []
for k in sorted(LF):
    rd = val(LF, k - 0.5)
    if rd is None: continue
    Lt = 273 * max(rd, 1000) ** -0.394; tr = val(LF, k + s_true * Lt)
    if tr is None: continue
    p6 = val(LF, k - 6.5); rising = p6 is not None and rd > 1.10 * p6
    Le = m * Lt; eg = efi(k, k - u * Le); el = efi(k, k - Le)
    if eg is None or el is None: dropped.append((rising, abs(rd / tr - 1), tr > 1.2 * rd)); continue
    ratio = eg / el
    rows.append(dict(rising=rising, falling=(p6 is not None and rd < 0.95 * p6), tr=tr, rd=rd, ratio=ratio))
def summ(sel, lab):
    e1 = [abs(r["rd"] / r["tr"] - 1) for r in sel]; e2 = [abs(r["rd"] * r["ratio"] / r["tr"] - 1) for r in sel]
    if not e1: return
    s1 = sorted(e1); s2 = sorted(e2)
    print(f"  {lab} n={len(sel)}: LF-now median {100*st.median(e1):.2f}% mean {100*st.mean(e1):.2f}% p90 {100*s1[int(.9*len(s1))]:.1f}% | EF-ratio median {100*st.median(e2):.2f}% mean {100*st.mean(e2):.2f}% p90 {100*s2[int(.9*len(s2))]:.1f}% | ratio closer on {100*sum(x<y for x,y in zip(e2,e1))/len(e1):.0f}%")
    sb1 = [r["rd"] / r["tr"] - 1 for r in sel]; sb2 = [r["rd"] * r["ratio"] / r["tr"] - 1 for r in sel]
    print(f"     signed mean: LF-now {100*st.mean(sb1):+.2f}%, EF-ratio {100*st.mean(sb2):+.2f}%")
print(f"m={m} u={u} s_true={s_true}: kept {len(rows)}, dropped for EF {len(dropped)} (rising among dropped {sum(d[0] for d in dropped)})")
summ([r for r in rows if r["rising"]], "LF rising")
summ([r for r in rows if not r["rising"]], "not rising")
summ([r for r in rows if r["falling"]], "LF falling (<0.95 x 6h before)")
summ(rows, "all")
n = len(rows); cap_above = sum(r["tr"] > 1.2 * r["rd"] for r in rows)
c3 = [1.2 * r["rd"] * max(1, r["ratio"]) for r in rows]
c3_above = sum(r["tr"] > c for r, c in zip(rows, c3)); loose = [(r, c) for r, c in zip(rows, c3) if c > 1.2 * r["rd"] * 1.0001]
lt = sum(r["tr"] > 1.2 * r["rd"] for r, c in loose)
print(f"  cap: truth above {cap_above} ({100*cap_above/n:.2f}%); C3: truth above {c3_above} ({100*c3_above/n:.2f}%); C3 looser on {len(loose)} ({100*len(loose)/n:.1f}%), truth above 1.2xLF on {lt} of those ({100*lt/max(1,len(loose)):.1f}%)")
if dropped:
    dr = [d for d in dropped if d[0]]
    print(f"  dropped hours: premise fails on {100*sum(d[2] for d in dropped)/len(dropped):.2f}% (kept: {100*cap_above/n:.2f}%); LF-now median miss on dropped rising {100*st.median([d[1] for d in dr]) if dr else float('nan'):.1f}% (n={len(dr)})")
