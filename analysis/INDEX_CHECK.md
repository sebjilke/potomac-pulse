# Check of `analysis/INDEX.md`

Part 1 is the report of a fresh checker (2026-12-10), saved unchanged from the session record. It checked the first version of the index, before the entry for the check sweep existed. Part 2 is what was changed after it.

## Part 1: the checker's report

PASS AFTER CORRECTIONS

The 26 sampled entries agree with their sources on most points. Every quoted phrase I tested appears word for word in a source document. There are no em-dashes and no keys or email addresses. Before publishing, though: two Status values are wrong (both "unknown" rows can be answered), several statements are stale against TODO of 2026-12-10, the introduction promises a file that does not exist, and the appendix's "named nowhere" label is wrong for 11 files.

## Findings

**F1. Introduction, line 16 (overclaim)**
- Old: `- A fresh checker compared a sample of entries with their sources; its report and what was changed are in `analysis/INDEX_CHECK.md`.`
- Source: `analysis/INDEX_CHECK.md` does not exist. `python3 -I analysis/check_index.py` reports "named in INDEX.md but not on disk: analysis/INDEX_CHECK.md".
- Fix: write that file before publishing. Otherwise replace the line with: `- A fresh checker compared a sample of entries with their sources before publication.`

**F2. Introduction, line 11 (the check fails today)**
- Old: `run `python3 -I analysis/check_index.py` after adding a study. It fails when a top-level entry of this folder is not named here or a path named here does not exist.`
- Source: the script exits 1 today with two problems: F1, and "not named in INDEX.md: analysis/check_sweep_2026-12-10".
- Fix: no text change. Give `check_sweep_2026-12-10` an entry (or exclude it in the script) and fix F1, so the check passes when the file is published.

**F3. "Forecast archive: raise the request time limit to 5 seconds", Data and code (not for a public repository)**
- Old: `- **Data and code:** none named in analysis/ (audit scratch is in the session scratchpad, outside the repo)`
- Problem: this refers to the assistant's private working area.
- New: `- **Data and code:** none named in analysis/ (the auditors' working files were not kept in the repository)`

**F4. "USGS service move, Step 2", Status (table line 44 and entry line 325) and Not established (minor wording)**
- Old: `shipped v39.12 and v39.13 (D5 open: live verification pending as of my TODO read; A1f closed)`
- New: `shipped v39.12 and v39.13 (D5 open: not verified live; A1f closed)`
- Old: `- **Not established:** whether D5 was later closed (TODO line 285 still says open)`
- New: `- **Not established:** nothing further; TODO D5 is still "open (unverified gap)" on 2026-12-10.`
- The source agrees: TODO D5 has status "open (unverified gap)". The problem is only the first-person wording and the line number, which will go stale.

**F5. "Opening the sealed rise of 28 to 29 November", Data and code (wrong fact)**
- Old: `py/ and r/ with 10 identical output csv each (9 files identical byte for byte per TODO)`
- Source: `py/` and `r/` each hold 9 csv plus run_all.py or run_all.R. `RESULTS_AUDIT.md:17` says "`r/` is byte-identical to `py/` (cmp on all 9 csv files)". That is the audit, not TODO.
- New: `py/ and r/ with 9 output csv each, identical byte for byte (RESULTS_AUDIT.md), plus run_all.py and run_all.R`
- Old: `No folder is marked as reserved.`
- New: `data/raw/ and data/raw_dryrun/ hold the raw pulls (not opened).`

