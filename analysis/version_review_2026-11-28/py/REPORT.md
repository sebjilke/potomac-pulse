# Report, Python analyst

## What was run
`python3 -I py/run_all.py` from `analysis/version_review_2026-11-28/`, specification 1.1 (checksum verified before starting) with Clarification 1 (`replay_predTs` added to the fidelity names of S11; B03 compares field text as read; a fidelity row counts at most once in B03; a missing shadow S row counts once). Run twice; the eight output files were byte-identical between runs. Run time about 1.5 s per run.

## Row counts
checks 43, row_accounting 30, table1 124, table2 4, table3_learning_path 1456, table3_stretch_totals 84, table4 20, table5 7.

## Judgment calls
- T04: "gives the 14 cells in the fixed order": the union of cells has no order of its own, so T04 tests that the union equals the set of the 14 fixed cells (flag 0 if equal).
- S13: "(ts, cell) pairs that occur more than once" counted as the number of distinct pairs with more than one occurrence.
- B01: a row that is an estimate hour in one file only counts once; the `lfCap` text comparison runs over rows that are estimate hours in both files.
- B02, Table 1 capped count: `lfCap` is non-blank in every estimate hour (checked), so no rule for a blank was needed.
- S11 also counts a header-field-count error (87) once and a hourly header that differs from 1.1 once; learn/bins/fidelity names are checked for exactly one occurrence.
- Hourly timestamps: key from date and HH only (all minutes were checked to be `00`).
- E01/E02: lines are compared by file position (the grids are equal by S13).
- Check `expected`/`got` for the information rows: `got` holds the value, `expected` blank, result `I`.
- Row accounting: an internal consistency test (last `y1_*`/`y2_*` `rows_left` equals the sum of `n_y1`/`n_y2` of the day rows) stops the run if violated; it passed.

## Deviations from the specification
None known.

## Checks
All 43 rows written; results P for every row with an expectation, I for E02 and F01 to F05. No F.
