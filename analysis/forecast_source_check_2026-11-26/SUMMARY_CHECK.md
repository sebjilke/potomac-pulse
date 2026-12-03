# Check of the closing summary (source check, TODO A3r)

Part 1 is the report of a fresh checker (2026-12-03), saved unchanged from the session record. It checked the first version of `SUMMARY.md`. Part 2 is what was changed after it.

## Part 1: the checker's report

PASS AFTER CORRECTIONS

My own recount agrees with every number in SUMMARY.md. It also agrees with summary_tables.md and with all 80 lines of sample_presence.csv: no line missing, no extra line, no mismatch. None of the findings below is a wrong number. They are wording that claims more than the counts carry, a reading presented as fact, a missing limit, and one file in the Files table that does not exist.

## Findings

**F1. Headline and limits: the share of "about half" comes from the sampling schedule and leaves out a missing limit (wording claims too much; the most serious finding).**
- SUMMARY says: "In about half of the samples nothing reached further than 15 hours."
- Recount: 17 of 35 answered samples (11 with the 18-hour series as the longest, 6 with nothing ahead). That is 49%.
- The data say the share depends on the minute at which the timer ran:
  - All 7 samples at :13 past hours 02 and 14 had the 10-day series. All 3 late samples in those hours had none.
  - The same holds for the 30-day series, which SUMMARY does not mention. All 8 samples at :13 past hours 10 and 22 had it. The 3 late samples did not: 27 Nov 22:34, 29 Nov 22:15 and 30 Nov 10:48.
  - The 29 Nov 22:15 sample was only 2 minutes late and still found nothing.
- So "half of the samples" is not half of the time. A timer at a different minute could give a very different share.
- Proposed headline: "Served, but not reliably. In 17 of the 35 samples that got an answer, no series reached further than about 16 hours ahead. The samples sit at fixed times of day, so this is a share of the samples, not of the time."
- Proposed new limit 7: "Clock hour, minute and age of the run cannot be told apart. The timer ran at :13 past fixed hours, so each hour of the sample goes with one age of the run. In the 6 late samples in the hours where a longer series is usually seen (02, 14 for the 10-day; 10, 22 for the 30-day), the series was missing every time, once only 2 minutes after :13. How long a series stays visible, and whether the share would differ at another minute, is not known."

**F2. "The answer: No." (wording)**
- The question asks "Are they served, and how regularly?" The data show they are served: 19 of 35 answered samples had the 10-day or the 30-day series.
- Proposed first words: "**Served, but not reliably.**"

**F3. "My reading, not established" paragraph leaves out evidence on both sides (wording, medium).**
- The paragraph does not say that the 30-day series also missed all 3 of its late samples (supports the reading).
- It does not say that 2 of the 3 late 10-day samples (28 Nov 02:25, 1 Dec 14:24) also had the 18-hour series empty. That points to a second possible explanation: the service may answer empty for a few minutes after about :20.
- Proposed added sentence: "The 30-day series was also missing in its three late samples (27 Nov 22:34, 29 Nov 22:15, 30 Nov 10:48), while all 8 samples at :13 in hours 10 and 22 found it. Two of the three late samples in hours 02 and 14 also had the 18-hour series empty, so an empty answer for some minutes after the hour's update is another possible reading."

**F4. "A gap every night." (wording claims too much)**
- Only 4 of the 7 nights had a sample between 03:00 and before 07:00 UTC. The nights of 27 Nov, 1 Dec and 2 Dec have none: failures at 30 Nov 06:56 and 1 Dec 02:32, and nothing at all on 2 Dec before 14:13.
- "On each of the four nights ... the service offered nothing ahead of now at all" rests on one sample per night.
- Proposed heading: "**A gap on every night that was sampled.**"
- Proposed sentence: "So in the one sample of each of the four nights with a sample in those hours (28, 29 and 30 November, 3 December), the service offered nothing ahead of now."

**F5. "What follows": "none of them can be read live at the hour it is needed" (wording claims too much)**
- The 18-hour series was there in 29 of 35 samples, and the longer series were there in some samples.
- What the data support is that no series reaching 55 to 65 hours was there in every sample.
- Proposed: "The app uses none of these series, and no series reaching 55 to 65 hours ahead was there in every sample; in 17 of 35 none was there at all."

