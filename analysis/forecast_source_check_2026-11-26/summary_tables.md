<!-- OVERVIEW -->
| What | Count |
|---|---|
| Lines in `source_samples.csv` | 508 |
| Samples | 40 |
| First sample (UTC) | 2026-11-26T21:38:43Z |
| Last sample (UTC) | 2026-12-03T14:13:06Z |
| Days from first to last | 6.7 |
| Samples with an answer for our reach (4512772) | 35 |
| Samples where the request for our reach (4512772) failed | 5 |
| Samples with an answer for the control reach (4710000) | 37 |
| Samples where the request for the control reach (4710000) failed | 3 |
| Samples where the official-forecast request failed | 0 |
| Samples within one hour of the one before | 2 |
| Longest gap between two samples (hours) | 16.0 |
| Gaps longer than 4.5 hours | 5 |

<!-- PRESENCE -->
| Series | Our reach: samples with data | of samples with an answer | Control reach: samples with data | of samples with an answer |
|---|---|---|---|---|
| analysis (current state) | 35 | 35 | 37 | 37 |
| 18-hour series | 29 | 35 | 30 | 37 |
| 10-day series | 9 | 35 | 9 | 37 |
| 10-day blend | 9 | 35 | 8 | 37 |
| 30-day series | 10 | 35 | 10 | 37 |

<!-- COMBINATIONS (our reach) -->
| Which longer series had data | Samples (of 35) |
|---|---|
| 10-day only | 8 |
| 30-day only | 9 |
| both | 1 |
| neither | 17 |

| Longest series with data | Samples (of 35) |
|---|---|
| 30-day series (about 710 h) | 10 |
| 10-day series or blend (about 230 h) | 8 |
| 18-hour series (about 15 h) | 11 |
| nothing ahead of now (analysis only) | 6 |

Samples where the 10-day series and the 10-day blend were not both there or both empty: 0.

<!-- BY_HOUR (our reach) -->
| Sample taken in the hour (UTC) | Samples with an answer | analysis | 18-hour | 10-day | 10-day blend | 30-day |
|---|---|---|---|---|---|---|
| 02 | 4 | 4 | 3 | 3 | 3 | 0 |
| 03 | 1 | 1 | 0 | 0 | 0 | 0 |
| 06 | 3 | 3 | 0 | 0 | 0 | 0 |
| 08 | 1 | 1 | 1 | 1 | 1 | 0 |
| 10 | 4 | 4 | 4 | 0 | 0 | 3 |
| 11 | 1 | 1 | 1 | 0 | 0 | 0 |
| 14 | 6 | 6 | 5 | 4 | 4 | 0 |
| 18 | 6 | 6 | 6 | 0 | 0 | 0 |
| 21 | 2 | 2 | 2 | 0 | 0 | 2 |
| 22 | 7 | 7 | 7 | 1 | 1 | 5 |

<!-- RUNS (our reach) -->
| Series | Samples with data | Different model runs among them | Model runs seen, by their hour (UTC): count of samples | Age of the run when sampled, hours (least to most) | Hours ahead of its last point (least to most) | Parts (least to most) |
|---|---|---|---|---|---|---|
| analysis (current state) | 35 | 30 | 04: 1, 05: 3, 06: 1, 07: 1, 09: 5, 10: 1, 13: 5, 14: 1, 17: 7, 18: 2, 20: 8 | 4.3 to 10.4 | -7.4 to -1.3 | 1 to 1 |
| 18-hour series | 29 | 27 | 06: 1, 07: 3, 08: 1, 09: 1, 11: 4, 12: 1, 15: 5, 16: 1, 19: 7, 20: 2, 23: 3 | 2.3 to 3.2 | 14.8 to 15.7 | 1 to 1 |
| 10-day series | 9 | 9 | 00: 1, 06: 4, 12: 1, 18: 3 | 8.2 to 10.2 | 195.4 to 231.8 | 2 to 7 |
| 10-day blend | 9 | 9 | 00: 1, 06: 4, 12: 1, 18: 3 | 8.2 to 10.2 | 229.8 to 231.8 | 1 to 1 |
| 30-day series | 10 | 8 | 00: 3, 12: 7 | 9.6 to 10.2 | 709.8 to 710.4 | 5 to 5 |

<!-- AGE (our reach) -->
| Sample (UTC) | Newest analysis value, hours old | 18-hour series |
|---|---|---|
| 27 Nov 02:13 | 3.2 | there |
| 28 Nov 02:25 | 3.4 | empty |
| 28 Nov 06:23 | 7.4 | empty |
| 29 Nov 02:13 | 3.2 | there |
| 29 Nov 06:13 | 7.2 | empty |
| 30 Nov 03:40 | 4.7 | empty |
| 1 Dec 14:24 | 2.4 | empty |
| 3 Dec 02:13 | 3.2 | there |
| 3 Dec 06:13 | 7.2 | empty |

Newest analysis value more than 3.0 hours old: 8 of 35 samples. Least 1.3, most 7.4 hours old.
18-hour series empty: 6 of 35 samples.

