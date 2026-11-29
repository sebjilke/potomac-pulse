# Does the cap make sense? A first-principles look (draft, Part 1 written 2026-11-28 ~21:10 UTC, before reading earlier studies)

## Part 1: from the starting point

### What the cap does
After the model has built its Great Falls number and subtracted the learned correction, the number is cut down to 1.2 x the latest Little Falls reading if it is higher (`applyGFCorrection`, netlify/functions/shared/model.js lines 705-721; `CEILING_RATIO = 1.20`, line 502 and src/model/constants.js line 136). It came in with v28.0. The tech appendix (section 5.6) says why: the Point of Rocks change term plus the Edwards Ferry blend "can overshoot by 200% or more", and 120% was picked over 110% because 110% made rising hours too low on average (-509 cfs vs -61 cfs). The learning never sees the cap; it only changes the shown number.

### The assumption, in one sentence
The flow at Great Falls right now is never more than 20% above what Little Falls read a few minutes ago.

### The physics
- Steady or falling river: Great Falls now is about what Little Falls will read in a few hours, which is at or below what it reads now. The assumption holds, and the cap is a cheap, safe guard against a broken input (a bad upstream reading, ice, a wrong learned correction).
- A rise coming down the main stem, or from creeks that join ABOVE Great Falls (Monocacy, Goose, Broad Run, Seneca): the water passes Great Falls first and Little Falls hours later. Great Falls now equals Little Falls a few hours from now. On a steep rise that is easily 20 to 60% more than Little Falls now. Here the assumption is false by construction, and it is false exactly in the hours that matter most to a paddler.
- A rise from creeks that join BELOW Great Falls (Difficult Run and the small creeks of the gorge): Little Falls goes up, Great Falls does not. Little Falls overstates Great Falls, so the cap gets looser and does no harm.
- The model is wrong: in steady water the cap catches it. On a real rise it cannot tell a model error from a real rise, because both look the same to it: a number well above Little Falls.

So the cap is a rule that is right when the river is quiet and wrong, by design, on the front of every rise from upstream. It ignores the one gauge that sits just above Great Falls and sees the rise first: Edwards Ferry.

### Today's rise (USGS provisional readings, pulled 2026-11-28 21:01 UTC)
A real main-stem wave is coming: Hancock peaked near 20,500 cfs around 04:00 UTC, Shepherdstown was 21,300 at 12:00 and rising, the Shenandoah at Millville 15,800 at 08:00 (data/raw/iv_upstream_flow_P4D.json). Point of Rocks went from 12,200 cfs at 12:00 to 29,800 at 20:00. The rise on 27 November before it was creek-driven (Goose Creek near 4,000 cfs, Monocacy 2,400, Seneca 1,800).

The app at 20:01 UTC (its own pending row, data/raw/app_sync_gf_20261128T2102Z.json): raw estimate 20,541, learned correction -4,062, so 16,479 before the cap; cap 14,880 = 1.2 x 12,400; shown 14,880. Edwards Ferry 7.18 ft at that time; the app's own Edwards Ferry estimate 16,772. Its scoring hour (when it will compare with Little Falls) is 22:57 UTC, 2.9 h later.

Hourly table (computed by me from data/raw/iv_flow_P8D.json and iv_stage_P8D.json; first look, provisional data; EF-implied uses the app's cold-water law 160 x stage^2.36, water 8.4 C):

| UTC 28 Nov | Little Falls | 1.2 x LF (cap) | Edwards Ferry stage | EF-implied | Point of Rocks |
|---|---|---|---|---|---|
| 12:00 | 9,410 | 11,290 | 6.39 ft | 12,620 | 12,200 |
| 14:00 | 10,400 | 12,480 | 6.47 ft | 13,000 | 17,900 |
| 16:00 | 11,400 | 13,680 | 6.58 ft | 13,530 | 22,200 |
| 18:00 | 12,000 | 14,400 | 6.95 ft | 15,350 | 25,500 |
| 19:00 | 12,300 | 14,760 | 7.25 ft | 16,920 | 27,700 |
| 20:00 | 12,500 | 15,000 | 7.52 ft | 18,350 | 29,800 |

(The "18,707 cfs / 4.8 ft" on the card is the Edwards Ferry estimate in cfs and on the Little Falls stage scale. 160 x 7.52^2.36 is about 18,700.)

The check that settles the owner's question is what Little Falls reads between roughly 23:00 UTC tonight and early tomorrow. That table is filled in below (section "Follow-up").

### What the long record says, without the app's model
File: analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv (130,416 hours, Dec 2011 to 9 Nov 2026). Script: scripts/long_record.py, output long_record_results.txt. All computed by me today, first look, not checked by anyone.

- How often does Little Falls itself go above 1.2 x its own last reading within the travel time? Within 4 h: 2.5% of all hours, about 215 hours a year, in about 400 separate rises over 15 years (about 27 a year). Within 6 h: 4.0%. At flows of 25,000 cfs and up the rate within 4 h is 3.9 to 4.0%, within 6 h about 7%. These are exactly the front edges of rises.
- Hours like today's (Little Falls 6,000 to 30,000 cfs, EF-implied at least 1.35 x Little Falls, Edwards Ferry rising 0.10 ft per hour or more, Point of Rocks up 50% in 6 h): 22 past rises (scripts/analogs.py, analogs_results.txt). In 15 of 22 Little Falls was above the cap level within 4 h, in 21 of 22 within 6 h, in 22 of 22 within 8 h. Typical overshoot of the cap after 6 h: 1.1 to 2.7 times.
- Edwards Ferry's law reads LOW, not high, in steady water: EF-implied / Little Falls is 0.86 to 0.93 in every year 2011 to 2026 (median by year, steady hours above 3,000 cfs). So an Edwards Ferry reading 1.5 x Little Falls is not a quirk of the law running hot.
- But Edwards Ferry alone is a weak alarm across all hours: when EF-implied is above 1.2 x Little Falls, Little Falls really rises 20% within 4 h only 8.8% of the time. It needs to be combined with "Edwards Ferry is rising".

### Part 1 conclusion (before reading anything else)
The cap's premise is false on the front of every upstream-driven rise, about 27 times a year, and today is a textbook case. My guess before the follow-up: the owner's instinct is right, and the true Great Falls flow at 20:50 UTC was above 14,880.
