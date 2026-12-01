# Review of the analysis specification, version 1.0

Independent review by a fresh agent (Opus) on 2026-12-01, before the analysts started. The reviewer could not write files; its text is saved here as returned, followed by the orchestrator's rulings.

---

**Verdict: READY AFTER CHANGES.** There is one blocker, and it is pure text: checks.csv does not say, for each check, what type or blank goes in each column. There are 4 major findings and the rest are minor. The core rules in sections 2 to 7 match the plan.

What I verified, without computing any result:
- **Date functions.** I tested `days_from_civil`, the epoch-millisecond formula and the reverse function on 7 dates, including several in November 2026, the 30 Nov 23:59:59.999 to 1 Dec rollover, 29 Feb 2024 and 1 Jan 2027. The epoch values matched `calendar.timegm` and the round trips were exact. `days_from_civil(2026,11,28) = 20785` in both Python and R.
- **Parsing.** All 8,400 numeric fields of the two files parse to the same `%.17g` in Python `float` and R `as.numeric`.
- **Numeric calls.** `c0` at 12,400 cfs, `lag` at 12,050 cfs, a `^2.36` power and `7.3/9.1` give the same bits in both languages.
- **File layout matches section 1.** Both files: `\n` line ends, no CR, no quotes, no BOM, final newline. The log has 86 rows of 34 fields, ticks already sorted, minutes only `00` or `01`, no duplicate hours, and all 86 expected hours present. In the readings: no empty `value`, all qualifiers `P`, steps of 5, 15 and 15 minutes with no gaps, `t_ms` agrees with `time_utc`, and every `lf_qT` and `ef_hT` falls exactly on a reading time.

## Findings

**R1 — blocker — §8.9.** The column contents are not fixed for every check, so the two files will almost surely differ. Unstated: `diff` for checks 1, 7 and 9; `b` and `result` for check 9; and the type (D or I) of `a` and `b` in checks 2 to 6 and 8. For example, `a = float(final_cfs)` in check 4 could be written as I or as D. Proposed: add a table and the sentence "Any cell not listed is blank."

| check | a | b | diff | result |
|---|---|---|---|---|
| log_rows, run_count | I | I | blank | `equal`/`different` |
| cap_bound | B | B | D | as written |
| cap_vs_lf | D | D | D | as written |
| cap_final | D | D | D | as written (all three blank on `not_capped`) |
| lf_at_qT, ef_at_hT | D | D | D | as written |
| ef_type | T | T | blank | as written |
| written_28nov | I | D | D | as written |
| falling_side | as stated per item | T for `max_first_ms`/`max_last_ms`, else blank | blank | blank |

**R2 — major — §8.9 checks 5, 6 and 8.** The plan says "at exactly `in.lf.qT`" and "at `in.ef.hT`". The spec uses `R()`, which interpolates between readings. Interpolation is right for check 8 (the written times are not tied to reading times). Proposed text for checks 5 and 6: "`b` = `v_j` of the reading with `r_j == float(lf_qT)` (resp. `ef_hT`); if there is no such reading, `result = no_reading` and `b`, `diff` are blank. No interpolation." In this data every time falls on a reading, so the change costs nothing.

**R3 — major — §8.9 checks 5 and 6.** Check 5 runs `float(lf_q)` on every row, including rows whose `out` is not `predicted` (§1.1 requires `lf_q` only on predicted rows). Check 6 does the same with `ef_h` and `ef_hT`, which are never required. An empty field crashes Python, and R silently gets `NA`. Proposed: "If `lf_q` or `lf_qT` (check 6: `ef_h` or `ef_hT`) is empty: `result = no_log_value`; `a`, `b`, `diff` blank."

**R4 — major — §9 and §8.9 checks 2 to 4.** The plan's stopping check 9.4 has been dropped. The spec turns it into reported checks ("none stops the run"), and §9 leaves it off the orchestrator's list. Proposed addition to §9: "Plan stopping check 4 is done by the orchestrator on `checks.csv`: any `cap_bound = disagree`, `cap_vs_lf = off` or `cap_final = off` stops the work (`tie_reported` does not)."