<!-- NIGHT (our reach) -->
| Sample (UTC) | Analysis run it showed (UTC) | Newest analysis value, hours old | 18-hour series |
|---|---|---|---|
| 27 Nov 02:13 | 26 Nov 20:00 | 3.2 | there |
| 28 Nov 02:25 | 27 Nov 20:00 | 3.4 | empty |
| 28 Nov 06:23 | 27 Nov 20:00 | 7.4 | empty |
| 29 Nov 02:13 | 28 Nov 20:00 | 3.2 | there |
| 29 Nov 06:13 | 28 Nov 20:00 | 7.2 | empty |
| 30 Nov 03:40 | 29 Nov 20:00 | 4.7 | empty |
| 3 Dec 02:13 | 2 Dec 20:00 | 3.2 | there |
| 3 Dec 06:13 | 2 Dec 20:00 | 7.2 | empty |

Samples from 02:00 to before 07:00 UTC: 8. Of them showing the analysis run of 20:00 UTC: 8. Samples outside those hours showing a 20:00 UTC analysis run: 0.
Samples from 03:00 to before 07:00 UTC: 4. Of them with the 18-hour series empty: 4.

<!-- AGREEMENT -->
Samples with an answer for both reaches: 33. Same series with data on both: 32. Different: 1.
- 29 Nov 06:13: differs in short

<!-- FAILED -->
| Sample (UTC) | Reach | Note in the file |
|---|---|---|
| 27 Nov 09:11 | 4512772 | request failed: The read operation timed out |
| 27 Nov 09:11 | 4710000 | request failed: The read operation timed out |
| 27 Nov 12:57 | 4512772 | request failed: The read operation timed out |
| 30 Nov 06:56 | 4512772 | request failed: <urlopen error [Errno 8] nodename nor servname provided, or not known> |
| 1 Dec 02:32 | 4512772 | request failed: The read operation timed out |
| 1 Dec 08:38 | 4710000 | request failed: The read operation timed out |
| 3 Dec 02:13 | 4710000 | request failed: The read operation timed out |
| 3 Dec 14:13 | 4512772 | request failed: The read operation timed out |

<!-- PER_SAMPLE (our reach) -->
| Sample (UTC) | analysis, newest value | 18-hour | 10-day | 10-day blend | 30-day |
|---|---|---|---|---|---|
| 26 Nov 21:38 | 1.6 h old | 15 h | empty | empty | 5 parts, 710 h |
| 26 Nov 21:39 | 1.7 h old | 15 h | empty | empty | 5 parts, 710 h |
| 26 Nov 22:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 27 Nov 02:13 | 3.2 h old | 15 h | 7 parts, 196 to 232 h | 232 h | empty |
| 27 Nov 09:11 | request failed | | | | |
| 27 Nov 12:57 | request failed | | | | |
| 27 Nov 14:13 | 2.2 h old | 15 h | 6 parts, 196 to 232 h | 232 h | empty |
| 27 Nov 18:45 | 1.8 h old | 15 h | empty | empty | empty |
| 27 Nov 22:34 | 1.6 h old | 15 h | empty | empty | empty |
| 28 Nov 02:25 | 3.4 h old | empty | empty | empty | empty |
| 28 Nov 06:23 | 7.4 h old | empty | empty | empty | empty |
| 28 Nov 10:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 28 Nov 14:13 | 2.2 h old | 15 h | 2 parts, 232 h | 232 h | empty |
| 28 Nov 18:13 | 2.2 h old | 15 h | empty | empty | empty |
| 28 Nov 22:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 29 Nov 02:13 | 3.2 h old | 15 h | 4 parts, 196 to 232 h | 232 h | empty |
| 29 Nov 06:13 | 7.2 h old | empty | empty | empty | empty |
| 29 Nov 10:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 29 Nov 14:13 | 2.2 h old | 15 h | 3 parts, 196 to 232 h | 232 h | empty |
| 29 Nov 18:13 | 2.2 h old | 15 h | empty | empty | empty |
| 29 Nov 22:15 | 1.3 h old | 16 h | empty | empty | empty |
| 30 Nov 03:40 | 4.7 h old | empty | empty | empty | empty |
| 30 Nov 06:56 | request failed | | | | |
| 30 Nov 10:48 | 1.8 h old | 15 h | empty | empty | empty |
| 30 Nov 14:39 | 1.7 h old | 15 h | empty | empty | empty |
| 30 Nov 18:13 | 2.2 h old | 15 h | empty | empty | empty |
| 30 Nov 22:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 1 Dec 02:32 | request failed | | | | |
| 1 Dec 08:38 | 1.6 h old | 15 h | 7 parts, 195 to 231 h | 231 h | empty |
| 1 Dec 11:47 | 1.8 h old | 15 h | empty | empty | empty |
| 1 Dec 14:24 | 2.4 h old | empty | empty | empty | empty |
| 1 Dec 18:13 | 2.2 h old | 15 h | empty | empty | empty |
| 1 Dec 22:13 | 2.2 h old | 15 h | 2 parts, 230 h | 230 h | 5 parts, 710 h |
| 2 Dec 14:13 | 2.2 h old | 15 h | 4 parts, 196 h | 232 h | empty |
| 2 Dec 18:13 | 2.2 h old | 15 h | empty | empty | empty |
| 2 Dec 22:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 3 Dec 02:13 | 3.2 h old | 15 h | 7 parts, 196 to 232 h | 232 h | empty |
| 3 Dec 06:13 | 7.2 h old | empty | empty | empty | empty |
| 3 Dec 10:13 | 2.2 h old | 15 h | empty | empty | 5 parts, 710 h |
| 3 Dec 14:13 | request failed | | | | |