**F6. "How the 120% cap works, and what it did in October", Data and code and Not established (wrong path)**
- Old: `- **Data and code:** run/cf.cjs, run/cf2.cjs, out/, in/, live_gf.json, analysis/pulse-audit-2026-10/REPLAY_NOTES.md`
- Source: the document's line 3 says "Scratch files: this folder. Scripts: run/cf.cjs, run/cf2.cjs." A `find` over the whole repository finds no cf.cjs, cf2.cjs or live_gf.json. `analysis/pulse-audit-2026-10/` holds only ALL_RESULTS.json, CRITIC.txt, PLAN.md, PLAN_AUDIT.txt, REPLAY_NOTES.md, REPLAY_REPORT.txt, REPORT.md and two tar.gz files.
- New: `- **Data and code:** none kept as files: the scripts run/cf.cjs and run/cf2.cjs, the folders out/ and in/ and live_gf.json named in the document are not in the repository. The replay it draws on is analysis/pulse-audit-2026-10/REPLAY_NOTES.md.`
- Old: `- **Not established:** the scratch folders (run/, out/, in/) were not located; they are probably inside analysis/pulse-audit-2026-10/ but I did not check`
- New: `- **Not established:** whether the scratch files are inside the two tar.gz archives of analysis/pulse-audit-2026-10/ (not opened); they are not on disk as files.`

**F7. "Decision brief for audit items A5 to A8", Status (table line 59 and entry line 493) and Not established (wrong status)**
- Old: `superseded by the per-item outcomes: A5 open (logging v39.6, backtest pending), A6 gate failed, A7 gate failed, A8 open (logging v39.6, backtest pending)`
- Source: TODO A5 says "**Parked to spring 2027 (owner, 2026-12-10):**". TODO A8 says "**Decided 2026-12-10 (owner): the "90% CI" row comes off the inputs panel in the clean-up release (C14). The rebuild from live data is parked to spring 2027**".
- New: `superseded by the per-item outcomes: A5 logging v39.6, backtest parked to spring 2027; A6 gate failed; A7 gate failed; A8 logging v39.6, "90% CI" row to come off (C14), rebuild parked to spring 2027 (owner, 2026-12-10)`
- Old: `- **Not established:** whether the owner ever chose the A8 label change; I did not trace it`
- Source: `truth-and-confidence-logging-plan-2026-11-10.md:4` says "Decisions: A5 option C and A8 "keep label, log it"".
- New: `- **Not established:** nothing beyond TODO A5 and A8. The brief's advice to drop the label was not taken: the owner chose "keep label, log it" (analysis/truth-and-confidence-logging-plan-2026-11-10.md).`

**F8. "Travel-time relation refit plan (Wave-3 Tier-0)", Outcome (wrong fact)**
- Old: `CLAUDE.md and TODO.md repeat this.`
- Source: CLAUDE.md has no mention of the refit or of "low-leverage". TODO.md:382 says "travel-time refit closed low-leverage".
- New: `TODO.md repeats this ("travel-time refit closed low-leverage").`

**F9. "Widen the flow-state lookback from 2h to 6h", Data and code (wrong fact)**
- Old: `- **Data and code:** hourly_backtest_data.csv (scripts in /tmp, not in repo)`
- Source: `flow_state_window_diagnostic.md:133` says "Diagnostic scripts saved at `analysis/flow_state_window_diagnostic_live.js` and `analysis/flow_state_window_diagnostic_backtest.js`". Both files exist.
- New: `- **Data and code:** hourly_backtest_data.csv, analysis/flow_state_window_diagnostic_live.js, analysis/flow_state_window_diagnostic_backtest.js (first run from /tmp, then saved here)`

**F10. "Ceiling and decay grid search on 117k hourly rows: keep settings", Outcome and Not established (misleading)**
- Old: `No later change found; the grid search itself is logged under v28.0 in CHANGELOG.`
- Source: CHANGELOG v28.0 logs the original search: "Grid search: 25 configs on daily (5,208 pairs) + hourly (42,837 pairs...)". That is not this re-run on 117,704 rows.
- New: `No later change found. CHANGELOG v28.0 logs the original grid search that set these values (25 configs on 42,837 hourly pairs); this re-run on 117,704 rows has no CHANGELOG entry of its own.`
- Old: `- **Not established:** The audit's version label (v29.0 weights) vs CHANGELOG (v28.0 grid search) was not reconciled. Nothing in TODO.md or CLAUDE.md mentions this audit by name.`
- New: `- **Not established:** Nothing in TODO.md or CLAUDE.md mentions this audit by name. (The ceiling and decay date from v28.0; v29.0 was released the same day, 2026-02-19.)`