**F6. 10-day bullet: "so it was often caught half filled" (a reading stated as fact; minor)**
- Recount: 2 to 7 parts. 4 of the 9 samples carried fewer than 4 parts (2, 2, 3, 3).
- That the service was still filling the series is an inference; the counts show only the number of parts.
- Proposed: "so it was often incomplete (whether still being filled is not known)."

**F7. Limit 3 rests on a README statement that the CSV contradicts in part (minor).**
- "That was established for the two of 27 November only" depends on README, which says the samples of 27 Nov 09:11 and 12:57 "both carry request failed ... for the two river-model requests."
- The CSV shows that at 12:57 only our reach failed. The control reach answered.
- The sleep itself cannot be checked from the files (no pmset log here).
- Proposed: "...most likely while the laptop was asleep or waking; README records this for the two of 27 November (at 12:57 only our reach failed, the control reach answered); it was not checked for the other three."

**F8. Limit 3: missed samples are under-stated (minor).**
- Besides the 5 failed requests, the timer did not run at all for 16 hours (1 Dec 22:13 to 2 Dec 14:13, about three runs). Five gaps between samples are longer than 4.5 hours.
- Proposed addition after the gap sentence: "No sample at all was taken in that gap; it is not counted among the failed requests."

**F9. Files table: `SUMMARY_CHECK.md` is listed but does not exist (wrong reference, minor).**
- Correction: remove the row, or add it only once that file is written.

**F10. Files table: "508 lines, one per series per sample" (minor).**
- The file has 508 data lines plus a header (509 in all).
- The lines are one per part of a series with data, one per empty series and one per failed request (8 failure lines). So "per series per sample" is not exact.
- Proposed: "508 data lines plus a header: one per part of a series with data, one per empty series, one per failed request; 40 samples."

**F11. Table 2 and the 15-hour figure (minor).**
- The 18-hour series ended 14.8 to 15.7 hours ahead, shown as "16 h" for 29 Nov 22:15 in summary_tables.md.
- Proposed: "about 15 hours" in the headline, or "15 to 16 hours" in table 2.

**F12. "The empty sample of 3 December 06:13 UTC, which looked like a stall when it came in" (cannot be checked; minor).**
- The data support "fits this nightly gap": run of 20:00, newest value 7.2 hours old, 18-hour series empty.
- "Looked like a stall" refers to the session and is not in any file.

**F13. Control reach sentence (minor, an addition, not an error).**
- 32 of 33 is correct. The one difference (29 Nov 06:13) is the 18-hour series only. On the three longer series the two reaches agree in 33 of 33.
- Proposed: "...showed the same series with data in 32 of the 33 samples where both reaches answered (on the three longer series, in all 33)."

**summarize_samples.py (point D): no fault that changes a quoted number.**
- The failed-request rule (series column empty) is correct and also catches "answer is not JSON".
- The hour boundaries are correct (02:00 to before 07:00; 03:00 to before 07:00).
- No line is dropped: every reach in the file is 4512772 or 4710000, and there are no BRKM2 lines.
- It drops the two flow columns on load and never opens `samples/`.
- One weakness with no effect on any number: "longest series" and "10-day only" test only `mediumRange`, not the blend. A sample with the blend alone would be counted as "18-hour". That never happened on our reach. On the control reach, one sample had the 10-day series without its blend (9 against 8).
- "5 of 35 in hours 03 to 09" is not printed by the script. It follows from its by-hour table (1 + 3 + 1).

**Cross-references (point E), all supported.**
- README point 3: 2,500 to 3,000 cfs, 62 hours, 21,000 cfs.
- REPORT.md: highest Little Falls reading 33,000 cfs, 12:45 to 14:05 UTC on 29 Nov. That is about 8 hours after 62 hours from the 15:00 UTC issue, so "some hours after" holds.
- TODO line 233: "needs 55 to 65 h of forecast", and the recommendation "no patch on the card; measure first ... in the D26 comparison".
- TODO line 327: D26 "not before about 2026-12-22; owner's call".
- No reach series (`reaches/`, `mediumRange`, `longRange`) appears in `src/` or `netlify/`, so "the app uses none of these series" is supported.

## Numbers checked

