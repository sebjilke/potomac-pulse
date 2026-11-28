# REPORT (R analyst)

Specification: `ANALYSIS_SPEC.md` version 1.2 (SHA-256 4f496365bccea595f7c954042af37089e2c61bd6cda5539c091d71392dfa8fbc, verified before the start).
Clarifications applied as sent by the orchestrator: C1 (row order of `listing_rows.csv`: kind, clock, scenario, period, ascending `predTs`), C2 (`U24` toy case `Tc(i) = 110.0` against `Tc(Row(6)) = 100.0` is NOT falls rising, because `1.10 * 100.0` is `110.00000000000001`), C3 (the two creek toy cases of `U24` test the comparison `DR(xDR) >= 0.05 * T_LF` alone; the group function keeps all three conditions).

## What was run
`Rscript --vanilla r/run_all.R` from `analysis/creek_look_2026-11-27/`, R 4.5.2, arm64 macOS, base R only. Run time about 16 s per run. Two full runs gave byte-identical files (all 20 compared with `cmp`). Unit tests, then file checks, then reading, then Part A, then Part B, then the checks that need tables, then writing. `checks.csv` has 100 rows: 83 `P`, 17 `I`, 0 `F`.

## Row counts
A1_event_rows 232; A1_deadshape_rows 232; A2_volume_share 18; A3_per_sqmi 4; A4_peaks 10; A5_refuted 15; groups 16; floor_check 126; listing_rows 214; B1_share 126; B2_errors 756; B2_envelope 252; B2_intervals 168; B3_transition 324; B4_level 54; B5_rises 774; B5_summary 18; reading_rule 40; checks 100; row_accounting 317. Counts are data rows without the header.

## Judgment calls
- `shadow` is read with `read.csv` using a positional `colClasses` vector of header length (the seven needed columns "character", all others "NULL") and `check.names = FALSE`, instead of a named vector, to be safe against duplicate header names. The S13 header test runs before the read, because the read needs the columns.
- `options(warn = 2)`: any R warning (for example from `as.numeric`) stops the run. None occurred.
- Rows of B2 for an empty set write `n` 0, `n_capped` 0 and blanks for the other values. B1 and B4 likewise write counts 0 and blanks.
- Group masks (3.2) are intersected with the base set. `Tc(i)` and `Tc(Row(6))` use all estimate hours including burn-in; `Row(k)` is looked up by key through one function (equal to position because S12 holds).
- S22 columns are the field count of the `boot` header; S23 fields are the common field count of the data rows (text `ragged` if they differ). S26: a reading violates if its time is not strictly later than, or more than 3,600,000 ms after, the previous reading of the same (site, parameter).
- B05 also compares the step 2 value of the placebo scopes (`p1_*`, `p2_*`) with `real_central_floor`.
- In A2 a grid point is used only if the Little Falls value at the point and both creek values (the second one not for `floor`) are present; `V_LF` is summed over the used points.
- Listing rows of kind `impossible` carry `e_lf` of `shown`; `e_falls` and `lf_also_below` are blank. Rows of kind `within_breaks_floor` have a blank `lf_also_below` when `m24` is missing.
- M01 and M02 take, for each of the nine real main cases, the set hours (group `all`), and for `shown` and `precap` the errors `e_lf` and `e_falls`; M01 counts `0 < abs(abs(e) - 15.0) < 1e-9`. M06 uses all 232 rows of A1 (the app clock rows included).
- B11 is evaluated on the written tables (`reading_rule.csv` rows `case_main` against `B3_transition.csv`).
- Sums use `sum()` on plain double vectors in file order (arm64). Files are written with `writeBin` so that line ends are `\n` and the last line ends in a newline.
- The unit tests were brought in line with C2 and C3 as above; no other test was changed.

## Deviations from the specification
None known, apart from the application of C1, C2 and C3 (the specification file itself is unchanged).

## Checks
All stopping checks passed (U01 to U24, S01 to S28, E01, E02, E05 to E08, G01 to G14, B01 to B11). Information rows: E03 1; E04 31.013814; E09 1640.000000; B12 0:0; I01 99:257; I02 509:578; I03 0; I04 0:4; M01 0; M02 68; M03 0; M04 36; M05 0; M06 0; M07 13; M08 0; M09 0. The full list is in `checks.csv`.