**R5 — major — §8.9 check 2 (open point 12).** "Within 0.1" tested as a plain `<=` on doubles breaks at a decimal difference of exactly 0.1. `abs(14881.1 - 14881.0) = 0.100000000000364`, which is above 0.1, so the result would be `disagree` (and, with R4, a stop) because of the last bit of a double. A gap of exactly 0.1 is realistic: `corr_unc` is logged to one decimal and `ceil_lim` as a whole number. Proposed: "`tie_reported` if `abs(rnd(10.0 * float(corr_unc)) - rnd(10.0 * float(ceil_lim))) <= 1`." `diff` is still written as the double. Checks 3 (0.05) and 4 (1.0) do not have this problem with values of the logged form.

**R6 — minor — §8 type I.** Python `"%d" % int(x)` truncates, while R `sprintf("%.0f", x)` rounds half to even (1521.5 gives `1521` in Python and `1522` in R). R also prints `-0`. §1.1 allows up to 2 decimals in any field, so `L`, `L3` or `P` could in principle be fractional. Proposed: "A value written as I must be whole (`x == floor(x)`); otherwise stop (rule 0.3). Write `-0` as `0`."

**R7 — minor — §0.6.** Python `read().split("\n")` leaves a final empty element, which has 1 field and triggers the field-count stop. Proposed: "Python: `text.split("\n")`, drop a final empty element; any other empty line is a stop."

**R8 — minor — §1.2.** The spec does not say that `value` already carries the plan's §3 parse rule (-999999, not a number, `Ice`/`Eqp` → empty; `value_raw` keeps the original). One analyst might re-apply the qualifier test. Proposed: "`value` is already empty wherever plan rule 3 applies; do not test `qualifier` or `value_raw`."

**R9 — minor — §4.1.** Two gaps:
- A log row whose hour lies in no window and no lead-in has no rule. Proposed: "A row whose hour name lies in no window or lead-in range is a stop."
- "From A to B" should be stated as the text comparison `A <= hour <= B`.

**R10 — minor — §8.8.** The `window` value of a `duplicate_hour` row in a lead-in hour is not stated. Proposed: "the window of the lead-in, as for `no_log_row`."

**R11 — minor — §8.2.** It does not say which columns are filled on every row of a run with an estimate. Proposed: "`c_h, tq_ms, tq_iso, seen, dr_ms, dr_iso` are written on every row of a run with an estimate."

**R12 — minor — §2, ISO.** "HH, MM, SS, mmm from ms" is not spelled out. Proposed: "`HH = ms // 3600000; MM = (ms % 3600000) // 60000; SS = (ms % 60000) // 1000; mmm = ms % 1000`."

**R13 — minor — §4.2 vs plan §5.** The plan writes `min(N, …)` for CEF and C125; the spec uses unrounded `u`. The bytes are identical, because `floor(x + 0.5)` is monotone, so `rnd(min(u, X)) = min(rnd(u), rnd(X)) = rnd(min(N, X))`. Proposed: add that one-line note so the departure from the plan's wording is visibly deliberate.

**R14 — minor — §6.1.** The `rising` group (the total of `rising_below` and `rising_above`) is an addition. It is harmless; keep it or drop it, but label it "added, sum of the two".

**R15 — minor — §10.** The analysts see section 10. Its open point 6 still says "Please confirm", so an analyst may treat it as an unresolved rule. Proposed: before release, turn §10 into "Readings fixed", remove "Please confirm", and remove the file names `scheduled-update.js` and `model.js` (analysts may read nothing else).

**Leaks (question 6):** none. Nothing in the spec states or hints at an expected or hoped-for result. The expected counts (86, 49, 3, 31, 3) describe coverage, not results.

**Python against R (question 3):** nothing else found.
- `%.6f` formatting, including 13-digit millisecond values with fractions, prints identically.
- `-0.000000` is handled by the spec's rule.
- Floor division of negative numbers agrees.
- `exp`, `log` and powers agree.
- No integer overflow (all doubles).
- The text sort is safe under `LC_COLLATE=C`; ticks use one fixed format anyway.
- The R sentinel split works.

## Open points (question 5)

