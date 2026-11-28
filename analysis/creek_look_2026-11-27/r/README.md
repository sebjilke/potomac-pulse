# R analyst folder (creek look, specification version 1.2)

Rebuild all outputs from the raw files, from the folder `analysis/creek_look_2026-11-27/`:

    /opt/homebrew/bin/Rscript --vanilla r/run_all.R

Base R 4.5.2 only (`tools` for the checksums). Driver: `run_all.R`; it sources `lib.R` (pure functions),
`unit_tests.R` (U01 to U24) and `event.R` (Part A). It writes the 20 files of section 9.2 of the specification
into this folder, plus nothing else. If a stopping check fails, only `checks.csv` is written and the status is 1.
Outputs are written only after every check has been computed. `REPORT.md` describes the run.
