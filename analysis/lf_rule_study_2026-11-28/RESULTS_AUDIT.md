# Results audit: the Little Falls rule study (third, independent auditor)

2026-11-29. Specification `ANALYSIS_SPEC.md` version 1.3 (SHA-256 da93a17c56e6f8552185d58528dc59d1e8f5d5577fb2c58aa3ceb4560d1ef757, checked). Plan `PLAN.md` version 4. Runs audited: `py/` and `r/` at commit 9dbb24d. Analysis only; nothing in the app was touched. My own code and outputs are in the scratch folder `/private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/results_audit_lf/` (`audit.js`, `out/`, `usgs/`).

## 1. Verdict

**PASS WITH NOTES.** I wrote my own implementation in Node.js from the specification, without reading either driver first. It reproduces all fourteen result files of section 11 byte for byte: 26,491 rows and 318,880 fields, every one identical to the last written digit, including all 2,736 bootstrap intervals and all 550 rows of the two readings files. The two analysts' fifteen files are identical to each other, have the row counts of section 11, and come out unchanged when both drivers are run again. Nine hourly values checked against USGS agree. The labels follow from the numbers by the rules of section 8. The notes are about how the results may be read, one small side effect of re-running the Python driver, and checks I did not redo. None of them changes a number or a label.

## 2. Findings

1. **Minor (process).** Running `python3 -I py/run_all.py` again rewrites `py/REPORT.md`: the run time in its first section changes (177.3 to 178.5 seconds). The fifteen output files do not change. I put the committed `py/REPORT.md` back with `git checkout`, so `git status` is clean. A report that changes on every run is a small trap for the next person who checks with `git status`.
2. **Note (reading R3).** R3 is `not defined`, correctly by its rule: in the later years at the long clock the lead of the rule against yardstick 1 is below zero (`lead1_real` -0.361909). The ratio `net` is badly conditioned where it is defined. In the later years at the central clock the lead is only 0.250114 points, so `net` comes out at 35.454545, a "fraction" of 35. No size of the creek part may be quoted from R3, and the written `net` values must not be read at all.
3. **Note (plan section 9, guesses 8 and 9; allowed by item 23 of section 13 as a check of a guess).** Guess 8 did not come true. At the central clock the share of hours with the yardstick above 1.2 times Little Falls does not rise strictly from band to band of rho (earlier years, yardstick 1: 8.06, 5.72, 7.99, 15.42, 51.96 percent), and in the band 1.20 and above it is above one half in the earlier years against yardstick 1 (51.96). Guess 9 came true in its first half (33.2 to 45.0 percent of group G17 lies in G15) and not in its second half: CEF is still below the yardstick on 26.4 to 41.9 percent of those hours, under one half in all four cells. The plan called that second half "largely known" (61.5 percent in the first look). It did not reproduce on this study's hours and numbers. Source: `bands_ef.csv` and `cap_failed.csv`, central rows.
4. **Note (R7 (b)).** The plan called R7 (b) "largely known and partly forced by aim" and expected `beats Little Falls now` on rising hours. The label is `does not beat Little Falls now` on both groups. It is driven by the short clock: the interval is wholly above zero at the short clock in both periods against yardstick 2. This is not a forced direction. Item 20 of section 13 still applies: R7 (b) says nothing about what the upstream gauge adds.
5. **Note (stopping checks).** The checks are real tests, with one weak family. CA, CB and CC reproduce numbers of two earlier studies built by other code; HE tests rho, YE and CEF against eleven hours worked by hand; D tests the reader of the hourly file against a third script. The identities X01 to X03 follow almost directly from the formula of CEF. They catch a coding slip (a missing `max(1, rho)`, a wrong cap literal, a fallback rho that is not exactly 1.0), not a wrong rho. The group counts (G, GE, AC, FB, RH, IC, BD, RB) came from one writer's scripts and were given to both analysts as targets. A shared misreading between the writer and the analysts would therefore pass silently. My implementation reproduces every count without using those targets, which closes that gap. I did not re-derive the targets of CA, CB and CC from the earlier studies' files.
6. **Note (sensitivity of my comparison).** To show that my comparison can fail, I ran my code once with one deliberate error (hourly values placed at the start of the hour instead of 22.5 minutes later). That changed 82 of 135 group counts, all 2,772 rows of `cells.csv`, all 1,008 rows of `paired_ef.csv`, 57 rows of `readings.csv` and 64 of `readings_ef.csv`. So the byte-for-byte match is a real test.
7. **Note (margins).** The R5 band `ge_2.0` on rising water is `not judged` by a narrow margin: 100 hours in the earlier years (the rule needs at least 100) and 65 in the later years. The R6 gate is met easily (1,841 and 1,993 hours).

## 3. What I recomputed