| # | Agree? | Note |
|---|---|---|
| 1 | Yes | The clamp gives c0 ≈ 1.994 h; the plan's "held at 2.0" is the rounded prose. |
| 2 | Yes | |
| 3 | Yes | `lf_qT` is exact; `t - a·3600000` can differ in the last bit. |
| 4 | Yes | Ends included, as in the older spec 3.5 and 3.8. |
| 5 | Yes | Same as the creek look 2.4. |
| 6 | Yes | Hours T12, T13, T20; marking changes no count. The plan's seen rule (`t + c`) is the operative one. Remove "Please confirm" (R15). |
| 7 | Yes | |
| 8 | Yes | |
| 9 | Yes | |
| 10 | Yes | |
| 11 | Partly | Largest excess: earliest tick, agreed. Falling side: I would set `not_covered = 1` when `max_last_ms >= FALL_CUT_MS`. A plateau that runs past midnight means the fall starts after the cut. Minor, since both times are reported. |
| 12 | No | Fine for 0.05 and 1.0. For 0.1 compare in integer tenths (R5). |
| 13 | Yes | Remove the source-file names (R15). |
| 14 | Yes | |
| 15 | Yes | |
| 16 | Yes | |
| 17 | Yes | Truncation departs from the older spec, which rounded (`floor(x + 0.5)`); acceptable because the ISO time is display only and the plan is silent. |
| 18 | Yes | |

**Question 7 (checks of §8.9 against plan §9):**
- Checks 2 to 4 have the right content but lost their stopping role (R4), and the tie rule of check 2 can fail on the last bit of a double (R5).
- Checks 5 and 6 must look up the reading at exactly that time rather than interpolate (R2), and need a rule for empty log fields (R3).
- Check 7 matches the plan. Its expected values `cold`, `default` and `default-no-temp` come from app code the analysts cannot see.
- Check 8 (the readings written on 28 November) matches the plan.
- Check 9 (falling side) comes from plan §2, which is a valid source; it needs R1 and possibly the open point 11 change.

---

## Rulings of the orchestrator (2026-12-01), applied in `ANALYSIS_SPEC.md` version 1.1

All 15 findings are taken up. Version 1.0 is kept as `ANALYSIS_SPEC_v1.0.md`.

| Finding | Ruling | Where in version 1.1 |
|---|---|---|
| R1 (blocker) `checks.csv` cells not fixed | **Accepted.** A table fixes the type of `a`, `b` and `diff` for every check; "any cell not listed is blank" | 8.9 |
| R2 (major) "at exactly" read with interpolation | **Accepted, and widened.** Checks 5, 6 and also 8 use an exact look-up with no interpolation. The reviewer would keep interpolation for check 8; the five numbers written down on 28 November were readings at reading times, so a reading that is no longer there should read `no_reading`, not an interpolated value | 8.9 |
| R3 (major) empty log fields in checks 5 and 6 | **Accepted.** `no_log_value` | 8.9 |
| R4 (major) the plan's stopping check 4 lost its stopping role | **Accepted.** Stated as the orchestrator's check on `checks.csv`. It was also run on the pulled log before the analysis (`data/check_pull.py`: passed) | 9 |
| R5 (major) "within 0.1" can fail on the last bit of a double | **Accepted.** Compared in whole tenths | 8.9 |
| R6 whole-number printing differs between the languages for a non-whole value | **Accepted.** A value written as I must be whole, otherwise stop; `-0` is written `0` | 8 |
| R7 final empty element when splitting lines in Python | **Accepted** | 0.6 |
| R8 `value` already carries the absent rule | **Accepted** | 1.2 |
| R9 a row outside every window; "from A to B" as a text comparison | **Accepted,** both | 4.1 |
| R10 window of a duplicate row in a lead-in hour | **Accepted** | 8.8 |
| R11 columns filled on every row of `cells.csv` | **Accepted** | 8.2 |
| R12 hours, minutes, seconds from milliseconds spelled out | **Accepted** | 2 |
| R13 `min(u, ...)` against the plan's `min(N, ...)` | **Accepted.** One-line note; the whole numbers are the same | 4.2, 10 |
| R14 the `rising` group is the sum of two groups | **Accepted.** Kept and labelled | 6.1 |
| R15 section 10 read as unresolved by the analysts | **Accepted.** Section 10 is now "Readings fixed"; "please confirm" and the source file names are gone | 10 |
| Open point 11 (falling side with several equal highest readings) | **Reviewer's reading taken:** `not_covered` uses the last time of the highest reading (the careful side); the first time is still given | 8.9, 10 |
| Open point 6 (the three marked runs) | **Confirmed:** hours 2026-11-28T12, T13, T20 (plan section 7) | 10 |
