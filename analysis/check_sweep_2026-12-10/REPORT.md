# Read-only check sweep of the rows marked "a check is still missing" (TODO D35)

Asked for by the owner on 2026-12-10 ("Yes, one sweep"). Part 1 is the report of a fresh checker, saved unchanged from the session record. Part 2 is what was done with it. Everything was read-only; nothing in the app or the database was changed.

## Part 1: the checker's report

Tally (22 rows): **9 CHECKED TODAY (9 PASS, 0 FAIL)**, **5 ALREADY ANSWERED**, **5 NEEDS THE OWNER'S DEVICE**, **3 WAITS FOR AN EVENT**. Most rows are mixed, so each is counted under its main case and the block says which parts fall under the other cases.

## Findings (most serious first)

1. **The shared copy of `/api/usgs?set=main` was not used on my second request (seen once, cause not settled).**
   - First request, 18:31:49 UTC: `requestDT` 18:31:47.6, so the body was built fresh.
   - Second request, 63 s later: also a fresh body (`requestDT` 18:32:51.1, 2.49 s), with `cache-status: "Netlify Durable"; fwd=stale; ttl=55`.
   - My two requests asked for different compression (br, then gzip). Copies may be kept per compression, which would be harmless for one browser. I could not repeat the test: a third `main` request would have broken the two-per-set limit, and the tool refused it.
   - The push A verifier did see a shared-copy hit on 2026-11-17. If this matters, the owner's Netlify screen for the function (number of calls per hour) would settle it.
2. **On 2026-11-17 the daily prune never ran.** All three hour-3 runs carry neither `aux.snapshot` nor `aux.prune`. The snapshot was made up by the 04:01 retry (`snapshot: "written"`), but the prune has no retry (`runLogHousekeeping`, scheduled-update.js:3076-3086). No harm today, because nothing is old enough to delete yet. But a slow hour-3 run silently skips pruning for the day.
3. **The localStorage copy may be too large (risk, not verified).**
   - `saveToCache` (src/data/fetch.js:101-107) stores the whole `main` answer: 2,707,844 ASCII characters today.
   - That is a large share of common per-site storage limits, and the write is inside try/catch, so a failure would be silent and the offline saved copy would simply be missing.
   - Needs a device check (D13 e).
4. **The D12 row in TODO is out of date.** The push A live check (analysis/usgs-step2-app-plan-2026-11-17.md lines 265-287) already answered several of its items: compression, the shared-copy hit, `no-cache` not bypassing the copy, the `--path-as-is` 404s, and HEAD. The row still lists all of them as open.
5. **`tick_log.commit` is null on all 745 rows.** This is already known (A3j, A3l), not new.

For information only: at 18:31 UTC the shared copies of all four sets had expired 53 to 54 minutes earlier. So no visitor had asked for river data in about the last hour.

## Group A

