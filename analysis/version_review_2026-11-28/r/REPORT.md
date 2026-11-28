# REPORT (R analyst)

## What was run
`Rscript --vanilla r/run_all.R` from `analysis/version_review_2026-11-28/`, specification 1.1 (SHA-256 7dac3a65...b07169d verified before starting), Clarification 1 applied. Order: unit tests U01-U08, S01-S10, file reads, S11-S14, B, E, G, tables, T, F. All 43 checks written; run time about 10 s; two runs gave byte-identical output files.

## Row counts
table1 124, table2 4, table3_learning_path 1456, table3_stretch_totals 84, table4 20, table5 7, checks 43, row_accounting 30 (data rows, excluding header).

## Judgment calls
- B01: estimate-hour sets compared by XOR; the lfCap text comparison runs over rows that are estimate hours in both files (so no row is counted twice).
- B02: a row where the shown value cannot be computed counts as a violation (none occurred).
- S13: duplicate (ts, cell) pairs counted as repeat rows; bins order violations counted as rows whose ts is less than the previous row's.
- T04: the union of cells is compared with the fixed list as a set (the fixed order is the order used in the tables).
- G05: got = number of cells in the union rule.
- S11: the name `replay_predTs` is included in the fidelity name check (Clarification 1); a field count different from the header in learn, bins, hourly or fidelity stops the run (none occurred).
- Hourly lines: blank lines at the file end are dropped and each line is trimmed before splitting.
- Internal consistency stops (not in checks.csv): `rows_left` of the last step of y1_* and y2_* equals the sum of n_y1 / n_y2 over the day rows; fidelity row accounting base equals Table 4 base. Both held.

## Deviations from the specification
None known.

## Checks
43 rows: 37 P, 0 F, 6 I (E02, F01-F05). See `checks.csv`.
