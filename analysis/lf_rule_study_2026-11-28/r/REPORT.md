# Report of the R analyst

## What was run

`Rscript --vanilla r/run_all.R`, run from the study folder, reads the eight input files of section 2.1 of ANALYSIS_SPEC.md (version 1.3), runs the unit tests and the stopping checks, builds the fifteen output files of section 11 in `r/`. Base R only. All 10,000 bootstrap draws are used. No opinion on any number is stated here.

## Row counts

- row_accounting.csv: 69
- groups.csv: 135
- cells.csv: 2772
- years.csv: 13860
- paired.csv: 1728
- bands.csv: 96
- readings.csv: 296
- groups_ef.csv: 207
- cells_ef.csv: 1332
- years_ef.csv: 4680
- paired_ef.csv: 1008
- bands_ef.csv: 36
- cap_failed.csv: 18
- readings_ef.csv: 254
- checks.csv: 554

## Judgment calls

- A failing family of checks is written in full, then the run stops (the specification says a failing check stops the run; rows of the family are all computed first).
- The estimate hours of NEW (check B02) are the hours whose `predictedCFS` is non-blank (the other NEW columns are not read, section 2.2).
- R4 rows: for each cell (yardstick, period, clock) the three rows `cond_a`, `cond_b`, `cell` are written together, cells in the order of 8.4.
- `got` of the `S10_fields` check counts malformed field lines plus any difference between the line count of `count.fields` and the row count of the read.
- The first two lines of `boot` are read before the sha check S07 only for unit test U23 (order of work puts the unit tests first).
- In check B05 the number of hours lying in two limbs counts the hours (keys) covered by two or more limbs.
- R `sum()` is used for every sum (arm64 macOS, plain double accumulation, section 3.2).
- Integers are written with `sprintf("%.0f", x)`, which gives the same text as `%d` for whole numbers.

## Deviations from the specification

- None.

## Checks

- rows: 554; pass: 539; fail: 0; information: 15
- M01_u_round_near: 0
- M02_cap_near: 0
- M03_band_edge_near: 0
- M04_lfrise_margin: 24
- M05_ye_round_near: 0
- M06_cef_round_near: 0
- M07_rho_edge_near: 0
- M08_cap_ef_near_u: 0
- M09_yardstick_cap_near: 0
- I01_old_readings_total: 871:713
- I02_ef_stage_range: 127773:11:105
- I03_tempC_known: 48288:15114:1109
- I04_fallback_base: 600:2262
- I05_fallback_reasons: 2713:149:0:2141:2537
- I07_g15_cef_eq_p: 6