**A3: prediction logging overall**
- Missing: production behaviour, through the A3 follow-ups.
- Case: CHECKED TODAY, PASS on the parts that can be checked.
- Evidence:
  - 745 `tick_log` rows.
  - 0 hours without a run row across 717 hours (2026-11-10 22:00 to 2026-12-10 18:00).
  - 98 `validation_log` rows, 30 `bin_snapshot` rows, `logFailTotal` 0 on the latest row, `binWriteFailures` 0.
  - Still open: the non-claimed fates (A3d), the first real prune (A3c, waits on the owner's insert) and commit null (A3j).
- Proposal: close A3 itself; keep A3c and A3d open.

**A3a: first live rows**
- Missing: `commit` non-null (if null, `ver` alone is the record), `ms` plausible, `in.lf.qT` and `in.tT` matching USGS.
- Case: CHECKED TODAY, PASS (it lands in the row's own "if null" branch).
- Evidence:
  - `commit` is null in 745 of 745 rows; `ver` is present (v39.16).
  - `ms`: minimum 1,925, median 3,303, 99th percentile 14,696, maximum 19,708. All runs above 10 s fall on 16 and 17 November, the USGS move.
  - The 18:01 run's Little Falls reading (17:50 UTC, 12000 cfs, 4.18 ft) and Point of Rocks reading (16:55 UTC, 11500 cfs, 3.95 ft) equal the live `/api/usgs?set=main` series. The 17:01 run matches too.
  - Water temperature (`tT` 16:55, 7.7 °C; the run before: 15:55, 7.6) equals the live `set=temp` series.
  - Caveat: I compared against USGS data as served by our own function, not against the USGS web page.
- Proposal: close. Commit null stays tracked under A3j.

**A3b: the week size check**
- Missing: `pg_column_size` per type after a week; move retention if the size estimate was off by more than 2x.
- Case: CHECKED TODAY, PASS. A month of rows is in.
- Evidence (average stored size against the plan, lines 179-181):
  - tick_log: 1,675 B against 2.4 KB.
  - validation_log: 1,564 B against 2.9 KB.
  - bin_snapshot: 1,731 B against 7.4 KB. This one is 4.3x off, but smaller, which is the safe direction.
  - Snapshots on 30 of 30 days, none missing; the prune shows candidate counts (0/0/0).
  - Database size 102 MB; this table is 3.1 MB.
- Proposal: close. No retention change needed. Note finding 2.

**A3d: first validation_log row**
- Missing: the first row (done 2026-11-11), plus the fates `stale_deleted`, `replaced_missed_window`, `claim_lost`.
- Case: WAITS FOR AN EVENT. The first-row part is ALREADY ANSWERED (TODO line 223: "first row verified 2026-11-11").
- Evidence: all 98 rows have `outcome` `validated`; none of the other fates has happened.
- Proposal: close the first-row part; move the fates to the "when it happens" list.

**A3h: platform limits**
- Missing: Netlify's 30 s scheduled-function limit and the 500 MB vs 2 GB plan limit, both stated from memory.
- Case: NEEDS THE OWNER'S DEVICE: his Netlify plan or function settings for the limit, and the Supabase billing or usage page for the plan's database size.
- Evidence of headroom today:
  - Longest run (`ms`) 19.7 s; longest time from run start to the saved tick row 19.75 s; to the `nws_fc` row 12.4 s.
  - No hour without a run row, so no killed run is visible.
  - Database 102 MB in total.
- Proposal: keep open as a one-line owner look. The storage half is not urgent even at 500 MB.

**A3s: archive request limit (v39.16)**
- Missing: a timeout's stored `ms` following the new rule (none had happened at the day check).
- Case: CHECKED TODAY, PASS.
- Evidence:
  - Since v39.16: 664 requests, 6 timeouts (0.9%), against 16 of 90 under v39.15.
  - All 6 store 5000 ms. The rule, using the row's `at` and `ft`, gives 5000 for each: the request started 2.7 to 6.2 s into the run.
  - 101 successes took 2 to 5 s.
  - 332 run rows since the push, each with its `nws_fc` row, and no orphan `nws_fc` row.
  - Caveat: I took `ft` to be the request start time.
- Proposal: close. The late branch remains unexercised.

## Group B

**D5: Step 2 live**
- Missing: a fresh verifier sees `/api/usgs` live under the new security policy; Creeks tab shows levels; the owner times a phone cold load.
- Case: ALREADY ANSWERED.
  - Push B verifier: plan lines 314-325, all PASS.
  - Owner's phone check 2026-11-17: TODO line 293, "the app works on v39.13".
  - Loading time settled by the owner 2026-11-24: same row.
- Evidence today:
  - The live page serves v39.16.
  - `connect-src 'self' https://api.waterdata.usgs.gov ...` is in force.
  - All four sets answer 200.
  - 0 old-host or relay strings in the page.
- Gap: the owner's check did not itemise the Creeks tab.
- Proposal: close.

**D12: live measurements of `/api/usgs`**
- Missing: body size and compression, `cache-status`, rate-limit header, error caching, `no-cache` bypass, upstream p95, deploy, `--path-as-is`, HEAD, revalidation 502.
- Case: CHECKED TODAY, PASS on the parts done.
- Evidence today:
  - `main` 2,707,844 bytes unpacked, under 6 MB.
  - On the wire: br 97,464 B, gzip 147,681 B.
  - The function is deployed and answers 200, with "Netlify Durable" in `cache-status`.
- ALREADY ANSWERED (plan lines 265-276): shared-copy hit, `no-cache` not bypassing it, `--path-as-is` 404, HEAD served from the copy.
- Still open:
  - Rate-limit header and upstream p95: the owner's Netlify function logs.
  - Error caching and a 502 at revalidation: wait for a USGS failure.
  - Behaviour across Netlify locations: not checkable.
  - See finding 1.
- Proposal: close the measured parts; keep the log items and the error items in a "when it happens" list; update the row text.

**D13: push B live checks (a) to (g)**
- Missing: (a) the direct stage live in a browser; (b) real-screen behaviour; (c) old installed clients; (d) Safari parsing; (e) localStorage size; (f) Workbox passing through a non-200 answer; (g) the Step 4 cleanup.
- Case: NEEDS THE OWNER'S DEVICE.
  - (a) and (f): desktop browser with `/api/usgs` blocked in developer tools; does the page still load from USGS directly?
  - (d): Safari.
  - (e): read the size of the saved copy in developer tools (finding 3).
  - (b): ALREADY ANSWERED by the owner's phone check on 11-17, line 293.
  - (c): probably cleared itself after 3 weeks; not checkable.
  - (g): still open in code. scheduled-update.js:307, :359 and :2555 and build-ef-correlation-advanced.js:307-308 still call the old host.
- Proposal: close (b) and (c); keep (a), (d), (e), (f) as one owner desktop session; (g) stays with D1 and Step 4.

**D17: Safari timestamp parsing**
- Missing: Safari parsing the 6-digit fractional `timeStamp` on the direct stage.
- Case: NEEDS THE OWNER'S DEVICE: Safari with `/api/usgs` blocked, then check whether the "last update" label shows a time.
- Proposal: fold into the D13 desktop session.

**D7: ice path and 429 path**
- Missing: the ice path and the USGS 429 path have only been seen with stubs.
- Case: WAITS FOR AN EVENT. It has not happened.
- Evidence:
  - `src` is never `new_429`: 553 rows `new` with 1 attempt, 1 row with 2 attempts on 2026-11-18 20:00 (the retry path ran once).
  - `in.ice` is all false in 720 of 720 rows; no `why: ice_skip`.
  - Coldest logged water 6.7 °C.
  - Difficult Run `why`: never `ice`.
- Proposal: move to the "when it happens" list.

## Group C

**#19: service worker for offline (v37.10)**
- Missing: service worker registers and activates, offline reload, cache refreshed after a deploy, no security-policy errors.
- Case: ALREADY ANSWERED, in part.
  - Offline reload: line 202 ("airplane-mode reload opens with 'Saved copy:'") and line 259 (S5 "airplane mode on then off", "phone check done. good.").
  - New deploy reaching the phone: line 345 (v39.14, "phone caption works now").
- Still open: register and activate in developer tools, and security-policy console errors. NEEDS THE OWNER'S DEVICE: desktop developer tools, Application tab and Console.
- Proposal: close the offline and deploy-refresh parts; keep the developer-tools part or close it as covered by use.

**#20: mobile sidebar scrolling (v37.11)**
- Missing: on a phone, sticky tabs, a single scroll, nothing cut off by the browser bar.
- Case: NEEDS THE OWNER'S DEVICE. No record of this check anywhere.
- Owner's look: on the phone, scroll the sidebar to the bottom; the tab bar stays pinned and nothing is cut off.
- Proposal: keep open as a one-minute owner look.

**#21: hard-flagged rings in the accuracy chart (v37.12)**
- Missing: in a browser, the hollow rings for hard-flagged validations.
- Case: WAITS FOR AN EVENT, then a device look.
- Evidence: the newest `validation_failure` is 2026-10-29 16:00 UTC, and 0 of 98 validation_log rows are hard. So the 7-day chart has no ring to show today.
- Proposal: move to the "when it happens" list (next hard flag, then the owner looks at the chart within 7 days).

**#22: EF-divergence advisory (v37.13)**
- Missing: the first live cron run, plus the in-browser display.
- Case: CHECKED TODAY, PASS on the cron part.
- Evidence:
  - `ef_divergence/state` was updated at 2026-12-10T18:01:09.887Z (5 samples, active false).
  - 51 `ef_divergence_episode` rows, the last ending 2026-11-04.
  - `efDiv` and `divActive` are on 98 of 98 validation_log rows; the pending row carries `efDivergence` and `divergenceActive`.
- The display part waits for an active episode (none since 11-04), then needs the owner's look.
- Proposal: close the cron part; move the display check to the "when it happens" list.

**A1: stale cache (v39.1)**
- Missing (plan section 6): service worker cache after a timeout, `no-cache` through the worker, offline open with "Saved copy:", slow-network behaviour, real reading lag.
- Case: ALREADY ANSWERED, in part: line 202 (offline "Saved copy:" and the "Latest reading ... ago" header).
- Still open: the timeout and slow-network behaviour, which need the owner's desktop developer tools (network throttling).
- Extra, unasked (reading times only), for the A1e lag sample:
  - Age of the readings when the hourly job runs: Little Falls median 11 min, 99th percentile 71 min, maximum 131 min.
  - Point of Rocks median 66 min, maximum 126 min.
  - 2 of 720 runs had a reading older than 105 min.
  - Caveat: the job always reads at minute :01, so this is not a random-phase sample.
- Proposal: close the offline part; keep the throttling part with the D13 desktop session or drop it.

**A4a: cap indicator (v39.3)**
- Missing: phone layout, light and dark theme, screen reader, a live capped example.
- Case: ALREADY ANSWERED, in part.
  - Line 271 (C4, v39.8 notice box at phone width: "phone check done. good.", but the cap-only case was "assumed not exercised").
  - Line 313 (D33): the owner saw a live capped card ("Great Falls estimate held at 14,880 by the cap").
  - The cap was active in 150 runs between 2026-11-13 and 2026-12-08.
- Still open: dark/light theme and screen reader. NEEDS THE OWNER'S DEVICE, at the next capped hour.
- Proposal: close the layout and live-example parts; keep theme and screen reader, or close them by owner choice.

**A9: creeks tab and How It Works (v39.4)**
- Missing: the browser checks (see the bullet below).
- Case: ALREADY ANSWERED, in part: line 202 ("Creeks tab shows multiples; How It Works legend corrected").
- The rest is the bullet below.
- Proposal: close the A9 row and track the remainder only in the bullet.

**A9 follow-up bullet (line 211): colours, wrapping, chart lines, screen reader**
- Missing: green, amber and red in both themes; wrapping at 320 px; the amber flow line against the amber dashed threshold line; tab-dot colours; screen-reader reading.
- Case: NEEDS THE OWNER'S DEVICE.
- Event check: the amber and red states did occur. Difficult Run was at least 2x in 13 runs and at least 5x in 7 runs, from 2026-11-26 22:01 to 2026-11-27 08:01 UTC. Nothing records a screen look then.
- Proposal: move to the "when it happens" list (next creek at 2x or more, the owner opens the Creeks tab in both themes).

## Group D

**Point 1: Check 5 rework (v39.0)**
- Missing: production behaviour once a z > 3 validation occurs.
- Case: CHECKED TODAY, PASS.
- Evidence:
  - 7 `soft_outlier_event` rows, 2026-11-27 to 2026-12-08, all `gateVersion` v39.0.
  - `softOutlierValidations` = 7 (`resetAt` 2026-05-06, before v39.0), so it equals the row count.
  - Each matching validation_log row has `binBefore.n` + 1 = `binAfter.count` = the event's `binCountAfter`.
  - 0 `validation_failure` rows since 2026-10-29.
- Proposal: close.

**Point 7: review the first soft_outlier_event rows**
- Missing: `clamped`, the clamp bound, `zScore`, `binCountAfter`, no `validation_failure` for the same prediction, the counter advancing.
- Case: CHECKED TODAY, PASS.
- Evidence (7 of 7 rows):
  - `clamped` true and `binWriteFailed` false.
  - `zScore` > 3.
  - The EMA moved by no more than 0.6 times `sdPre` (ratio 0.600 on all 7), with `center` equal to `emaBefore`.
  - Exactly 1 validation_log row and 0 `validation_failure` rows per `predictionId`.
- Proposal: close.

**v37.21 ice gate (line 361)**
- Missing: production behaviour, "UNVERIFIED until LF < 1,500 cfs".
- Case: CHECKED TODAY, PASS on the warm-water half; the cold-water half WAITS FOR AN EVENT.
- Evidence:
  - 4 validations with LF < 1,500 cfs and stage > 2.45 ft (2026-11-20 to 11-26) at water 7.2 °C or warmer. None carried `LOW_FLOW_HIGH_STAGE`; none hard.
  - Across all 98 rows the flag appears exactly where the rule expects it (0 mismatches).
  - No validation or run so far at 5 °C or colder (minimum 6.7 °C), and none at low flow with temperature unknown.
- Proposal: close the warm half; move "first low-flow validation at 5 °C or colder" to the "when it happens" list.

## What I could not do

- **No browser:** every screen, theme, Safari, developer-tools and screen-reader check.
- **Third `/api/usgs?set=main` request:** refused by the permission tool. It would have broken the two-per-set limit, so the shared-copy question in finding 1 is unresolved.
- **Netlify or Supabase plan limits (A3h):** reading them needs hosts I was not allowed to contact, or the owner's screens.
- **Comparison against the USGS web page:** I compared against the same data served by `/api/usgs` instead.
- **Requests made:** 7 to the live site (page headers, page, main twice, temp, creeks, ef), spaced at least 5 s apart. No request to any other host.
- **Database:** read-only SELECTs only. No accuracy or error statistic computed or reported.

## Files I wrote

All in /Users/sebjilke/Desktop/PotomacPulse/analysis/check_sweep_2026-12-10/:
- page_headers.txt, page.html
- main1_headers.txt, main1.body (br), main2_headers.txt, main2.body (gzip)
- temp_headers.txt, temp.json, creeks_headers.txt, creeks.body, ef_headers.txt, ef.json
- inspect.py (decoder script)

I deleted the 2.7 MB unpacked `main1.json` and a `__pycache__` folder my script left behind. The folder is untracked in git: decide whether it should be committed (main1.body and main2.body are raw USGS readings).

## Part 2: what was done with it (2026-12-10)

Recorded in `TODO.md` the same day: each of the 22 rows carries a note that starts with "Check sweep 2026-12-10 (D35)".

| Group | Rows | What happened |
|---|---|---|
| Checked that day, passed | A3, A3a, A3b, A3s, D12 (the measured parts), 22 (the hourly job's part), the two anomaly follow-ups 1 and 7, the v37.21 ice check (warm water) | closed, or the checked part closed |
| Already answered by earlier checks | D5, 19 (offline, refresh after a deploy), A1 (offline), A4a (phone layout, a live capped card), A9 | closed, or the answered part closed |
| Needs the owner's own device | 20, D13 (a) (d) (e) (f), D17, A3h, and the leftover parts of 19 and A1 | moved to the list "Looks only the owner can do" in `TODO.md` |
| Waits for a real event | D7, A3d (the three rare outcomes), 21, and the leftover parts of 22, A4a, D12, the creek colours and the ice check in cold water | moved to the list "When it happens" in `TODO.md` |

**The checker's findings.**
1. The shared copy of the river data was not reused on a second request: noted in row D12, not settled. Only the function log in Netlify could settle it.
2. The daily delete of old log rows has no second try: noted in rows A3b and A3c. It matters for the delete test the owner agreed to (A3c): if the 03:00 UTC run is slow, the dummy row stays for a day and the look has to be repeated.
3. The size of the saved copy in the browser (2.7 million characters): it belongs to row S1, which the owner kept open as one of three rows about speed and loading.
4. Row D12 was out of date: its note now says which parts were answered when.
5. `commit` is empty in every log row: known (A3j), closed by the owner's list as not pursuing.

**The saved files.** The checker kept the live site's answers of that day in this folder (the page, its headers, the four data sets as received, compressed, with their headers) and `inspect.py`, which unpacks them. They are public river readings and the public page.

**What the sweep could not do.** No browser was available, so nothing on a screen was looked at. The plan limits at Netlify and Supabase were not read.
