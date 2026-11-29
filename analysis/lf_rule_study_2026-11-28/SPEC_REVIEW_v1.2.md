# Review of the analysis specification, pass 2 (version 1.2)

2026-11-29. Second pass on `ANALYSIS_SPEC.md` version 1.2 (1,137 lines, SHA-256 `99baebaa348daf3d56da0c6b485a8f46da6524ec321d022bc033094c91c0a462`, checked) against version 1.1 (`ANALYSIS_SPEC_v1.1.md`, SHA-256 `577e3be37fe9fcb77bfa4082628eb0e7f6c71a26cca35107c82b4f1023470f1b`, checked) and `PLAN.md` section 24. I read every line of the diff (50 hunks). Read-only except this file. No error, share, mean or comparison of a number with a yardstick was computed; nothing sealed was opened.

## Verdict

**NOT YET, one sentence away.** All 17 findings of pass 1 are fixed, 16 as asked and one (finding 13) in the second way I offered, which is sound. Nothing changed that no finding asked for, except the consequential edits listed in the "Changes from version 1.1" block, and every total adds up (`checks.csv` 554, `readings_ef.csv` 254, `cells_ef.csv` 1,332, `paired_ef.csv` 1,008, 2,736 paired rows, 5,472 intervals). One new blocker: the place of the two new pairs `C125-P` and `F0-P` inside `paired_ef.csv` can be read two ways, so the two analysts can write the rows in different orders. Replace the sentence given under new finding 1 and the analysts may start. New findings 2 to 5 are minor and can be fixed in the same edit; none of them blocks.

## The 17 findings of pass 1

| # | Finding | Status | Where in 1.2 |
|---|---|---|---|
| 1 | BLOCKER, AC id `<step>` | Fixed as asked: `AC<nn>_<scope>_<condition>` with two examples | 10 |
| 2 | MAJOR, CEF a candidate on R4 alone | Fixed as asked: R4 text split for C125/F0 and CEF; new row `R6,CEF,candidate` (`yes`/`no`) after the label; R6 67 rows, `readings_ef.csv` 254; 13 items 9, 21, 25; unit test U43 | 8.6, 8.8, 8.9, 11, 12, 13 |
| 3 | Time of `S2` against the placement | Fixed as ruled: kept and named in 3.9 and as point 14 of section 16. The plan's ruling also says "the report states this as a limit"; that sentence is not in section 13 (new finding 2) | 3.9, 16.14 |
| 4 | Check string on a fallback hour | Fixed as asked | 9.5 |
| 5 | `pmin`, `pmax` in R | Fixed as asked | 1 |
| 6 | Period of a unit | Fixed as asked (`period` read from `units`; 5.3 says so) | 2.2, 5.3 |
| 7 | Empty G17 set | Fixed as asked | 6.8 |
| 8 | `checks.csv` after a stop | Fixed as asked | 10 |
| 9 | G04 to G08 not fixed at the hour | Fixed as asked (item 26). Note: plan section 24 says "groups 4 to 6"; the spec's "G04 to G08" is the right, wider statement | 13 |
| 10 | Plan section 10 limits in the report | Fixed as asked, including the cold exponent before 2020 | 13 |
| 11 | YE not a candidate | Fixed as asked (item 27) | 13 |
| 12 | Guesses 8 and 9 may be checked | Fixed as asked (item 23) | 13 |
| 13 | Old numbers on the new groups | Fixed differently, by my second option: cells of `C125`, `F0` on G15, G16 (all three periods) and pairs `C125-P`, `F0-P` on G15, G16 (design and test only), description, item 28 forbids ranking; the omission of the other old numbers is named in 6.5, 6.7 and point 6. Sound. Counts check: 74 x 18 = 1,332; 936 + 48 + 24 = 1,008; 1,728 + 1,008 = 2,736; x 2 = 5,472. The row order of the new pairs is ambiguous (new finding 1) | 6.5, 6.7, 11, 13, 16 |
| 14 | I07 count | Fixed as asked (`I07_g15_cef_eq_p`, my count 6 over base rows, information) | 10, 16.3 |
| 15 | X04 stopping identity | Fixed as asked (`X04_run_equals_main_low`, I06 unused, order of work step 5 now builds the run numbers first, U41 extended with three toy hours that fit the rule) | 9.6, 10, 12, 16.11 |
| 16 | Wording of HE04 | Fixed as asked | 9.5 |
| 17 | No section 14 | Fixed as asked ("section 14 is not used") | 14 |

Totals checked: checks U 43 + S 14 + B 6 + G 135 + GE 81 + AC 9 + FB 69 + RH 9 + IC 6 + BD 32 + RB 36 + CA 36 + CB 36 + CC 7 + D 5 + HE 11 + X 4 + M 9 + I 6 = 554. `readings_ef.csv`: R4 38 + R6 (3 + 60 + 4 = 67) + R7 149 = 254. No reference to `I06` is left except the two that say it is unused. No count of 5.6, 5.8 or 7 needed to move (nothing in the changes touches a set or group rule), and none moved.

U43 fits the `candidate` rule (six cases, the only `yes` is `qualifies` with `holds up where it acts`). U41's X04 cases fit 9.6 (`L = 13000.0` is outside the identity).

The new pieces otherwise leave no room to diverge: the `candidate` row is text `yes` or `no` from two labels in the same file; X04 is a plain count over base rows; I07 is a plain count over base rows (`P` is `predictedCFS`, equal to `rnd(min(u, 1.2 * L))` by B03, so whole-number equality is exact); the new cells have their periods (all three) and their place in the number list (`P, N, Y0, Y1, C125, F0, YE, CEF, ...`) stated.

## New findings

