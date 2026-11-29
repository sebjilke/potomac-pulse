# r/

R implementation (base R only) of ANALYSIS_SPEC.md version 1.3.

Run from the study folder `analysis/lf_rule_study_2026-11-28/`:

    Rscript --vanilla r/run_all.R

It writes the fifteen files of section 11 of the specification, `REPORT.md` and this file into `r/`. A failed stopping check writes only `checks.csv` and exits with status 1. The run takes a number of minutes (the bootstrap dominates).