My implementation (`audit.js`, Node.js, about 500 lines) reads the eight input files of section 2.1 (all eight SHA-256 values and byte sizes match the table) and builds every quantity from the rules. I wrote the comparison number by number only after my own files existed.

| File | Data rows | Rows matched | Notes |
|---|---|---|---|
| `row_accounting.csv` | 69 | 69 | all six scopes and the creek split |
| `groups.csv` | 135 | 135 | |
| `cells.csv` | 2,772 | 2,772 | P, N, Y0, Y1, P_NEW, C125, F0, C110, C130, C140, F1; all 11 measures |
| `years.csv` | 13,860 | 13,860 | |
| `paired.csv` | 1,728 | 1,728 | point values and both bootstrap intervals |
| `bands.csv` | 96 | 96 | |
| `readings.csv` | 296 | 296 | R1 to R5, every row, labels derived from my own written numbers |
| `groups_ef.csv` | 207 | 207 | incl. G17 per yardstick, fallback, rho, ice counts |
| `cells_ef.csv` | 1,332 | 1,332 | YE, CEF, YE_run, CEF_run and the old numbers on G15 to G22 |
| `years_ef.csv` | 4,680 | 4,680 | |
| `paired_ef.csv` | 1,008 | 1,008 | all pairs incl. R6 (CEF-P on G15) and R7 (YE-P, YE-Y0, YE-Y1 on G20, G21) |
| `bands_ef.csv` | 36 | 36 | R5b |
| `cap_failed.csv` | 18 | 18 | |
| `readings_ef.csv` | 254 | 254 | R4 (CEF), R6, R7, every row |
| **Total** | **26,491** | **26,491** | 318,880 fields; every file is byte-identical (`cmp`) |

Per-hour quantities (task step a). The analysts write no per-hour file, so the per-hour values are tested in three ways. (1) My per-hour table (`out/perhour.csv`: ratio, fallback, YE, CEF, the run variants, both yardsticks at the three clocks for all 120,783 base rows) gives rho, YE, CEF, rho_run, YE_run and CEF_run equal to the eleven hand-worked hours of specification 9.5, 11 of 11. (2) The four identities come out 0, 0, 0, 0, and the fallback base rows 600 and 2,262 (I04). (3) Every cell, paired row and band above is a sum or median over these per-hour values. A per-hour difference on any hour of a row set would almost surely show in at least one of the 318,880 written fields.

The hour sets and groups (step b) for G01, G02, G15, G16 and G18 to G21, the cells (step c), the paired differences (step d) and the labels (step e) are all inside the files above. I recomputed every row, not a sample.

The R6 counts check themselves: on all twelve cells, `d_off` equals `(100 * (n_through - n_rescue)) / n` as written.

The two runs. The fifteen files of `py/` and `r/` have identical SHA-256 values, and their row counts are those of section 11 (`checks.csv` 554 rows). I ran `Rscript --vanilla r/run_all.R` (31 seconds, exit 0) and `python3 -I py/run_all.py` (179 seconds, exit 0) from the study folder. All thirty output files had the same hashes afterwards. The only change was finding 1. The two drivers are clearly separate pieces of work. The Python one is a loop-based single file with 156 functions, a dict-keyed hourly map and `itertools.accumulate` for the bootstrap. The R one is vectorised, with numeric vectors indexed by hour and a draw-count matrix. None of the judgment calls in either `REPORT.md` can change a number or a label. They cover the order of stopping, NEW estimate hours taken as `predictedCFS` non-blank, Row(k) by offset after the grid check, I05 categories, the CC range test and integer printing. I made the other choice on several of them (Row(k) by key, for example) and got the same files.

## 4. USGS readings

Service: `https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items`, no key, no custom header; the query held only the gauge (`monitoring_location_id`), the parameter code and the hour (start and end of the hour, UTC). All dates are on or before 2026-11-09. Edwards Ferry is gauge 01644148 (`EF_SITE` in `netlify/functions/shared/usgs-sets.js`). Comparison: the hourly file's value should be the median of the four 15-minute readings of the hour. With four readings that is the mean of the second and third, the value at 22.5 minutes past the hour, which is the placement rule of 3.5. Every reading returned was `Approved`, statistic 00011.

