# Input audit: files S and R and their two replays (2026-11-28)

Independent auditor. I did not build these files and did not see the builder's report. Every number below comes from my own scripts (scratch folder `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/version_input_audit/scripts/`), not from the builder's logs. No accuracy figure for the app is computed here.

## Verdict: INPUTS FIT FOR USE

S and R differ in exactly one thing: the Point of Rocks flow column (`por_now`), in 859 cells, all between 2026-10-08 21:00 and 2026-11-13 17:00, where R holds the corrected hourly medians. Every other cell of both files is the same. The raw USGS answers, the hourly values, the switch hour and both replays reproduce exactly. Nothing has to be rebuilt. Finding 1 limits what the comparison can claim and must be stated wherever the result is reported. Findings 2 to 7 are small or are notes for the reader.

## Findings

**1. MAJOR (limits how S can be read, not a defect of the files). S is the server job's view, not necessarily the card's view, from 13 Nov 18:00 to 15 Nov 05:00.**
The server merges new readings into its stored Point of Rocks history and skips any timestamp it already has (`storePoRHistory`, `netlify/functions/scheduled-update.js` lines 464-481: `history.filter(r => !existingTimestamps.has(r.timestamp))`). So after the rewrite of 13 Nov 19:41, the job kept the old values for readings it had already stored, and only readings from 18:00 on were corrected. S holds exactly this mix, and the log agrees with it: over 13 Nov 20:00 to 15 Nov 05:00, the logged model before correction tracks S, not R (examples: 14 Nov 12:00, logged 1983, S 1947, R 2083; 14 Nov 20:00, logged 1903, S 1907, R 2058). The logged time-shifted reading jumps at 15 Nov 07:00 (2108), and S's jumps one hour earlier, at 06:00.
The browser keeps its own history (localStorage, deduplicated by 10-minute bucket, `src/data/fetch.js` `backfillPoRHistory`), filled from a 7-day USGS fetch. A device that had the page open before the rewrite behaved like the server. A device that loaded fresh after 19:41 had only corrected history, so in those hours its uncorrected base was R-like.
Size: in 36 replay hours (13 Nov 18:00 to 15 Nov 05:00), S and R use different historic readings, and R's model before correction is 4 to 26% above S's (median 8.5%). From 15 Nov 07:00 on, S's and R's model before correction are identical in every hour I checked, through 17 Nov. After that hour the two runs differ only through their learned corrections. In the 14 to 26 Nov window, that is 30 of about 312 hours (14 Nov 00:00 to 15 Nov 05:00).
To do: say "S = what the hourly job saw". Do not claim S is what every screen showed in those 36 hours.

**2. MINOR. 19 hours of 10 Nov (00:00 to 18:00) have no pre-rewrite source, so the tool carries the 9 Nov 23:00 value forward.**
I checked the sources. The archive ends at 2026-11-09T23:55Z. The first logged reading is 10 Nov 19:55 (the 21:00 run). The validation log stores no Point of Rocks input. The live `por_history` row has been overwritten. None can fill these hours. The tool's `pickAt` takes the last non-blank value at or before the lagged hour, if it is within 48 hours of the simulated hour (`FILL_WINDOW_MS`). So S's replay holds 1400 cfs (the 9 Nov 23:00 value) for simulated hours up to 10 Nov 20:00. The true old value was probably about 1,450 to 1,500 (corrected/1.30). The carried value is always an old value: no corrected value comes before the switch in S, and R has no blank cells, so neither file can take in a wrong-version value this way.
Effect inside 14 to 26 Nov: only through learning. The S prediction of 10 Nov 19:00 (input carried) was learned into cell 0-3000 steady with residual -228 cfs. The live job's prediction for that same hour had -175. The cell moved to -152.7 and stayed there until 14 Nov 18:00. Its next update in S was at 14 Nov 18:00; the effect on the cell shrinks by 0.7 at each update. My estimate is about 15 cfs (about 1% of flow) of extra correction in S's steady hours early in the window, fading after that. Direction: S shows a slightly higher number in steady hours. This is small next to the reading rule's thresholds (half, four fifths).

