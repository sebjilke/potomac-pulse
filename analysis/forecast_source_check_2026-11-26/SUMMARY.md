# Source check: closing summary (TODO A3r)

Closed on 2026-12-03 on the owner's word. The sampler is stopped. Read-only work; nothing here feeds the app.

**The question (owner, 2026-11-26: "check the source"):** the 48 h card needs a river forecast for Little Falls that reaches 55 to 65 hours ahead, and the official forecast often does not reach that far. The Weather Service's river model lists longer series for the same stretch of river. Are they served, and how regularly?

## The answer

**Served, but not reliably.** In 17 of the 35 samples that got an answer, no series reached further than 16 hours ahead. The samples sit at fixed times of day, so this is a share of the samples, not of the time.

Counted on our reach, in the 35 samples that got an answer:

| What had data | Samples (of 35) |
|---|---|
| The model's current state (analysis) | 35 |
| The 18-hour series | 29 |
| The 10-day series, always together with its blend | 9 |
| The 30-day series | 10 |
| The 10-day and the 30-day series at the same time | 1 |
| Neither of the two longer series | 17 |

| Longest series with data | Samples (of 35) | Reaches about |
|---|---|---|
| 30-day series | 10 | 710 hours |
| 10-day series or its blend | 8 | 230 hours |
| 18-hour series | 11 | 15 to 16 hours |
| Nothing ahead of now | 6 | |

The longer series come and go. They are not missing for our stretch of river alone: the control reach (the Susquehanna at Harrisburg) showed the same series with data in 32 of the 33 samples where both reaches answered (on the three longer series, in all 33).

## What this check can and cannot say

1. **It counted presence, nothing else.** Whether any of these series is any good at Little Falls was not looked at. The flow values in the samples were not read for this summary.
2. **It looked at six points of the day.** The timer ran every four hours, mostly at the same minute (:13 past 02, 06, 10, 14, 18 and 22 UTC). It cannot say how long a series stays visible, or what happens between those times.
3. **It missed samples.** 5 of the 40 requests for our reach failed (4 timed out, 1 could not look up the address), most likely while the laptop was asleep or waking. The README records this for the two of 27 November (at 12:57 only our reach failed, the control reach answered); it was not checked for the other three. The longest gap between two samples was 16.0 hours (1 Dec 22:13 to 2 Dec 14:13 UTC). No sample at all was taken in that gap; it is not counted among the failed requests. Only 5 of the 35 samples with an answer fall in the hours 03 to 09 UTC.
4. **It is one week** (6.7 days, 26 November 21:38 UTC to 3 December 14:13 UTC). The service may behave differently in another week.
5. **The first evening counts three times.** Three samples were taken within 35 minutes on 26 November and show the same model run. Counted by model run, the 30-day series was seen for 8 different runs and the 10-day series for 9.
6. **One request per sample, no second try.** An empty answer may be a passing state of the service.
7. **Clock hour, minute and age of the run cannot be told apart.** The timer ran at :13 past fixed hours, so each hour of the sample goes with one age of the run. In the 6 late samples in the hours where a longer series is usually seen (02 and 14 for the 10-day, 10 and 22 for the 30-day), the series was missing every time, once only 2 minutes after :13. How long a series stays visible, and whether the share would differ at another minute, is not known.

## The pattern in the samples

**When a longer series was there.** The table counts the samples that got an answer, by the hour of the sample.

| Sample taken in the hour (UTC) | Samples | 18-hour | 10-day | 30-day |
|---|---|---|---|---|
| 02 | 4 | 3 | 3 | 0 |
| 03 | 1 | 0 | 0 | 0 |
| 06 | 3 | 0 | 0 | 0 |
| 08 | 1 | 1 | 1 | 0 |
| 10 | 4 | 4 | 0 | 3 |
| 11 | 1 | 1 | 0 | 0 |
| 14 | 6 | 5 | 4 | 0 |
| 18 | 6 | 6 | 0 | 0 |
| 21 | 2 | 2 | 0 | 2 |
| 22 | 7 | 7 | 1 | 5 |