| Gauge, parameter | Hour (UTC) | USGS readings :00, :15, :30, :45 | Median | Hourly file | Water | Agree |
|---|---|---|---|---|---|---|
| Little Falls 01646500, flow | 2013-05-09 11:00 | 14000, 15200, 16400, 17600 | 15800 | 15800.0 | rising | yes |
| Little Falls 01646500, flow | 2016-08-15 12:00 | 2210, 2160, 2160, 2260 | 2185 | 2185.0 | steady | yes |
| Little Falls 01646500, flow | 2018-05-16 08:00 | 36900, 37800, 38900, 40300 | 38350 | 38350.0 | rising | yes |
| Little Falls 01646500, flow | 2021-04-12 18:00 | 15900, 16100, 16700, 17000 | 16400 | 16400.0 | rising | yes |
| Little Falls 01646500, flow | 2025-01-07 22:00 | 5310, 5450, 5590, 5740 | 5520 | 5520.0 | rising | yes |
| Edwards Ferry 01644148, stage | 2014-02-21 21:00 | 9.14, 9.20, 9.27, 9.34 | 9.235 | 9.23 | rising | yes (1) |
| Edwards Ferry 01644148, stage | 2019-03-21 21:00 | 8.18, 8.26, 8.34, 8.43 | 8.30 | 8.3 | rising | yes |
| Edwards Ferry 01644148, stage | 2023-04-04 04:00 | 5.19, 5.19, 5.18, 5.18 | 5.185 | 5.19 | steady | yes (1) |
| Edwards Ferry 01644148, stage | 2026-05-24 12:00 | 7.11, 7.21, 7.31, 7.41 | 7.26 | 7.26 | rising | yes |

(1) A median ending in 5 in the third decimal is stored at two decimals. Both cases agree with the median computed in floating point and then rounded: (9.20 + 9.27) / 2 is 9.23499999... and gives 9.23; (5.19 + 5.18) / 2 is 5.18500000...05 and gives 5.19. The difference is under 0.005 ft.

Nine of nine agree: five Little Falls flows and four Edwards Ferry stages, from 2013 to 2026, seven of them on rising water.

## 5. Method and integrity

- **Row accounting.** It adds up with no silent drop or addition. For each scope, `rows_in` minus `rows_dropped` equals `rows_left` at every step. Central: 130,987 rows, less 1,453 without an estimate, 8,751 burn-in, 909, 41, 509, 0, 314 and 0 gives the set of 119,010; less 273 old readings gives the reading set of 118,737, which is `all` design 59,487 plus test 59,250. The base rows are 120,783 (60,663 and 60,120). The creek split adds up: G04 = G06 + no usable volume + G07 at every clock. My code builds the accounting from the step at which each hour leaves, independently of the analysts, and the file matches.
- **Hours used by each reading.** These are the ones the plan names. R1 is on Little Falls rising hours (G02), labelled against yardstick 2. R2 is on all hours. R4 reads G02 (badly off) and G01 (mean absolute error). R6 is on G15 only. R7 is labelled on G20 and G21 (valid rho), with the full groups beside them unlabelled, and no label on (c) over all hours. No reading uses G14, G17, G22, `test_cut`, P_NEW, YE_run or CEF_run. I checked this by building each reading from the named rows myself and matching every row.
- **Labels.** No label is stronger than its rule. Every label in both readings files is the one I derive mechanically from my own written numbers.
- **Forced or known items.** The analysts' reports write nothing up as a finding. They state no results beyond row counts and check rows. A scan of both `REPORT.md` files for words of judgement found none. The outputs are tables and mechanical labels only. Three labels sit on items the plan marks as known or forced and must be reported with that status. R2 `holds up` is largely known (plan section 8). CEF against P in signed error and one-sided shares is forced (CEF is never below P). The direction of the R3 creek part is forced.
- **Opinions.** Neither analyst's report states an opinion.
- **Identities and stopping checks.** See finding 5. They would have failed on a wrong implementation of the parts they target. The weakest are X01 to X03. The group-count targets are a single source, but my count-free reproduction confirms them.
- **Independence.** The two drivers are separate work (section 3). Both had the writer's expected counts as targets. The specification forbids adjusting to them, but I cannot see how many attempts either analyst made. My implementation did not use any target and matched on its first full run.

## 6. What the owner may be told, and what he may not

Every statement below must be led by the weaknesses of plan section 0 (points 1 to 8) and the limits of specification section 13: this is description, not a test; both yardsticks are built on Little Falls; the clocks favour the simple rule; the replay's Little Falls reading is about an hour old; the Edwards Ferry estimate is built to forecast the main yardstick; the Edwards Ferry numbers are in effect in sample and the later years are no test of them; the early lag rests on 13 rises and is held above 12,050 cfs; the Edwards Ferry cap can only show today's number or a higher one. Neither yardstick is the flow at Great Falls. The only real test is a later check on rises after 2026-11-09 from the app's own log. Periods are called the earlier years and the later years.

**Supported statements:**