**3. MINOR. Nine more blank hours (11 Nov 02, 10, 18; 12 Nov 02, 10, 15, 18; 13 Nov 02, 10) and eight hours with two logged readings.**
The pattern repeats every 8 hours. In each case one run held a fresher reading (:25 to :35) and the next run held the :55 reading of the same hour, so no run ever held a reading from the hour before. The builder took the median (here the mean) of the two distinct readings. In four of the eight hours the two readings are equal. In the other four they differ by 20 cfs, so the cell is 10 cfs from each. This keeps the hour-by-reading-time rule and is defensible. Its cost: in 11 of the 71 pre-switch runs, the replay's Point of Rocks input differs from the logged one, by 10 to 60 cfs (at most 4.3%). In the other 60 runs it equals the logged value exactly. The cause is the tool's 2-hour lag: in the blank hour it carries an older reading, while the live run held a reading about 1.5 h newer. All of this falls before 14 Nov and reaches the window only through historic readings (14 to 15 Nov) and learning, so it is under 1%.

**4. MINOR. After the switch, S's Point of Rocks cells are today's hourly medians, not what the job logged.**
This follows the brief. I checked it against the log: 355 of the 356 post-switch logged readings equal today's pull at the same reading time (one exception: 18 Nov 12:00, logged 1840, pull 1860). Little Falls flow and stage, Monocacy, Goose, Broad Run and Seneca: 427 of 427 equal. Edwards Ferry: 425 of 427 equal (24 Nov 18:15 2.81 against 2.82; 28 Nov 02:15 5.49 against 5.33). Temperature: 409 of 412 equal, the rest off by 0.1. So USGS has not quietly revised the other gauges since. The replay's input is still an hourly median: it equals the logged single reading in only 121 of 354 post-switch runs (median difference 1.1%, largest 22% on the 27 Nov rise). Both runs share this, so it does not separate S from R.

**5. MINOR (documentation). `data/README.md` misstates the ratio range.**
It says the old-phase logged ratio (corrected/logged) is "1.2917 to 1.3333". It is 1.2785 to 1.3333: the 1.2917 is only the 10 Nov minimum (my check, and the builder's own `build_log.json`). The lowest value is the run of 12 Nov 15:00 (reading 13:55, 1580 against 2020). To do: correct the line.

**6. MINOR (deviation from PLAN section 2, harmless).** The plan named the earlier study's frozen corrected pulls (to about 22 Nov) as R's source. The builder used only today's pull. I compared today's pull with the earlier study's new-service pull of 22 Nov (`por_revision_and_wave_2026-11-22/data/raw/usgs/t1_por_00060`, `t2_lf_00060`, `t4_ef_00065`, `t4_por_00010`), reading by reading from 8 Oct to 22 Nov 10:00. Point of Rocks flow 13,080 of 13,080 equal, Little Falls 13,058 of 13,058, Edwards Ferry 4,361 of 4,361, temperature 12,503 of 12,503. No revision between 22 and 28 Nov, and the result does not depend on the source. That other service gives times in UTC, so this also confirms the time conversion in the daylight-saving weeks independently.

**7. NOTE for readers of the fidelity table** (see the fidelity section below).

## Check 1: the pull
- Request: `https://waterservices.usgs.gov/nwis/iv/?sites=&parameterCd=&startDT=&endDT=&format=json` only (all 18 URLs in the manifest have this form). No key. `urllib.request.Request(url)` with no header set, so only Python's default `Python-urllib/3.x` User-Agent is sent, with no contact detail. One request at a time, at least 1 s apart (the manifest's request times are 7 to 41 s apart).
- 18 raw files on disk, 18 manifest entries; SHA-256 and byte count match for all 18. Manifest SHA-256 `1ed4ba80c3225e0053ea7cbb1c36ec657d612d29bdc54161acd3c1ebc0528b4f`.
- Offsets: the first window holds readings labelled -04:00 and -05:00; the service answered from 2026-10-07T23:00Z, one hour before the start asked. Times are converted from each reading's own offset. The readings before 2026-10-08 00:00Z are dropped. Each file has one time series, and there are no duplicate times. The timing is right, by finding 6.
- Hourly values: I recomputed all 11,142 cells (1,238 hours by 9 series, values and counts) of `hourly_new_pull.csv` from the raw answers: 0 differ.

