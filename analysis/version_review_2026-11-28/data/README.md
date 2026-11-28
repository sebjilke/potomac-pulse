# data/ (version review inputs, built 2026-11-28)

Everything here was built by the scripts in `../tools/` (standard library Python, `python3 -I`). Sources are named per file. No statistic of the app's accuracy is computed anywhere in this folder.

## Files
| File | Source | Script | SHA-256 | Rows |
|---|---|---|---|---|
| raw/usgs/*.json (18 files) | public USGS service https://waterservices.usgs.gov/nwis/iv/ pulled 2026-11-28, requests from about 13:28 to 13:34 UTC | tools/02_pull_usgs.py | see raw/usgs/PULL_MANIFEST.json (one SHA-256 per file) | 9 series x 2 windows |
| raw/usgs/PULL_MANIFEST.json | the script's own record: URL, request time, status, bytes, SHA-256 of each answer | tools/02_pull_usgs.py | 1ed4ba80c3225e0053ea7cbb1c36ec657d612d29bdc54161acd3c1ebc0528b4f | 18 entries |
| data/readings_new_pull.csv | every reading of the 18 answers, each time converted to UTC from the reading's own offset | tools/03_build_inputs.py | 234d4274ce02bf712aeeb2523bf71aba7f07a2b64b9dcd2235fc087e831c1142 | 103279 |
| data/hourly_new_pull.csv | median of all readings in the hour that starts at the stamp (UTC), with counts | tools/03_build_inputs.py | 9459940d82b5c49cb31db3c0454ab954f2567f594a51322684ed8c5b40249901 | 1238 |
| data/hourly_S.csv | v39 file byte for byte to 2026-11-09 23:00, then new rows | tools/03_build_inputs.py | 24a793c5676cfbb21467dcaf31762190ace079b7c389f16fc2406dc03b86d73f | 130860 |
| data/hourly_R.csv | as S with Point of Rocks flow corrected from 2026-10-08 21:00 to 2026-11-13 17:00 | tools/03_build_inputs.py | ae1997951c031e34b22d9dc30a6957e599179d07fe18a3e2323fc4fdf2b91634 | 130860 |
| data/fidelity_S_vs_log.csv | tick_log (frozen) beside replay_S/shadow_L.csv | tools/05_checks.py | 6345c0262a365b872752d3059d5c80e6f8dda6995682e2d9b49370991362fbb1 | 452 |
| build_log.json, check_pull_vs_old.json, checks_replay.json | numbers quoted in the report | 03, 04, 05 | 2756de14fb82... (build_log.json), 1518623a33f1... (check_pull_vs_old.json), be8056918495... (checks_replay.json) | |

(Rows exclude the header line. `data/` paths above are relative to this folder's parent where the checksum was taken.)

## The pull
Request form: `https://waterservices.usgs.gov/nwis/iv/?sites=<gauge>&parameterCd=<code>&startDT=<UTC>&endDT=<UTC>&format=json`. No key, no header of our own (Python's default User-Agent is sent). It differs from the v39 script in that `siteStatus=all`, the User-Agent and the Accept-Encoding header are NOT sent. One request at a time, 1 s apart. Two windows per series: 2026-10-08T00:00Z to 2026-11-06T23:59Z, and 2026-11-07T00:00Z to 2026-11-28T13:28Z (end = the minute the script started).

Window shift: the service answered the first window from 2026-10-07 19:00 -04:00 (= 23:00 UTC on 7 October), one hour before the start asked (daylight-saving time); the second window (standard time) started where asked. Each reading's own offset is used for its UTC time; the readings before 2026-10-08 00:00 UTC (one hour per series: 12 for the 5-minute series, 4 for the 15-minute ones) are dropped, not used. Checked: for every series, readings of 8 October to 9 November compared by exact UTC time with the pre-correction archive (`analysis/por_revision_and_wave_2026-11-22/data/raw/archive_old/`): every time matches, and every value matches except Point of Rocks flow (see below). So the time stamps are right.

| Series | Readings used | First (UTC) | Last (UTC) | Gaps longer than the usual interval (5 or 15 min) |
|---|---|---|---|---|
| Point of Rocks 01638500 flow 00060 | 14,844 | 2026-10-08T00:00:00Z | 2026-11-28T12:55:00Z | none |
| Point of Rocks 01638500 water temperature 00010 | 14,267 | 2026-10-08T00:00:00Z | 2026-11-28T12:55:00Z | 2026-10-28T16:20 to 2026-10-30T16:30 (2890 min) |
| Monocacy 01643000 flow | 4,947 | 2026-10-08T00:00:00Z | 2026-11-28T12:30:00Z | none |
| Goose Creek 01644000 flow | 4,948 | 2026-10-08T00:00:00Z | 2026-11-28T12:45:00Z | none |
| Broad Run 01644280 flow | 14,841 | 2026-10-08T00:00:00Z | 2026-11-28T12:40:00Z | none |
| Seneca Creek 01645000 flow | 14,844 | 2026-10-08T00:00:00Z | 2026-11-28T13:00:00Z | 2026-11-28T12:50 to 13:00 (10 min) |
| Edwards Ferry 01644148 stage 00065 | 4,948 | 2026-10-08T00:00:00Z | 2026-11-28T12:45:00Z | none |
| Little Falls 01646500 flow 00060 | 14,820 | 2026-10-08T00:00:00Z | 2026-11-28T12:50:00Z | 2026-10-22T05:50 to 2026-10-22T06:15 (25 min); 2026-11-04T14:50 to 2026-11-04T15:15 (25 min); 2026-11-07T19:45 to 2026-11-07T20:45 (60 min); 2026-11-20T20:50 to 2026-11-20T21:15 (25 min) |
| Little Falls 01646500 stage 00065 | 14,820 | 2026-10-08T00:00:00Z | 2026-11-28T12:50:00Z | 2026-10-22T05:50 to 2026-10-22T06:15 (25 min); 2026-11-04T14:50 to 2026-11-04T15:15 (25 min); 2026-11-07T19:45 to 2026-11-07T20:45 (60 min); 2026-11-20T20:50 to 2026-11-20T21:15 (25 min) |

Point of Rocks, Little Falls, Broad Run and Seneca report every 5 minutes; Monocacy, Goose Creek and Edwards Ferry every 15. No time series returned twice for one gauge and parameter (no duplicate times).

Readings of the pull compared with the pre-correction archive, 8 October to 9 November, Point of Rocks flow: 9,504 times in both, 9,214 values differ, first at 2026-10-08T21:05Z, last equal time 2026-10-09T04:35Z. The one other difference: Edwards Ferry stage has 4 readings (7 November 04:00 to 04:45 UTC) that the archive lacks; in the v39 file the cell at 2026-11-07 04:00 is blank and it stays blank in S and R (v39 rows are kept byte for byte).

## Hourly values
Rule of `fetch_hourly_backtest_data_v39.py`: median of all readings in [T, T+1h), UTC. Rounding as v39 (flow and temperature one decimal, stages two). The hourly file of the pull has 1,238 hours (2026-10-08 00:00 to 2026-11-28 13:00); the last two hours (12:00 and 13:00) are incomplete (at 12:00 Monocacy has 3 of 4 readings, at 13:00 only Seneca Creek has one reading) and are not used in S or R. Hours with fewer readings than usual are visible in the `n_` columns (Little Falls: a 60-minute gap on 7 November, three 25-minute gaps; Point of Rocks temperature: a 2-day gap on 28 to 30 October). Check: the hourly values of the pull for 8 October to 9 November equal the v39 cells in every column except the one Edwards Ferry cell above and Point of Rocks flow.

## Files S and R
Layout: the 12 columns of the v39 file. Last complete hour: **2026-11-28 11:00** (the minimum over the nine series of the last reading is 2026-11-28T12:30:00Z; an hour counts as complete if that reading is at or after :45).
- Rows to 2026-11-09 23:00: the v39 rows, byte for byte (checked by script: S starts with the whole v39 file). 130,416 rows.
- New rows 2026-11-10 00:00 to 2026-11-28 11:00: 444 rows (every hour has one; the v39 row rule, a row exists if Point of Rocks or Little Falls flow is above zero, was applied to the new pull). Both files total 130,860 rows.
- Blank in all new rows (the tool does not read them and they cannot be rebuilt): `por_lagged` (needs the model's travel time and the Point of Rocks series) and `travel_time_h` (the model's travel time). Both 444 blank in S and in R.
- `por_now` in S, new rows: up to and including 2026-11-13 17:00 the logged reading; from 2026-11-13 18:00 the corrected hourly median of the pull.
- `por_now` in R: the corrected hourly median of the pull for every stamp from 2026-10-08 21:00 on (in v39 rows replaced; in new rows taken as is). Before 2026-10-08 21:00 R equals S.

### The pre-correction sources, and what is blank
- (a) The archive `archive_old` (Point of Rocks flow as it stood on 10 November): its readings end at **2026-11-09T23:55Z**, not on 10 November. Its hourly medians by the v39 rule equal the v39 file's `por_now` in all 2,688 hours of 2026-07-21 to 2026-11-09 (0 differ). It holds nothing for 10 November.
- (b) The job's log (tick_log): first logged reading is the 2026-11-10 19:55 UTC reading (run of 21:00). So there is **no pre-correction source for 2026-11-10 00:00 to 18:00 (19 hours)**; those 19 cells of S are blank. Nothing was estimated or back-computed.
- Nine more hours between the first and last logged reading have no logged reading: 2026-11-11 02:00, 2026-11-11 10:00, 2026-11-11 18:00, 2026-11-12 02:00, 2026-11-12 10:00, 2026-11-12 15:00, 2026-11-12 18:00, 2026-11-13 02:00, 2026-11-13 10:00. Blank in S. Total blank `por_now` cells in S new rows: 28. R has none. The tool carries the last value forward when a channel is blank (up to 48 hours), so in S the replay holds the 9 November 23:00 value for 10 November 00:00 to 18:00 and so on.
- Logged readings: runs of 2026-11-10 21:00 to 2026-11-13 19:00 UTC (the last run that held a pre-correction reading, 17:55) = 71 runs; the hour of a logged reading is the hour of its reading time `in.por.qT`. 62 hours get a reading. Eight hours (11 Nov 03, 11, 19; 12 Nov 03, 11, 19; 13 Nov 03, 11) hold two different logged readings (for example 11:25 and 11:55). The brief said runs in one hour must agree; they cannot, being different readings. Rule used: the median of the distinct logged readings of the hour (the v39 rule applied to the logged readings); for two readings their mean. Four of those hours have two different values (11 Nov 11:00 1480/1500; 12 Nov 11:00 1520/1540; 12 Nov 19:00 1400/1380; 13 Nov 03:00 1250/1230), so the cell is 10 cfs from either one; the other values are equal. Same reading time with two values: none.
- Check of (b) against the pull: the corrected value at the same reading time over the logged value, 71 runs: 1.2917 to 1.3333 (by day, median 1.302 to 1.304). Runs after the switch (356 runs): the logged reading equals the pull's value at that reading time in 355 runs; in one (run of 2026-11-18 13:01, reading 12:00 UTC) the log has 1840 and the pull 1860.

### The switch hour
The earlier study (REPORT section 3) put the last job run with an old reading at 2026-11-13 19:00:56 UTC (reading of 17:55) and the first with a corrected one at 20:00:56 (reading of 19:35). The log shows the same: run 19:00 reading 17:55, 1420 (corrected value at that time 1840, ratio 1.2958); run 20:00 reading 19:35, 1780 (pull 1780, ratio 1). So the last stamp with a pre-correction value is **2026-11-13 17:00** (logged 1420) and the first with a corrected value is **2026-11-13 18:00** (no run logged a reading with a reading time in hour 18, so the log cannot fill it; the pull gives it). Fixed by script constants `SWITCH_LAST_OLD` and the log's reading times; no other rule.

### S against R
Script check: S and R have 130,860 rows each, the same stamps in the same order; they differ in **859 cells, all in `por_now`**, stamps 2026-10-08 21:00 to 2026-11-13 17:00; none outside that range; identical before 2026-10-08 21:00 and after 2026-11-13 17:00. Of the 861 rows in the range, 859 differ (2 equal: the first hours); 28 of the differing cells are those where S is blank and R holds the corrected value. Ratio R over S in `por_now` by week (Monday start; both cells present):

| Week from | Cells | Min | Median | Max |
|---|---|---|---|---|
| 2026-10-05 | 75 | 1.0 | 1.0135 | 1.0255 |
| 2026-10-12 | 168 | 1.0038 | 1.0201 | 1.0419 |
| 2026-10-19 | 168 | 1.0405 | 1.0734 | 1.1083 |
| 2026-10-26 | 168 | 1.1061 | 1.1604 | 1.2012 |
| 2026-11-02 | 168 | 1.1977 | 1.2394 | 1.2899 |
| 2026-11-09 | 86 | 1.2658 | 1.2941 | 1.344 |

(The week of 2026-10-05 holds only the cells from 8 October 21:00; the week of 2026-11-09 stops at 13 November 17:00 and excludes the 28 blank cells.)

## Fidelity table
`fidelity_S_vs_log.csv`: one row per logged run (452), the log's values (`log_*`: in.lf.q, in.por.q, raw.cfs, corr.c, corr.unc, final.cfs, ceil.bound, corr.st, corr.bin) beside the replay S shadow row of the same hour (`replay_*`; predTs = the run's hour floor in UTC). Replay columns: lfQ and porQ (inputs held), rawFinalCFS (model before correction), rawUnc, correctionApplied and corrUsed (both as in the tool's header), predictedCFS (shown value), ceilingApplied (cap flag), lfCap (the Little Falls value the ceiling uses), flowState, flowBin, plus status. No error statistic computed. Rows 452; runs without a replay row: 2 (the runs of 2026-11-28 12:00 and 13:00 UTC; the replay ends at the last complete hour, 11:00); 6 rows have status no_truth and still carry replay values.