1. **R1: the rule "Little Falls now plus its rise" does not hold up on Little Falls rising hours** against yardstick 2. In the later years, at all three clocks, it was badly off more often than today's app, with the whole interval above zero (central clock: +10.46 points of hours, interval 6.19 to 14.95). Source: `readings.csv` R1 rows; `paired.csv`, `test,lf_rising,*,y2,Y1`. The rule's lead is closed (plan section 11).
2. **R2: over all hours, "Little Falls now" and the rule each hold up** against yardstick 2 (all six intervals below zero). Source: `readings.csv` R2. Limit: this is largely known (plan section 8), and the yardsticks are Little Falls itself a few hours later.
3. **R3: the creek part is not defined.** In the later years the rule's lead against yardstick 1 on rising hours is near zero or below (0.25 points at the central clock, -0.36 at the long clock). No size can be given (finding 2).
4. **R4: 0 of 3 candidates qualified** (C125, F0, CEF). Source: `readings.csv` and `readings_ef.csv`, R4 labels and `k_of_3`. Say this together with `R6,CEF,candidate` = `no`.
5. **R5: on this record, against these yardsticks, the cap does its job on rising and on not-rising hours.** In each judged band (1.2 to 1.3, 1.3 to 1.5, 1.5 to 2.0) the median of the yardstick over Little Falls is below the halfway point in all twelve cells ("the cap was nearer"). The band 2.0 and above is not judged (too few hours). Source: `readings.csv` R5; `bands.csv`. Limit: a replay. Nothing about the live app's cap follows (item 7).
6. **R6: the Edwards Ferry cap lets through more than it rescues where it acts.** In all twelve cells, both the difference in badly off and the difference in absolute error have the whole interval above zero. At the central clock against yardstick 2: +29.9 points (25.6 to 34.2) in the earlier years and +24.8 (19.9 to 29.8) in the later years. It let through 582 and 551 hours and rescued 31 and 56. Source: `readings_ef.csv` R6; `paired_ef.csv`, `*,caps_differ,*,*,CEF-P`. By item 25: the Edwards Ferry cap is closed in this form, and today's cap stays on this record.
7. **R7, about forecasting Little Falls a few hours ahead, not Great Falls now.** (a) Against the app: `unclear` on rising hours, `holds up` over all hours with a valid ratio. (b) `does not beat Little Falls now` on both groups (finding 4). (c) Against the rule on rising hours: `unclear`, so the Edwards Ferry estimate is not a lead from this study. Source: `readings_ef.csv` R7 labels.
8. **The guesses of plan section 9, outcomes 8 and 9:** guess 8 did not come true, and guess 9 came true only in its first half (finding 3). Present this as a check of a guess, with no label.
9. **The data check:** nine hourly values agree with USGS (section 4). The old-reading group G14 holds 273, 140 and 210 hours at the central, long and short clocks (`groups.csv`).

**Statements that must not be made** (specification section 13, with the ones most at risk here):

- that a looser or tighter cap "is better", or that C110 shows a tighter cap is better; any ranking of C125, F0 and CEF, also not "F0 came close" (F0 passed 8 of its 12 cells, but no reading counts cells short of all twelve);
- that this is a test, or that the later years test the Edwards Ferry numbers or their lag;
- that either yardstick is the flow at Great Falls; that R7 shows Edwards Ferry improves the Great Falls estimate; that R7 (b) says what the upstream gauge adds; any label of R7 (c) over all hours;
- that the Edwards Ferry cap or estimate catches creek-fed overshoots; that YE is a candidate for the card or for the check on new rises;
- that CEF is a candidate (the `candidate` row is `no`);
- any size of the creek part from R3, or any reading of its `net` values;
- the forced directions as findings: CEF's signed error and one-sided shares against P; yardstick 2 against yardstick 1 in averages and one-sided shares; "with the cap the average is lower";
- anything from group G13, G14, G17 or G22, from YE_run or CEF_run, or from `bands_ef.csv` as a reading; anything from a single cell; anything from `test_cut` as more than description;
- anything about the live app's cap; "adjust now", a build, or a new warning on the card;
- the 871 old-reading count as this study's count; "about 21 times a year" as a fact about Great Falls.

## 7. What I could not check

- The targets of stopping checks CA, CB and CC against the earlier studies' files (`B2_errors.csv`, `new_cap_yardsticks.csv`, `listing_rows.csv`). I took them as written in the specification. The analysts' `got` values for them are in `checks.csv`, and I did not recompute those rows.
- The unit tests U01 to U43, the information rows M01 to M09 and I01 to I03, I05 and I07, and checks S, B, D. My own run reproduces I04 (600 and 2,262), X01 to X04 and the eleven HE hours. The S-check hashes of the inputs I recomputed separately (all eight match).
- My implementation calls V8's `Math.pow`, `Math.exp` and `Math.log`, not the C library the analysts share. A last-unit difference could exist on some hour without showing in any written field. None showed.
- Only nine hours against USGS. The hourly file has 130,416 rows. The check shows the file's rule (median of the hour) and its source, not that every row is right.
- Whether any number is close to the real flow at Great Falls, or anything beyond plan section 10.