**F11. "Data verification: duplicate rows and weight provenance", Status (table line 102 and entry line 842), Outcome and Not established (wrong status, wrong fact)**
- Old Status: `unknown`
- Source: CHANGELOG line 100 reads "| v24.16 | 2026-02-18 | Data verification: Deduplicated primary dataset (10,434→5,220 obs). Recalibrated EF model (126×EF^2.46), cold-water model (160×EF^2.36), and flow weights (10-50%)."
- New Status: `shipped v24.16`
- Table line 102: replace `| 2026-02-18 | [Data verification: duplicate rows and weight provenance](#data-verification-duplicate-rows-and-weight-provenance) | unknown |` with `| 2026-02-18 | [Data verification: duplicate rows and weight provenance](#data-verification-duplicate-rows-and-weight-provenance) | shipped v24.16 |`
- Old Outcome sentence: `The follow-up audit already uses 126×EF^2.46, but I found no record of which version adopted it.`
- New: `CHANGELOG v24.16 (2026-02-18) records the fix: the primary dataset deduplicated (10,434 to 5,220 rows), the Edwards Ferry model recalibrated to 126×EF^2.46, the cold-water model to 160×EF^2.36, and the flow weights set to 10 to 50%.`
- Old: `- **Not established:** Whether every listed correction was applied, and in which release. TODO.md, CLAUDE.md and CHANGELOG hold no entry for this report.`
- New: `- **Not established:** Whether every other correction listed in the report was applied. TODO.md and CLAUDE.md hold no entry for this report.`

**F12. "Science review of the whole model (53 claims)", Status (table line 90 and entry line 766) and Outcome (wrong status, incomplete)**
- Source: CHANGELOG v35.6 is "Reliability & data-integrity hardening from a re-verified multi-agent science review". CHANGELOG v36.0 is "Closed the learning loop (C1) — MAJOR", which is the review's headline finding. CLAUDE.md lists "Empirical 90% CI (v36.1, C2)", and v36.4 is C8 and C16.
- Table line 90: replace `| 2026-06-10 | [Science review of the whole model (53 claims)](#science-review-of-the-whole-model-53-claims) | unknown |` with `| 2026-06-10 | [Science review of the whole model (53 claims)](#science-review-of-the-whole-model-53-claims) | addressed piecemeal (v35.6 to v37.0; C32 closed 2026-08-28); no single closing record |`
- Entry line 766: the same status text, without the table cells.
- Old Outcome sentence: `Fixes were done piecemeal: v36.2 and v36.3 closed documentation claims, v37.0 was C45, and C32 closed via the 2026-08-28 scoping document.`
- New: `Fixes were done piecemeal: v35.6 (reliability and data-integrity hardening from this review), v36.0 (closed the learning loop, C1, the headline finding), v36.1 (C2, the band), v36.2 and v36.3 (documentation claims), v36.4 (C8, C16), v37.0 (C45), and C32 closed via the 2026-08-28 scoping document.`

**F13. "Version 38 gate: Edwards Ferry divergence estimator", Not established (minor wording)**
- Old: `The verdict notes that the census of events was reproduced only in part (4 of 7 windows).`
- Source: `v38_gate_verdict_2026-07-20.md:20` says "4/7 frozen flagged days reproduce exactly".
- New: `The verdict notes that the census of events was reproduced only in part: 4 of 7 frozen flagged days reproduce exactly.`

**F14. Appendix, "named nowhere" (wrong fact)**
- The appendix says the search covered "the documents of this folder". It evidently searched only top-level documents.
- 11 of the 110 rows marked "named nowhere" are named in documents in subfolders:
  - backtest_comprehensive_combined.csv and backtest_delta_cap.py: cap_study_2026-11-26/PLAN_v1.md and PLAN_AUDIT.md
  - backtest_delta_cap_R.R, backtest_delta_cap_results.csv, lf_floor_horserace.py, lf_floor_horserace_R.csv, lf_floor_horserace_python.csv and verify_backtest_delta_cap.py: lf_rule_study_2026-11-28/FACTS.md
  - snapshot-2026-11-10-gf.json: pulse-audit-2026-10/PLAN.md and version_review_2026-11-28/PART3_AUDIT.md
  - snapshot-2026-11-10-validation-failures.json: pulse-audit-2026-10/PLAN.md
  - validate_ef_lag_python.py: clock_study_2026-11-27/FACTS.md