### 1. BLOCKER. 6.7: the place of `C125-P` and `F0-P` in `paired_ef.csv`.
**What is wrong.** 6.7 says the two pairs are "written after the four pairs of the group in this order", and the file order is "period, group, clock, yardstick, pair". One analyst reads "after the four pairs" inside each (clock, yardstick) block, so a block of G15 runs `CEF-P, YE-P, YE-Y0, YE-Y1, C125-P, F0-P`. The other reads "after the four pairs of the group" as after all 24 rows of G15's four pairs, then the 12 rows of the two new pairs. Both give 1,008 rows; the files differ.
**Put in its place** (6.7, replace "written after the four pairs of the group in this order:" with): "inside each (period, group, clock, yardstick) block of G15 and of G16 the pairs are in the order `CEF-P, YE-P, YE-Y0, YE-Y1, C125-P, F0-P` (pair is the innermost key, as for every group); so:". Also in 11.1, after "the pair lists of 6.5 to 6.7", add: "(pair innermost; on G15 and G16 the six pairs of 6.7 in that order)".

### 2. Minor. Section 13: the convention of `S2` is not stated as a limit, as plan section 24 rules.
Plan section 24, ruling 3: "The report states this as a limit." 3.9 and point 14 name it for the analysts, but the report's list of limits in section 13 does not have it.
**Put in its place** (13, at the end of the paragraph "The report also states the limits of plan section 10: ..."): "It also states that the time of the second Edwards Ferry stage takes the stamp of the Little Falls reading as the time of its water (3.9), as `Y1` does, so `YE` and `Y1` both aim about 22 minutes past the central yardstick moment; read at the placed time, the group G16 would hold about 13% fewer hours."

### 3. Minor. 9.6: the inputs of the identities omit the run numbers.
The first sentence of 9.6 lists "`P`, `Y0`, `YE`, `CEF`, `u`, `L` and `rho`"; X04 also needs `YE_run`, `CEF_run`.
**Put in its place:** "with `P`, `Y0`, `YE`, `CEF`, `YE_run`, `CEF_run`, `u`, `L`, `rho` and `rho_run` of the hour."

### 4. Minor. Wording left from version 1.1.
- Line 5 (Authority): "the choice written here is listed in section 16 and is confirmed (plan section 24) ("Open points for the orchestrator (version 1.1)")" reads badly. Write: "the choice written here is listed in section 16 ("Open points for the orchestrator") and is confirmed by plan section 24."
- Section 16 heading: "(version 1.1)" should be "(versions 1.1 and 1.2)".
- Section 12, first paragraph: "U32 to U41 are rules on integers, comparisons and labels" should read "U32 to U41 and U43".

### 5. Minor, in the plan, not the specification. The count of intervals.
Plan section 24, ruling 13, says "about 5,300"; the specification's exact count is 5,472. Correct the plan or leave "about"; nothing in the specification changes.

## My "could not check" items of pass 1

None blocks a go. The carried bootstrap, percentile and output rules were already run by two analysts in earlier studies and will be compared byte for byte here, with a third auditor after. The replay's use of `tempC` is the plan's ruled choice ("the temperature the app had"); a mismatch would show only as a different `k` before or after 2020, not as a divergence between analysts. The G17 counts rest on the writer's two programs and are checked again by the analysts' GE rows, which stop the run on any difference. The hard flag is carried and ruled from plan version 2.

## Pass 2, confirmation of version 1.3

2026-11-29. `ANALYSIS_SPEC.md` version 1.3 (1,146 lines, SHA-256 `da93a17c56e6f8552185d58528dc59d1e8f5d5577fb2c58aa3ceb4560d1ef757`, checked) against `ANALYSIS_SPEC_v1.2.md` (SHA-256 `99baebaa348daf3d56da0c6b485a8f46da6524ec321d022bc033094c91c0a462`, checked). I read every changed line of the diff.

**Verdict: PASS. The analysts may start from version 1.3 as it is.**

| # | Finding of pass 2 | Status |
|---|---|---|
| 1 | BLOCKER, place of `C125-P` and `F0-P` in `paired_ef.csv` | Fixed. 6.7 now says that inside each (period, group, clock, yardstick) block of G15 and G16 the pairs run `CEF-P, YE-P, YE-Y0, YE-Y1, C125-P, F0-P`, with the pair innermost. The order line gives the full sort key (period, group, clock, yardstick, pair), and 11.1 repeats "pair innermost". The sentence in 6.7 is a little clumsy ("..., inside each ... block ... ; so: 2 groups x ..."), but it allows one reading only. |
| 2 | The `S2` convention as a report limit (13) | Fixed, with the text I asked for. |
| 3 | Inputs of the identities (9.6) | Fixed: `YE_run`, `CEF_run` and `rho_run` are added. |
| 4 | Wording (Authority sentence, section 16 heading, section 12 introduction) | Fixed, all three. |
| 5 | Plan only, number of intervals | Fixed in `PLAN.md` section 24 (it now says 5,472). |

**The sort key in the other files with pairs.** `paired.csv` (6.3, unchanged since version 1.0) has the order period, group, clock, yardstick, number, with one row per number in the order of 4.3 without `P`. In `readings.csv` and `readings_ef.csv` every row is listed in a fixed order. No file with pairs is left that can be read two ways.

**Anything else changed.** Nothing else. Besides the four fixes there are only the title, the version paragraph and the new block "Changes from version 1.2". No rule, count, total or check id changed. The totals of pass 2 still stand: `checks.csv` 554, `readings_ef.csv` 254, `cells_ef.csv` 1,332, `paired_ef.csv` 1,008.

**Still open.** Nothing in the specification. Not part of this review: the plan says no analyst starts before the owner has seen the audit's changes (plan sections 0 and 13). The record says he answered on 2026-11-29 (plan section 22), but the later rulings of section 24 are technical and were not put to him.
