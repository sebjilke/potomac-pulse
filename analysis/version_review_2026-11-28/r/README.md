# R analyst output (step replay, specification 1.1)

Run from `analysis/version_review_2026-11-28/`: `/opt/homebrew/bin/Rscript --vanilla r/run_all.R`.
Base R 4.5.2 only (`tools::sha256sum` for the hashes). One driver, `run_all.R`, writes the 8 files of section 10 into this folder.
Clarification 1 (replay_predTs read as text and covered by S11; B03 compares the text as read; each fidelity row counts at most once) is applied.