## Check 2: live USGS service (2026-11-28, same request pattern, 6 requests, 1.5 s apart)
| Gauge | Reading (UTC) | Live | Pull |
|---|---|---|---|
| Point of Rocks flow (rewritten span) | 2026-10-20 10:55, 11:00, 11:05, 11:10 | 4690, 4690, 4660, 4660 | same |
| Point of Rocks flow (rewritten span) | 2026-11-05 18:25, 18:30, 18:35, 18:40 | 1890 x4 | same |
| Little Falls flow | 2026-11-15 09:55, 10:00, 10:05, 10:10 | 1640, 1640, 1680, 1640 | same |
| Monocacy flow | 2026-10-25 05:00, 05:15, 05:30 | 197 x3 | same |
| Point of Rocks flow (after 13 Nov) | 2026-11-22 13:55, 14:00, 14:05, 14:10 | 1860, 1860, 1860, 1890 | same |
| Seneca flow | 2026-11-20 03:00, 03:05, 03:10 | 51.8 x3 | same |

22 of 22 readings are equal. The October answers again came back one hour early (asked 11:55Z, first reading 10:55Z); they were compared by UTC time.

## Check 3: file S
- (a) `hourly_S.csv` begins with the v39 file's bytes exactly (130,416 rows through 2026-11-09 23:00).
- (b) New rows: 444, one per hour from 2026-11-10 00:00 to 2026-11-28 11:00. All 3,552 cells outside Point of Rocks flow (8 columns) equal my hourly values. `por_lagged` and `travel_time_h` are blank in all 444 new rows (the tool does not read them; `loadRows`). 2026-11-28 11:00 is complete for all series.
- (c) Point of Rocks flow, new rows up to 13 Nov 17:00: 62 cells, each equal to the logged reading of that hour (or the median of the two in finding 3). Corrected/S ratio: 1.266 to 1.344 (median 1.309). Each logged reading against the pull at the same reading time: 1.2785 to 1.3333. From 13 Nov 18:00 on, every cell equals the corrected hourly median.
- Switch: the log's run of 13 Nov 19:00:59 held the 17:55 reading (1420, pull 1840). The run of 20:00:58 held 19:35 (1780, pull 1780). No run held an hour-18 reading. So the last old stamp is 17:00 and the first corrected one is 18:00, consistent with the earlier study's REPORT section 3. With the tool's 2-hour lag, simulated 19:00 uses 1420 and 20:00 uses 1820, which matches the live sequence.
- Blank cells (28): 2026-11-10 00:00 to 18:00 (19 hours); 2026-11-11 02:00, 10:00, 18:00; 2026-11-12 02:00, 10:00, 15:00, 18:00; 2026-11-13 02:00, 10:00. What the tool does with them: see findings 2 and 3.

## Check 4: R is S with one change
- 130,860 rows each, the same stamps in the same order, 12 columns each.
- 859 differing cells, all in `por_now`, first 2026-10-08 21:00, last 2026-11-13 17:00. 861 rows lie in that range; the 2 equal ones (10-08 22:00 at 1300, 10-09 04:00 at 1350) are equal because the rounding coincides. Every hour of the range has a row. All 861 R cells equal my corrected hourly medians.
- 2026-10-08 21:00 is the right first hour. The first changed reading is 21:05 (9,214 of 9,504 archive readings changed), and the 21:00 hour's median includes 21:05 to 21:55 (S 1355, R 1360). Hour 20:00 has no changed reading.

