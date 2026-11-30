# Plan: opening the sealed rise of 28 to 29 November 2026

**Version 1, written 2026-11-30, 17:42 UTC (12:42 PM Eastern), before anything of the rise is read.**
**Status: awaits the independent audit, then the owner's short ok. Nothing is pulled before both.**
Owner's word: "1. open" (2026-11-30, about 10:34 AM Eastern), with the rule written first. His weights: too low and too high count the same, too high slightly worse.
Starting point: `analysis/lf_rule_study_2026-11-28/PLAN.md` section 18. Where this plan differs from that section, this plan says so (section 12).

## 0. What the owner should know first

1. **Nothing ships from this, whatever it shows.** It is one rise, about 49 hourly runs that hang together. It can show what happened on that night. It cannot show what the cap does in general. The replay of 2012 to 2026 stays the general evidence.
2. **Opening uses the rise up.** Once the app's numbers of that night are on a table, the rise cannot count as an unseen case for any later check of any rule (a looser cap, a lower limit, the Edwards Ferry numbers, the half-and-half mix of TODO D20).
3. **Part of it is known already.** The gauge readings up to 01:50 UTC on 29 November were read on 28 November, and the person who wrote this rule knew them. Only the part after that is read blind. Both parts are shown, and the blind part gets its own sentence.
4. **The yardstick is not Great Falls.** There is no gauge there. The yardstick is what Little Falls read when that water arrived, with three clocks for the travel time. If the clock is wrong, the answer moves; the table shows by how much.
5. **The readings are provisional** and USGS may revise them.
6. **The log holds the server's hourly number,** not what a freshly loaded page showed at each minute.

## 1. The question

On the runs of this rise where the 120% cap was holding the card down: was Little Falls later nearer to the capped number (the card) or to the model's number before the cap? And on how many runs did Little Falls later read above the cap, and by how much?

## 2. Windows (fixed on 2026-11-29 in the study's plan, before anything was read; unchanged)

- **Main-stem rise:** the app's hourly runs from 2026-11-28 12:00 UTC to 2026-11-30 12:00 UTC (49 runs expected), plus the three runs before (09:01, 10:01, 11:01 UTC), which only serve the rise term of Y1.
- **Creek-fed rise, for balance:** the runs from 2026-11-26 12:00 UTC to 2026-11-27 18:00 UTC (31 runs expected), plus the three runs before. Its log rows and its readings were read in full by the creek look. It is shown as a second table and gets **no sentence**.
- The two windows are never added together.
- If the highest Little Falls reading of the pull lies less than 12 hours before 2026-11-30 12:00 UTC, the report says that the falling side is not covered. The window is not moved.

## 3. Data: one pull, read-only

**(1) The app's log.** One `SELECT` on `potomac_observations` (`observation_type = 'tick_log'`), run once by the orchestrator through the database tool, for `gauge_id` from `2026-11-26T09:00` to before `2026-11-27T19:00` and from `2026-11-28T09:00` to before `2026-11-30T13:00`. Expected 34 + 52 = 86 rows; a different count is reported, with the missing runs named, and is not a reason to query again. The query is the creek look's (`analysis/creek_look_2026-11-27/data/tick_log_event.sql`) with five more columns: `in.tC`, `in.tT` (water temperature and its time), `por.est`, `ef.est`, `ef.w`. It returns the text, the row count, an MD5 and the length; the text is saved as `data/tick_log_rise.csv` beside the query text, and the MD5 of the saved file must equal the returned one.

**(2) Public USGS readings.** One script kept in the folder (`data/fetch_rise.py`), run once not before 2026-11-30 20:00 UTC: Little Falls flow (01646500, 00060), Difficult Run flow (01646000, 00060), Edwards Ferry stage (01644148, 00065), from 2026-11-25 00:00 UTC to 2026-11-30 18:00 UTC, from the public service (`waterservices.usgs.gov/nwis/iv`), no key, no custom header, nothing but site numbers, parameter codes and the two times. The raw answers are saved as received. A request that fails may be repeated; one that succeeded is not.