- **The 10-day series** showed up in the samples of the hours 02 and 14 UTC (7 of 10), once at 08:38 and once at 22:13. It carried 2 to 7 parts (the full set is a mean and six members), so it was often incomplete (whether it was still being filled is not known). Its parts end between 195 and 232 hours ahead; the blend ends 230 to 232 hours ahead. The runs seen were those of 00, 06, 12 and 18 UTC.
- **The 30-day series** showed up in the samples of the hours 10, 21 and 22 UTC (10 of 13). It always carried 5 parts (a mean and four members) and ends 710 hours ahead. The runs seen were those of 00 and 12 UTC.
- **A series was seen only when its run was 8 to 10 hours old** (10-day: 8.2 to 10.2 hours; 30-day: 9.6 to 10.2 hours), and not at every such time.
- **In the samples of the hour 18 UTC there was never a longer series** (0 of 6).

My reading, not established: each run of a longer series is visible for a short while some 8 to 10 hours after it starts, and the answer is empty the rest of the time. For it: three samples that ran 11 to 26 minutes later than usual in the hours 02 and 14 (28 Nov 02:25, 30 Nov 14:39, 1 Dec 14:24) found no 10-day series, while all 7 samples at :13 past those hours found it. The 30-day series was also missing in its three late samples (27 Nov 22:34, 29 Nov 22:15, 30 Nov 10:48), while all 8 samples at :13 in the hours 10 and 22 found it. Another possible reading: two of the three late samples in the hours 02 and 14 also had the 18-hour series empty, so the service may answer empty for some minutes after an update. Against a pure effect of the minute: three samples at other minutes did find a longer series (26 Nov 21:38 and 21:39, 1 Dec 08:38). All of this is thin, and the timer was not built to measure it.

**A gap on every night that was sampled.** In all 8 samples taken from 02:00 to before 07:00 UTC, the model's current state was still its run of 20:00 UTC, and no sample outside those hours showed a 20:00 run. In all 4 samples from 03:00 to before 07:00 UTC the 18-hour series was empty and the newest value of the current state was 4.7 to 7.4 hours old. So in the one sample of each of the four nights with a sample in those hours (28, 29 and 30 November, 3 December), the service offered nothing ahead of now. The other three nights have no sample in those hours. The empty sample of 3 December 06:13 UTC fits this gap.

The 18-hour series was empty in 6 samples: the 4 above, 28 Nov 02:25 and 1 Dec 14:24 UTC.

**The official forecast.** The request for the official Little Falls forecast, the one the app uses, got an answer in all 40 samples. What it held is in the raw files under `samples/`, not in the table, and was not read for this summary.

## What follows

- **Nothing for the app.** The app uses none of these series, and no series reaching 55 to 65 hours ahead was there in every sample; in 17 of 35 none was there at all.
- **TODO A3r keeps its recommendation:** no patch on the 48 h card; measure first how much worse the card is in the hours where it holds the last value (in the comparison of TODO D26, not before about 22 December 2026, owner's call).
- **Not done, and not proposed here:** judging how good the 10-day series is. That would need the runs to be kept (a job that asks often enough to catch them) and then scored against the river over weeks with at least one rise. In the first look of 26 November (README, point 3) the 30-day series stayed between 2,500 and 3,000 cfs for the 62 hours in which the official forecast expected a rise to 21,000 cfs. Little Falls then reached 33,000 cfs on 29 November, some hours after those 62 hours (`analysis/sealed_rise_2026-11-30/REPORT.md`). That is one run on one day, not a study.

## How this summary was checked

A fresh checker recounted the table with its own program before the summary went to the owner: about 139 numbers, none wrong, and all 80 lines of `sample_presence.csv` agree. It made 13 findings on wording and limits; all were taken up. Its report and what was changed are in `SUMMARY_CHECK.md`; its program is in `check/`.

## Files

| File | What it is |
|---|---|
| `check_source.py` | One run takes one sample (three plain requests, no key). |
| `source_samples.csv` | 508 data lines plus a header: one per part of a series with data, one per empty series, one per failed request; 40 samples. MD5 at closing: 63a7d0cc544bbb251f8c95c25a3200db. |
| `samples/` | 75 raw files: for each sample the official forecast (40), and the answer for our reach when it came (35). Not opened for this summary. |
| `summarize_samples.py` | Builds the two files below from `source_samples.csv`. It drops the two flow columns when it reads the file. |
| `sample_presence.csv` | One line per sample and reach: which series had data, how far ahead, which run, how old. |
| `summary_tables.md` | All counts quoted here, plus one line per sample. |
| `SUMMARY_CHECK.md` | The recount by a fresh checker, with what was changed after it. |
| `check/` | The checker's own program (`recount.py`) and its output. |
| `README.md` | How the check started and what was found on the first two days. |