| Week from (Monday) | Cells | R/S min | median | max |
|---|---|---|---|---|
| 2026-10-05 | 75 | 1.0000 | 1.0135 | 1.0255 |
| 2026-10-12 | 168 | 1.0038 | 1.0201 | 1.0419 |
| 2026-10-19 | 168 | 1.0405 | 1.0734 | 1.1083 |
| 2026-10-26 | 168 | 1.1061 | 1.1604 | 1.2012 |
| 2026-11-02 | 168 | 1.1977 | 1.2394 | 1.2899 |
| 2026-11-09 | 86 | 1.2658 | 1.2941 | 1.3440 |
(The 28 cells that are blank in S are left out.)

## Check 5: pre-rewrite numbers
v39 `por_now` against the hourly medians of the archive (`archive_old`), 8 Oct 00:00 to 9 Nov 23:00: 792 hours, 0 differ. Pull/v39 by day (median): 8 Oct 1.000, 11 Oct 1.021, 14 Oct 1.006, 17 Oct 1.031, 20 Oct 1.051, 23 Oct 1.082, 26 Oct 1.114, 29 Oct 1.160, 1 Nov 1.192, 4 Nov 1.225, 7 Nov 1.260, 9 Nov 1.285. The ratio grows from 0 to about 29%, almost always upward (a small dip around 14 Oct). Every archive reading time from 8 Oct on is in the pull (9,504).

## Check 6: replays
- Tool `analysis/clock_build_2026-11-27/tools/replay_clock.mjs`, SHA-256 `65d012d3d4f6d202a4201d716be234115adfeb04c935dcc2f077dcdbe53a8e8c`, 867 lines. `replay_NEW/README.md` does not record the tool's hash. My evidence that this is the audited tool: my run of it on v39 reproduces `onset_correction_2026-11-25/replay_L/` exactly (shadow, learn and bins byte-identical, stdout identical, counts differs only in the command line). The repository is not a git checkout, so I could not compare it against git.
- My runs on S and R (`--arm=L --gate=new --mode=hybrid`) are byte-identical to `replay_S/` and `replay_R/` (shadow, learn, bins, stdout). counts differs only in the `--outdir` path.
- Shadow S against R: 131,431 rows each. The first 130,218 rows are identical, including every row before 8 Oct. The first difference is at predTs 2026-10-08T23:00Z (row 21:00 plus the 2-hour lag), in rawFinalCFS, predictedCFS, porQ, pct, appliedRatio, riseRatePerHr, efWeight, porEstimateCFS, errPctRaw, errPctCorr, outlierZ, rawUnc and d6. 1,212 rows differ in all.

## Check 7: fidelity table (`data/fidelity_S_vs_log.csv`)
Built correctly. I checked all 452 rows by script, not only 20. The 9 `log_*` columns equal the raw log fields, and the 15 `replay_*` columns equal the shadow S row whose predTs is the run's UTC hour floor (0 mismatches). 450 rows have a replay row; the runs of 28 Nov 12:00 and 13:00 have none.
A reader must know:
- Clock: a run at H:01 holds a Point of Rocks reading of median age 66 minutes (11 to 126). That is usually the :55 reading of hour H-2. The replay row for H holds the median of hour H-2 (Point of Rocks, temperature, Edwards Ferry and Goose) and of hour H-1 (Little Falls, Monocacy, Seneca and Broad Run). Little Falls in the log is a reading about 11 minutes old (the :50 of H-1); the replay has the median of H-1. So the joined values are near in time but not the same quantity.
- Outage: 16 and 17 Nov have 18 hours with 2 or more runs (27 extra rows). Each copy is joined to the same replay row, and 25 runs have no Point of Rocks value (`log_out` error). A median over rows counts those hours more than once unless deduplicated.
- `log_final_cfs` uses the live correction learned since May. `replay_predictedCFS` uses corrections learned since 2011. Only the model before correction (`log_raw_cfs` against `replay_rawFinalCFS`) is like for like, which is what the plan's 3% check uses.
- `log_ver` changes (v39.2, v39.6, v39.11, v39.15, v39.16); none of these changed the estimate.
- 6 replay rows have status `no_truth` but carry values.

