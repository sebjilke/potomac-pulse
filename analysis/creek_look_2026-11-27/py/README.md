# creek_look, Python analyst

Rebuild all outputs from the raw files, from the folder `analysis/creek_look_2026-11-27/`:

    python3 -I py/run_all.py

One driver (`py/run_all.py`), Python 3 standard library only. It follows `ANALYSIS_SPEC.md` version 1.2 and clarifications C1 and C2. It writes the 20 files of section 9.2 into `py/` (about 30 s). If a stopping check fails it writes only `checks.csv` and exits non-zero.
