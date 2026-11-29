# py/ (Python analyst)

Rebuilds the fifteen output files of section 11 of `ANALYSIS_SPEC.md` (version 1.3) from the raw input files of section 2.1.

Run from the study folder, standard library only, no network:

    python3 -I py/run_all.py

`py/run_all.py` is a single file. It runs the unit tests (section 12), the file, boot and stopping checks (sections 9 and 10), builds all tables, runs the month-block bootstrap with all 10,000 draws, and writes into this folder: `row_accounting.csv`, `groups.csv`, `cells.csv`, `years.csv`, `paired.csv`, `bands.csv`, `readings.csv`, `groups_ef.csv`, `cells_ef.csv`, `years_ef.csv`, `paired_ef.csv`, `bands_ef.csv`, `cap_failed.csv`, `readings_ef.csv`, `checks.csv`, and `REPORT.md`.

If a stopping check fails only `checks.csv` is written and the run exits with status 1. A complete run takes a few minutes (the bootstrap dominates). Progress goes to stderr.