- Fix: rerun the search over subfolder documents too. Or change `Made by a search for each file name in the documents of this folder,` to `Made by a search for each file name in the top-level documents of this folder (not its subfolders),`.

**F15. Outside the sample: "Does a fresher Point of Rocks reading improve the estimate? (job timing)", Status (table line 42 and entry line 302) (stale status)**
- Old: `closed 2026-11-19. TODO D19; D21 (band re-derivation) open.`
- Source: TODO D21 says "parked to spring 2027 with A8 (owner, 2026-12-10)".
- New: `closed 2026-11-19. TODO D19; D21 (band re-derivation) parked to spring 2027 with A8 (owner, 2026-12-10).`

**F16. Outside the sample: "Can water measured upstream improve the 48 h forecast? (Stage 1)", Status (table line 39 and entry line 266) and Not established (wrong status)**
- Old: `done for Stage 1; Stage 2 not recommended now; the forecast archive (separate plan) awaits the owner. TODO D26.`
- Source: TODO A3f says "Part A built in v39.15". CHANGELOG v39.15 is "Forecast archive". TODO's own D26 status cell is stale.
- New: `done for Stage 1; Stage 2 not recommended now; the forecast archive (separate plan) was built as v39.15 (TODO A3f). TODO D26.`
- Old: `- **Not established:** Whether the forecast archive was built and the later same-hours comparison done; TODO text I read says "awaiting the owner" and the comparison is "not before about 2026-12-22".`
- New: `- **Not established:** Whether the later same-hours comparison was done; it is "not before about 2026-12-22". TODO D26's status cell still says "archive awaiting the owner", although A3f and CHANGELOG record the archive as built in v39.15.`

**F17. Outside the sample: "Corrected-residual 90% confidence band (v36.1)", Outcome (stale)**
- Old: `TODO.md later flags the band as derived under conditions production never met (D21), so it is open to re-derivation.`
- New: `TODO.md later flags the band as derived under conditions production never met (D21); its re-derivation is parked to spring 2027 with A8 (owner, 2026-12-10), and the "90% CI" row is to come off the inputs panel (A8, C14).`

**F18. "EF divergence advisory", Not established (minor wording, unclear reference)**
- Old: `The "later evidence" on whether the advisory helped was not checked.`
- New: `Whether the advisory helped in later events was not checked.`

**Note.** Many entries keep the readers' first person ("I did not ...", "documents I read"). Line 15 explains this, so it is not wrong, but it reads oddly in a public overview. The same goes for "the orchestrator", which is used in the source documents too. Change only if the owner wants it.

## Tally

| Item | Entries | Fields checked | Agreed | Did not agree |
|---|---|---|---|---|
| Sample (rows 1, 4, ..., 67, plus 2 "unknown" rows, both already in the sample) | 23 | 92 (Outcome with quotes, numbers, Status, Read first) | 85 | 7 (F7 status, F8, F10, F11 status and outcome, F12 status and outcome) |
| Merges (A7, A6, v38 gate; A6 is also in the sample) | 3 | 15 (plus Other documents) | 14 | 1 (F13, minor) |
| Other fields read in the sample (Data and code, Not established, Asked) | 26 | about 40 | 33 | 7 (F5, F6, F7, F9, F10, F11, F18) |
| Outside the sample, found on the way | 3 | 3 | 0 | 3 (F15, F16, F17) |
| Introduction and wording | 1 | 6 claims | 3 | 3 (F1, F2, F3; F4 is minor) |
| Appendix, 10 rows (5 "named nowhere") | 10 | 10 | 8 | 2 (lf_floor_horserace.py, backtest_delta_cap_results.csv; F14) |

