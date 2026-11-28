# py/ : Python analyst, step replay S against R

Run from `analysis/version_review_2026-11-28/`: `python3 -I py/run_all.py`

Source: `ANALYSIS_SPEC.md` version 1.1 (SHA-256 7dac3a65...5b07169d) plus Clarification 1. Python 3 standard library only.
Outputs (8 files, names as in section 10 of the specification) are written into this folder. If a stopping check fails, only `checks.csv` is written and the exit code is 1.
`REPORT.md` describes the run.