**Not used:** the files in `analysis/cap_first_principles_2026-11-28/data/raw/followup/` (older copies of the same readings; they stay unread), the app's own scoring and its own clock (`due`, `trv.gf2lf`: a closed dead end, shown as a column only), the forecast archive.

## 4. Rules of reading (taken over from the audited studies; no new constant)

- **A gauge value at an exact time** is read as the creek look read its event: linear between two readings, a gap of more than 60 minutes is not bridged, nothing beyond the last reading. A Little Falls value counts from 500 to 500,000 cfs.
- **The run:** `t` = the run's own start time; `L` = `in.lf.q`, the Little Falls reading the run held; its age `a` = `t` minus `in.lf.qT`, in hours.
- **The clock** (study specification 3.6): `Qc` = `L` held within 1,400 and 20,000 cfs; `c0 = 98.2 × Qc^-0.3935` hours. Central `c0`, long `1.23 × c0`, short `0.30 × c0`. (About 2.4, 3.0 and 0.7 hours at 12,400 cfs; 2.0, 2.5 and 0.6 from 20,000 cfs up.)
- **Yardstick 1,** Little Falls later: Little Falls at `t + c`.
- **Yardstick 2,** Little Falls later minus the measured creek: yardstick 1 minus Difficult Run at `t + c - (7.3 / 9.1) × c`; used only when above zero. On a main-stem rise the two are expected to lie close together.
- **Error** of a number `x` against a yardstick `T`: `(x - T) / T × 100`. **Badly off:** 15% or more, either side. Lines of 10% and 25% are shown as two extra rows of counts, with no sentence.
- **Rounding:** `floor(x + 0.5)`, the only rounding.

## 5. The numbers, per run