## Check 8: what else could separate S and R, or S from the app (direction for 14 to 26 Nov)
| Item | Moves S or R? | Direction and rough size |
|---|---|---|
| Mixed old and corrected history in S, 13 Nov 18:00 to 15 Nov 05:00 (finding 1) | S only; matches the server, not a freshly loaded card | S raw 4 to 26% below R raw for 30 hours of the window; makes S look more different from R than a fresh card would |
| 19 blank hours on 10 Nov, carry-forward (finding 2) | S only, through learning | about 15 cfs (about 1%) more correction in S's steady cell early in the window, fading; S slightly higher |
| One logged reading for an hourly median, and the pairs of readings (finding 3) | S only, before 14 Nov | at most 60 cfs in 11 runs; under 1% inside the window |
| Reading age (live under an hour or so; replay lag 2 h on hourly medians) | both equally | none between S and R; affects the fidelity level only |
| After-switch inputs are hourly medians, not logged values (finding 4) | both equally | none between S and R |
| Later USGS revisions | none found (finding 6) | none |
| Learned state | follows from the Point of Rocks difference only; identical before 8 Oct 23:00 | this is the intended effect |

## Checksums (SHA-256, computed 2026-11-28)
| File | SHA-256 |
|---|---|
| rising-limb-travel-backtest/hourly_backtest_data_v39.csv | d1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f |
| clock_build_2026-11-27/tools/replay_clock.mjs | 65d012d3d4f6d202a4201d716be234115adfeb04c935dcc2f077dcdbe53a8e8c |
| data/raw/usgs/PULL_MANIFEST.json | 1ed4ba80c3225e0053ea7cbb1c36ec657d612d29bdc54161acd3c1ebc0528b4f |
| data/raw/supabase/tick_log.json | 931341e89c8603c94398896a0bb0bea38348a6ebf7c8eec3ecf310ed0955874b |
| data/readings_new_pull.csv | 234d4274ce02bf712aeeb2523bf71aba7f07a2b64b9dcd2235fc087e831c1142 |
| data/hourly_new_pull.csv | 9459940d82b5c49cb31db3c0454ab954f2567f594a51322684ed8c5b40249901 |
| data/hourly_S.csv | 24a793c5676cfbb21467dcaf31762190ace079b7c389f16fc2406dc03b86d73f |
| data/hourly_R.csv | ae1997951c031e34b22d9dc30a6957e599179d07fe18a3e2323fc4fdf2b91634 |
| data/fidelity_S_vs_log.csv | 6345c0262a365b872752d3059d5c80e6f8dda6995682e2d9b49370991362fbb1 |
| data/build_log.json | 2756de14fb825efe36d511d68d4cb5aefb18e3ff8883641d35b41531fbe6b368 |
| replay_S/shadow_L.csv | 0e79470fdb8426d67654c7a2437ed90894042874eeab11f0f56ae38570347e21 |
| replay_S/learn_L.csv | 8ef347a1cb7de1e86716c5fa83f81d551feba09358c127974979b28a75680127 |
| replay_S/bins_L.csv | 2ba9a8027303e6977f7e025207b1ee85007cbd5421455b2884034855f0e08c6c |
| replay_R/shadow_L.csv | d3489b7febf693152f155af08c5eeb66a08b0264c47bf97bb3757c3482796e72 |
| replay_R/learn_L.csv | 2940143e6e66948fabc2a1cfe470a37a802a82dea796095f1008dc5bb7b4bc57 |
| replay_R/bins_L.csv | ea1a3613808ca8f57189be7435f521289d471931eb9b406f2e0b0c2454881843 |

All of these equal the values in `replay_README.md` and `data/README.md`.