Checks with no problem:
- Every quoted phrase tested was found word for word, some only across a line wrap (for example "study the wave, and do the same for the USGS correction" in por_revision PLAN.md).
- Every "Read first" path in the sample exists and is the verdict or final document. The one exception is the travel-time refit, which has no verdict document: its outcome is only in CHANGELOG v36.2, as the entry says.
- The three merges hold. The four plan and review files of the v38 gate exist, and all are titled "EF Divergence Gate — v38.0" (v1 pre-audit, v2 frozen for review, the v2 external review, v3 "ACTIVE SPEC").
- "Overview doc only" is in TODO C13.
- `git status` shows only untracked new files and no move or rename, so "No file was moved or renamed" holds.
- No em-dash in INDEX.md. No email address, key or owner's private detail.

## Coverage (point 3)

- Every top-level markdown file in analysis/ except INDEX.md is named in at least one entry, not only in the appendix.
- All 19 subfolders are named in an entry.
- `check_sweep_2026-12-10` is not covered. It was excluded from the check, but it makes check_index.py fail (F2).

## Could not check

- Whether the cap-map scratch files are inside `analysis/pulse-audit-2026-10/audit_*.tar.gz`: the archives were not opened, per the rules.
- The file counts in the "Data and code" lines of large folders (por_revision, A7, A6, replay_lag): spot counts only (the sealed rise count was wrong, F5); the rest not recounted.
- Entries outside the sample were read only where a TODO status I had already pulled contradicted them (F15 to F17). Other stale statuses may exist outside the sample.
- The onset report's own section 12 says the log check must run "before about 2026-05-20". TODO says 2027-05-20, and the index follows TODO. The report has a typo; the index is right.

## Part 2: what was changed after the check (2026-12-10)

All 18 findings were taken up. The index was built again from the readers' entries with these corrections; the at-a-glance table and the entries come from the same fields, so both changed together.

| Finding | Ruling | What changed |
|---|---|---|
| F1 | accepted | This file is the one that was missing. |
| F2 | accepted | The check sweep has its own entry, and `python3 -I analysis/check_index.py` passes. |
| F3 | accepted | The sentence about the working area is replaced as proposed. |
| F4 | accepted, with a newer status | The check sweep of the same day closed TODO D5, so the status now reads "TODO D5 closed 2026-12-10 after the check sweep". |
| F5, F6 | accepted | The two "Data and code" texts are corrected as proposed. |
| F7 | accepted | Status and "Not established" of the decision brief are replaced as proposed. |
| F8, F9, F10 | accepted | Corrected as proposed. |
| F11, F12 | accepted | Both "unknown" statuses are replaced, with the outcome sentences as proposed. |
| F13 | accepted | Wording as proposed. |
| F14 | accepted, the wider search | The appendix now searches the documents of the subfolders too (not the raw data folders and not the saved answers of the check sweep). |
| F15, F16, F17 | accepted | The three stale statuses are corrected as proposed. |
| F18 | accepted | Wording as proposed. |
| Note on the first person | left as it is | The entries keep the readers' own wording; the introduction says so. |

**Added after the check and not seen by the checker.**
- The entry "Read-only check sweep of the rows marked a check is still missing" (written by the orchestrator from the sweep's report).
- Four statuses that changed on the same day through the check sweep or the owner's decisions: "Audit logging for the hourly job" (TODO A3 closed), "Forecast archive: raise the request time limit" (A3s closed), "Post-mortem of the October 2026 flood" (A5 and A8 parked to spring 2027), "Customer-experience review" (F3 goes into the clean-up release).
- In the appendix the cell text "named nowhere" became "in no document", because the column is about documents; `check_index.py` is left out of the appendix (the introduction describes it).

**Limits that remain.** The checker read 26 of 68 entries against their sources. Statuses outside that sample were corrected only where a TODO row read on the way contradicted them. The file counts in the "Data and code" lines of the large folders were not recounted.