| Name | What it is | Source |
|---|---|---|
| P | the card: the server's shown value | `final.cfs` |
| N | the model before the cap | `corr.unc` |
| cap | 120% of the Little Falls reading held | `ceil.lim` |
| capped | the cap was holding | `ceil.bound` is true (the app's own flag) |
| Y0 | Little Falls now | `L`, rounded |
| Y1 | Little Falls now plus its rise: `L + max(0, ((L - L3) / 3.0) × (c0 + a))`, with `L3` the reading held by the run three hours earlier; equals Y0 when that run is missing | computed |
| YE | the Edwards Ferry estimate, `L × ρ` | computed |
| CEF | the cap that reads Edwards Ferry, `min(N, 1.2 × L × max(1, ρ))` | computed |
| C125 | `min(N, 1.25 × L)` | computed |
| F0 | `max(P, Y0)` | computed |

**ρ** as in the study: `lag = exp(5.268869 - 0.352907 × ln(Qe))` hours with `Qe` = `L` held within 1,400 and 12,050 cfs (7.05 hours from 12,050 cfs up); `S1` = Edwards Ferry stage at `t - 0.64 × lag`; `S2` = Edwards Ferry stage at the time of the Little Falls reading minus `lag`; `ρ = (S1 / S2)^k`, `k` = 2.36 when `in.tC` is present and at or below 10, else 2.46. If a stage is missing or outside 2.5 to 20.0 ft, `ρ = 1`. Both stages come from the readings pulled now; they were in hand at the run (at least 4.5 hours old), but a later revision by USGS cannot be told apart.

A run without an estimate (`out` is not `predicted`) is listed and is in no count.

## 6. What is counted

Every count is given per cell: 2 yardsticks × 3 clocks. Every count is given three times: all runs of the main-stem window; the runs **seen before** (section 7); the runs **not seen before**.

**(a) Where the cap was holding** (capped runs with a yardstick in hand):
- `A` = runs where the card was nearer to the yardstick than the model's number; `B` = runs where the model's number was nearer; ties apart.
- The four classes at the 15% line: both within; **rescued** (the model's number badly off, the card within); **spoiled** (the model's number within, the card badly off); both badly off. For every badly-off number the side is shown (too low or too high).

**(b) Where Little Falls later read above the cap** (all runs with a yardstick, capped or not): the runs where the yardstick lies above `cap`; the excess of each in percent of the cap; how many lie 5%, 10% and 15% or more above; for each such run whether the cap was holding and what the model's number was.

**(c) The table of all numbers:** per run P, N, cap, Y0, Y1, YE, CEF, C125, F0, ρ, the two yardsticks at the three clocks and each number's error. Per number and cell only three counts: within 15%, badly low, badly high. **No average, no ranking, no sentence** for Y0, Y1, YE, CEF, C125 and F0.

The creek-fed window gets (b) and (c) only.

## 7. What was seen before, and how it is marked

- **Gauge readings:** read up to the Little Falls reading of 01:50 UTC on 29 November (fresh look and its check, 28 November). A run is **seen before** in a cell when its yardstick time `t + c` is at or before 2026-11-29 01:50 UTC; otherwise **not seen before**.
- **The app's numbers:** the log up to the run of 13:01 UTC on 28 November (version review) and the run of 20:01 UTC (public payload: before the cap 16,479, cap 14,880, shown 14,880). These three runs of the window are marked.
- What the check of 28 November already showed: at the central clock Little Falls later stayed below the cap for the runs up to about 23:00 UTC and was 0.5 to 3% above it at 23:15 and 23:30; with a slower clock the crossing came about an hour earlier. So for the capped runs before about 23:00 UTC the card is already known to be the nearer number, whatever the model said.
- The whole creek-fed window was seen before.

## 8. The rule: which sentence for which counts

Applied to the capped runs of the main-stem window, in each cell, twice: on all capped runs, and on the capped runs not seen before.

- **Too few:** fewer than 5 capped runs with a yardstick in the set: no sentence, "too few runs to say".
- **Measure 1, nearer:** favours the cap when `A` is at least two thirds of the capped runs; favours the model when `B` is at least two thirds; otherwise even.
- **Measure 2, classes:** favours the cap when rescued minus spoiled is 2 or more; favours the model when spoiled minus rescued is 2 or more; otherwise even.
- **Label of the cell:** "the cap helped" when one measure favours the cap and the other does not favour the model; "the cap hurt" when one favours the model and the other does not favour the cap; "no clear difference" when both are even; "mixed" when they point opposite ways.
- **The sentence** is set at the **central clock**. If yardstick 1 and yardstick 2 carry the same label, that label is the sentence: "On this rise the cap helped", "On this rise the cap hurt", "On this rise the cap made no clear difference", or "mixed". If they differ: "it depends on whether the creek water is counted". The labels at the long and the short clock are always given beside it, as "if the water was slower" and "if the water was faster".
- **The short clock cannot go against the cap** in practice: Little Falls would have to rise by more than 20% in about an hour. It is shown; it is not evidence for the cap.
- **Two thirds and the margin of 2** are plain conventions fixed here so that one run cannot flip a sentence. They are not tuned to anything.
- **The owner's "too high slightly worse"** is not turned into a number; that would need a constant nobody has fixed. Too low and too high count the same in the classes, and the side of every miss is shown.

Both sentences go to the owner: the one for the whole rise (partly known beforehand) and the one for the part nobody had seen. If they differ, both are said, the blind one first.

## 9. Checks that stop the work

1. The saved log file has the MD5 the query returned.
2. The run of 2026-11-28 20:01 UTC reads: model before the correction 20,541; correction 4,062; before the cap 16,479; Little Falls 12,400; cap 14,880; shown 14,880; cap holding.
3. For the rows of the creek-fed window, every column shared with the creek look's file `tick_log_event.csv` is equal.
4. `ceil.bound` agrees with `N > cap` on every run; `cap` equals `1.2 × L` to the rounding.
5. The two analysts' files are identical byte for byte.

Reported, not stopping: Little Falls readings of 28 November that differ from the ones written down on that day (23:10 13,400; 23:15 13,500; 23:50 13,900; 29 November 00:45 14,900; 01:50 16,500). A difference means USGS revised; the newer value is used and the difference is named.

## 10. Expectations, written before the pull (orchestrator's guesses; the guesses in the last study were mostly wrong)

They lean on what is already known (section 7) and on the replay, so they lean toward the cap.

1. The cap was holding on 10 to 25 of the 49 runs.
2. At the central clock against yardstick 1, Little Falls later read above the cap on 4 to 14 runs, most of them between 23:00 UTC on 28 November and midday on 29 November; the largest excess between 5 and 15%; larger at the long clock.
3. On the capped runs the card was the nearer number on at least two thirds at the central clock.
4. Spoiled: 0 to 3 runs. Rescued: at least as many as spoiled.
5. The card was badly low (15% or more) on 0 to 4 runs at the central clock, on more at the long clock.
6. Sentence at the central clock: "the cap helped", for the whole rise. For the part not seen before I have no firm guess; "mixed" or "the cap hurt" there would not surprise me, because that part holds the hours in which Little Falls was rising fastest.
7. Creek-fed window: the card too high against yardstick 2 on most of its capped runs.

What would surprise me: the cap spoiling more runs than it rescued at the central clock over the whole rise.

## 11. What each outcome means

| Outcome | What it means | What follows |
|---|---|---|
| "the cap helped" | On this night the cap moved the card toward what Little Falls read later. In line with the replay. | Nothing in the app. |
| "the cap hurt" | On this night the card would have been nearer without the cap. One rise against the replay's record; it does not overturn it. | Nothing in the app from this alone. It is the owner's call whether to have the idea of a cap with a moving centre and a smaller margin written up; any rule would have to be tried on the replay and on rises after 30 November. |
| "mixed", "no clear difference", "depends" | The night does not settle it either way. | Nothing in the app. |

## 12. What may not be said

- Anything general from this rise: "the cap is right", "the cap is wrong", "the cap costs x%".
- That it is a test of the study's result or of any candidate. It is a description of one night, with a rule fixed beforehand for its words.
- A ranking of Y0, Y1, YE, CEF, C125, F0, or "x would have been better", from the table of section 6 (c).
- That the yardstick is the flow at Great Falls.
- That the log's number is what the owner saw on his screen at a given minute.
- Any sentence to the owner before the report has been checked by a fresh agent.

**Where this plan differs from section 18 of the study's plan:** that section wanted a table "with no reading and no label"; the owner's "open" was given on "the rule written first", so this plan adds the rule of section 8 and the counts of section 6 (a) and (b). The log query takes five more columns and re-reads the creek-fed rows (already read) so that one file with one set of columns serves both windows. Everything else is taken over.

## 13. Not in this plan

- **The scoring under the dated TODO row "First rise above 3,000 cfs since the revision (D24 a)".** It asks a different question (how the learned corrections of the higher flow ranges fit after USGS's revision) and waits on the owner's word. The table of section 6 (c) already shows the card's error run by run in both windows; nothing more of D24 a is done here.
- Any change to the app, any warning on the card, any new rule.
- The hours between the two windows.

## 14. Order of work and roles

1. This plan (orchestrator). 2. Independent audit (Opus, fresh agent), rulings, version 2. 3. The owner's short ok to the rule. 4. The one pull (orchestrator; section 3). 5. A short specification (Sonnet), reviewed once (Opus). 6. Two blind analysts (Sonnet; Python `python3 -I`, base R), files compared byte for byte. 7. Third audit (Opus, own program, at least 5 readings against USGS). 8. Report (orchestrator), checked by a fresh agent (Opus) before any sentence goes to the owner; with one chart of the night (card, model before the cap, cap, Little Falls later). 9. `TODO.md`: the log rows of 28 to 30 November recorded as read (they lie in the period reserved for D20).

## 15. Open points for the auditor

1. Is the rule of section 8 fair in both directions, and can each sentence come out? Are "two thirds" and "2 or more" defensible, or is there a plainer rule?
2. Should the sentence rest on the runs not seen before alone?
3. Is setting the sentence at the central clock right, given that the short clock is nearly forced?
4. Is `ceil.bound` the right mark of "the cap was holding", or should it be recomputed?
5. Is anything read that need not be read, or anything missing that would force a second pull?
6. Does the seen-before mark (yardstick time at or before 01:50 UTC on 29 November) catch everything that was seen?
7. Is the plan honest about what one rise can show?