| Group | Checked | Agree | Disagree |
|---|---|---|---|
| Two tables under "The answer" | 14 | 14 | 0 |
| 32 of 33 | 2 | 2 | 0 |
| The six limits (counts, gap and times, 6.7 days, first and last time, 35 minutes, 8 and 9 runs, 03 to 09) | 18 | 18 | 0 |
| By-hour table | 50 | 50 | 0 |
| 10-day and 30-day bullets, run ages, hour 18 | 22 | 22 | 0 |
| Late samples, "7 at :13", 11 to 26 minutes | 6 | 6 | 0 |
| Nightly gap (8, 4, ages 4.7 to 7.4, four dates) and the 6 empty 18-hour samples | 12 | 12 | 0 |
| Official forecast 40 of 40 | 1 | 1 | 0 |
| Files: 508 lines, 40 samples, MD5, 75 / 40 / 35 raw files | 6 | 6 | 0 |
| Cross-references (55 to 65 h, 22 Dec, 2,500, 3,000, 62 h, 21,000, 33,000 and its date) | 8 | 8 | 0 |
| **Total** | **about 139** | **139** | **0** |

The MD5 matches (63a7d0cc544bbb251f8c95c25a3200db). The raw files were counted by name pattern only: 40 `*_BRKM2_official.json`, 35 `*_reach4512772.json`, nothing else.

## Not checked, and why
- Whether the flow values or `samples/` were left unread when SUMMARY was written: that is about past actions. The script does neither.
- What the official-forecast answers contain: answering would mean opening `samples/`.
- That the laptop was asleep at the failures: there is no pmset log in the folder.
- "Looked like a stall when it came in": refers to the session.
- README point 3's flow numbers themselves: they come from a hand observation that is not in the CSV, and the flow columns were not to be read.

## Files I wrote (in `/Users/sebjilke/Desktop/PotomacPulse/analysis/forecast_source_check_2026-11-26/check/`)
- `recount.py`: my own recount, written from scratch with the standard library and run with `python3 -I`. It drops `first_flow` and `last_flow` on load and does not open `samples/`.
- `recount_output.txt`: its full output, including the line-by-line comparison with `sample_presence.csv`.

No existing file was changed. No network request and no git command was made.

## Part 2: what was changed after the check (2026-12-03)

No number was wrong, so no number changed. All 13 findings were taken up.

| Finding | Ruling | What changed in `SUMMARY.md` |
|---|---|---|
| F1 | accepted | The headline now gives the count (17 of 35) and says it is a share of the samples, not of the time. New limit 7, in the checker's words. |
| F2 | accepted | The answer starts "Served, but not reliably." and no longer "No." |
| F3 | accepted | The paragraph "My reading, not established" now names the three late samples of the 30-day series, the 8 samples at :13 that found it, and the second possible reading (an empty answer for some minutes after an update). |
| F4 | accepted | Heading "A gap on every night that was sampled"; the sentence now says one sample on each of four nights, and that the other three nights have no sample in those hours. |
| F5 | accepted | "What follows" now says that no series reaching 55 to 65 hours ahead was there in every sample, and that in 17 of 35 none was there at all. |
| F6 | accepted | "often incomplete (whether it was still being filled is not known)". |
| F7 | accepted | Limit 3 now says what the README records for 27 November, that at 12:57 only our reach failed, and that the other three failures were not checked. A note on this was added to the README. |
| F8 | accepted | Limit 3 now says that no sample at all was taken in the 16-hour gap. |
| F9 | accepted | This file is the one that was missing. The Files table also lists `check/`. |
| F10 | accepted | The Files table now describes the lines of `source_samples.csv` exactly. |
| F11 | accepted | "16 hours" in the headline, "15 to 16 hours" in the second table. |
| F12 | accepted | The sentence now reads "The empty sample of 3 December 06:13 UTC fits this gap." |
| F13 | accepted | Added "(on the three longer series, in all 33)". |

**Added after the check and not seen by the checker.** One sentence in the paragraph "My reading, not established": "Against a pure effect of the minute: three samples at other minutes did find a longer series (26 Nov 21:38 and 21:39, 1 Dec 08:38)." It can be read off the per-sample table in `summary_tables.md`. Also new: the section "How this summary was checked".

**Not changed.** The weakness the checker found in `summarize_samples.py` (the two tables of combinations test the 10-day series and not its blend) changes no number: on our reach the two were always there together. The program was left as it is.
