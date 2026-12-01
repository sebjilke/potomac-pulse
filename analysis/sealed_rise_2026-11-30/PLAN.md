# Plan: opening the sealed rise of 28 to 29 November 2026

**Version 2, written 2026-11-30, 17:55 UTC (12:55 PM Eastern), after the independent audit of version 1 (`PLAN_AUDIT.md`: ready after changes; 0 blockers, 5 major, 14 minor; all taken up, one in part, see section 16). Version 1 is kept as `PLAN_v1.md`.**
**Status: the owner said "ok" to the rule on 2026-12-01 at about 4:10 PM Eastern (21:10 UTC), after the rule was put to him in plain words. Sections 0 to 13 are unchanged since version 2 (commit 50bc3ea, pushed 2026-11-30 18:03 UTC, before anything was pulled). The one pull follows this line.**
Owner's word: "1. open" (2026-11-30, about 10:34 AM Eastern), with the rule written first. His weights: too low and too high count the same, too high slightly worse.
Starting point: `analysis/lf_rule_study_2026-11-28/PLAN.md` section 18. Where this plan differs from that section, section 12 says so.

## 0. What the owner should know first

1. **Nothing ships from this, whatever it shows.** It is one rise, about 49 hourly runs of one night and the day after, and they hang together; they are perhaps two or three separate episodes, not 49 cases. It can show what happened then. It cannot show what the cap does in general. The replay of 2012 to 2026 stays the general evidence.
2. **This rise was not picked at random.** It is opened because the owner's doubt arose on it. A night chosen for the impression it made is an even weaker guide than "one rise" suggests.
3. **Opening uses the rise up.** Once the app's numbers of that night are on a table, the rise cannot count as an unseen case for any later check of any rule (a looser cap, a lower limit, the Edwards Ferry numbers, the half-and-half mix of TODO D20).
4. **Part of it is known already.** The gauge readings up to 01:50 UTC on 29 November were read on the evening of 28 November, Eastern time, and the person who wrote this rule knew them. Only the part after that is read blind. The blind part carries the headline. The sentence for the whole rise is given second and says how much of it was known.
5. **The yardstick is not Great Falls.** There is no gauge there. The yardstick is what Little Falls read when that water arrived, with three clocks for the travel time. If the clock is wrong, the answer moves; the table shows by how much.
6. **The readings are provisional** and USGS may revise them.
7. **The log holds the server's hourly number,** not what a freshly loaded page showed at each minute.

## 1. The question

On the runs of this rise where the 120% cap was holding the card down: was Little Falls later nearer to the capped number (the card) or to the model's number before the cap? And on how many runs did Little Falls later read above the cap, and by how much?

## 2. Windows (fixed on 2026-11-29 in the study's plan, before anything was read; unchanged)

- **Main-stem rise:** the runs whose start time has an hour from `2026-11-28T12` to `2026-11-30T12` UTC (49 runs expected), plus the three runs before (hours 09, 10, 11), which only serve the rise term of Y1.
- **Creek-fed rise, for balance:** the runs with an hour from `2026-11-26T12` to `2026-11-27T18` UTC (31 runs expected), plus the three runs before. Its log rows and its readings were read in full by the creek look. It is shown as a second table and gets **no sentence**.
- A run is named by the hour of its start time (the first 13 characters of `tick`); runs start about one minute past the hour, some a few seconds before it. "The run three hours earlier" is the row whose hour is three hours earlier. If two rows share an hour, the earlier one is used and the other is listed.
- The two windows are never added together.
- If the highest Little Falls reading between 2026-11-28 12:00 and 2026-11-30 18:00 UTC is at or after 2026-11-30 00:00 UTC, the report says that the falling side is not covered. The window is not moved.

## 3. Data: one pull, read-only

**(1) The app's log.** One `SELECT` on `potomac_observations` (`observation_type = 'tick_log'`), run once by the orchestrator through the database tool, for `gauge_id` from `2026-11-26T09:00` to before `2026-11-27T19:00` and from `2026-11-28T09:00` to before `2026-11-30T13:00`. Expected 34 + 52 = 86 rows; a different count is reported, with the missing runs named, and is not a reason to query again. The query is the creek look's (`analysis/creek_look_2026-11-27/data/tick_log_event.sql`) with two more columns: `in.tC` (the water temperature the run used; it sets the exponent of the Edwards Ferry law) and `ef.type` (the app's own choice of law; used only for a reported check). It returns the text, the row count, an MD5 and the length; the text is saved as `data/tick_log_rise.csv` beside the query text, and the MD5 of the saved file must equal the returned one. Columns of the creek look's query that no rule here uses (Point of Rocks, the creeks, the two notes, the app's clock) are read because the query is taken over unchanged; they are shown in no table and get no sentence.

**(2) Public USGS readings.** One script kept in the folder (`data/fetch_rise.py`), run once not before 2026-11-30 20:00 UTC: Little Falls flow (01646500, 00060), Difficult Run flow (01646000, 00060), Edwards Ferry stage (01644148, 00065), from 2026-11-25 00:00 UTC to the time of the request (no end time, as the creek look's script). No key, no custom header, nothing but site numbers, parameter codes and times. The raw answers are saved as received.
- **Source:** the public service `waterservices.usgs.gov/nwis/iv`. **Fallback, fixed now:** if it fails twice (an error or an empty series), the new public service `api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items` without a key, same gauges, parameters and times, converted by the rules of `netlify/functions/shared/usgs-adapter.js`. The report says which service answered.
- **Dry run first:** the script is tried on 2026-11-20 to 2026-11-22, days outside both windows, to see that it fetches and parses. Only then is the real request made. A request that fails may be repeated; one that succeeded is not.
- **Parse:** a value of -999999, a value that is not a number, or a qualifier `Ice` or `Eqp` counts as absent. If a gauge returns more than one series for one parameter, the work stops before any number is computed.
- A run whose yardstick time lies beyond the last reading is listed as "no yardstick".

**Sealed and not used, also after the opening:** every other copy of these days. That is: the files in `analysis/cap_first_principles_2026-11-28/data/raw/followup/` and in `.../check/raw/`; the saved answers in `analysis/forecast_source_check_2026-11-26/samples/` (they hold the official forecast and the last 48 observed readings of Little Falls at each sample time); the forecast archive rows `nws_fc` and every other row type the job wrote from 2026-11-28 13:02 UTC on. Also not used: the app's own scoring and its own clock (`due`, `trv.gf2lf`: a closed dead end).

## 4. Rules of reading (taken over from the audited studies; no new constant)

- **A gauge value at an exact time** is read as the creek look read its event: linear between two readings, a gap of more than 60 minutes is not bridged, nothing beyond the last reading. A Little Falls value counts from 500 to 500,000 cfs.
- **The run:** `t` = the run's own start time; `L` = `in.lf.q`, the Little Falls reading the run held; its age `a` = `t` minus `in.lf.qT`, in hours.
- **The clock** (study specification 3.6): `Qc` = `L` held within 1,400 and 20,000 cfs; `c0 = 98.2 × Qc^-0.3935` hours. Central `c0`, long `1.23 × c0`, short `0.30 × c0`. (About 2.4, 3.0 and 0.7 hours at 12,400 cfs; 2.0, 2.5 and 0.6 from 20,000 cfs up.) **Above 20,000 cfs the clock is held at 2.0 hours.** If the water is faster there, the yardstick is read late: on rising water that raises it, which favours the model's number; on falling water it lowers it, which favours the card.
- **Yardstick 1,** Little Falls later: Little Falls at `t + c`.
- **Yardstick 2,** Little Falls later minus the measured creek: yardstick 1 minus Difficult Run at `t + c - (7.3 / 9.1) × c`. On a main-stem rise the two are expected to lie close together.
- **One set of runs:** a run is counted in a cell only when yardstick 1 is present and in range and yardstick 2 is present and above zero. Runs left out are listed with the reason.
- **Error** of a number `x` against a yardstick `T`: `(x - T) / T × 100`. **Badly off:** 15% or more, either side. Lines of 10% and 25% are shown as two extra rows of counts, with no sentence.
- **Rounding by the analysts:** `floor(x + 0.5)`, the only one they do. `P` is `final.cfs` as logged (a whole number); `N = rnd(corr.unc)`; Y0, Y1, YE, CEF and C125 are each rounded once at the end; `cap` is `ceil.lim` as logged.

## 5. The numbers, per run

| Name | What it is | Source |
|---|---|---|
| P | the card: the server's shown value | `final.cfs` |
| N | the model before the cap | `corr.unc` |
| cap | 120% of the Little Falls reading held | `ceil.lim` |
| capped | the cap was holding | `ceil.bound` is true: the app's own strict comparison on unrounded values, the same as the study's rule; recomputing it from logged values would only add rounding ties |
| Y0 | Little Falls now | `L`, rounded |
| Y1 | Little Falls now plus its rise: `L + max(0, ((L - L3) / 3.0) × (c0 + a))`, with `L3` the reading held by the run three hours earlier; equals Y0 when that run is missing | computed |
| YE | the Edwards Ferry estimate, `L × ρ` | computed |
| CEF | the cap that reads Edwards Ferry, `min(N, 1.2 × L × max(1, ρ))` | computed |
| C125 | `min(N, 1.25 × L)` | computed |
| F0 | `max(P, Y0)` | computed |

**ρ** as in the study: `lag = exp(5.268869 - 0.352907 × ln(Qe))` hours with `Qe` = `L` held within 1,400 and 12,050 cfs; `S1` = Edwards Ferry stage at `t - 0.64 × lag`; `S2` = Edwards Ferry stage at the time of the Little Falls reading minus `lag`; `ρ = (S1 / S2)^k`, `k` = 2.36 when `in.tC` is present and at or below 10, else 2.46. If a stage is missing or outside 2.5 to 20.0 ft, `ρ = 1`. Both stages come from the readings pulled now; they were in hand at the run (at least 4.5 hours old), but a later revision by USGS cannot be told apart.
**The lag is held at 7.05 hours from 12,050 cfs up.** On this rise that is probably too long, so `S1` is read too early and ρ comes out too low on the rising side; YE and CEF are then too low. The study showed two run-on variants for this (`YE_run`, `CEF_run`); they are dropped here, on purpose: no rule reads them.

A run without an estimate (`out` is not `predicted`) is listed and is in no count.

## 6. What is counted

Every count is given per cell: 2 yardsticks × 3 clocks. Every count is given three times: all runs of the main-stem window; the runs **seen before** (section 7); the runs **not seen before**. A count is always written as "k of n hourly runs", never as k cases.

**(a) Where the cap was holding** (capped runs of the one set):
- `A` = runs where the card was nearer to the yardstick than the model's number; `B` = runs where the model's number was nearer; ties apart. On a capped run the card lies below the model's number, so the card is nearer exactly when the yardstick lies below the midpoint of the two.
- **The split that shows where the two numbers really compete:** capped runs with the yardstick at or below the cap (there the card is nearer whatever the model said), and capped runs with the yardstick above the cap, with `A` and `B` among these. The same split once more for the runs on which Little Falls was rising at the run (`L > L3`, known at the run).
- **The four classes at the 15% line, as a description with no sentence:** both within; rescued (the model's number badly off, the card within); spoiled (the model's number within, the card badly off); both badly off; with the side of every miss. The two cannot occur equally easily: rescued needs Little Falls later between 1.04 times the reading held and the model's number divided by 1.15; spoiled needs it at 1.41 times the reading held or more. So these classes can show the cap's gain much more easily than its cost, and no label rests on them.

**(b) Where Little Falls later read above the cap** (all runs of the one set, capped or not): the runs where the yardstick lies above `cap`; the excess of each in percent of the cap; how many lie 5%, 10% and 15% or more above; for each such run whether the cap was holding and what the model's number was. The card is badly low only from 17.6% above the cap on, so the "15% or more above the cap" row is not the same as "badly low". **Fixed sentence:** "At the central clock, against yardstick 1, Little Falls later read above the cap on k of n hourly runs (of them, j not seen before); the largest excess was x% of the cap, at [time]." Then the same for the long and the short clock.

**(c) The table of all numbers:** per run P, N, cap, Y0, Y1, YE, CEF, C125, F0, ρ, the two yardsticks at the three clocks and each number's error. Per number and cell only three counts: within 15%, badly low, badly high. **No average, no ranking, no sentence** for Y0, Y1, YE, CEF, C125 and F0.

The creek-fed window gets (b) and (c) only.

## 7. What was seen before, and how it is marked

- **Gauge readings:** read up to the Little Falls reading of 01:50 UTC on 29 November (the fresh look and its check, on the evening of 28 November Eastern; the check's last pull was at 02:05 UTC on 29 November, its files are in `analysis/cap_first_principles_2026-11-28/check/raw/`). A run is **seen before** in a cell when its yardstick time `t + c` is at or before 2026-11-29 01:50 UTC; otherwise **not seen before**. The mark is per cell: one run can be seen at the short clock and not seen at the long one.
- Difficult Run was seen only to about 21:00 UTC on 28 November. For yardstick 2 the mark by the Little Falls time therefore calls a few runs "seen" whose creek part was not; that errs on the careful side.
- **The app's numbers:** the log up to the run of 13:01 UTC on 28 November (version review) and the run of 20:01 UTC (public payload: before the cap 16,479, cap 14,880, shown 14,880). These three runs of the window are marked.
- **What the check already showed:** at the central clock Little Falls later stayed below the cap for the runs up to about 23:00 UTC and was 0.5 to 3% above it at 23:15 and 23:30; with a slower clock the crossing came about an hour earlier. So for the capped runs before about 23:00 UTC the card is already known to be the nearer number.
- **The first runs "not seen before" were partly foreseeable:** at 01:50 UTC Little Falls read 16,500 cfs and was rising by about 1,600 cfs an hour. For the runs of about 00:00 to 01:00 UTC the central yardstick falls at about 02:15 to 03:15 UTC, which a short extension of what was seen gives roughly.
- **A forecast was known:** the official forecast of 2026-11-26 15:00 UTC had 21,000 cfs at Little Falls for 2026-11-29 12:00 UTC, still rising at its last point (TODO, dated row D24 a).
- **Checked against this session's own record on 2026-11-30** (every call of the orchestrator since 2026-11-28 13:00 UTC; calls only, no results re-read): (1) no database query of any kind after 2026-11-28 13:24 UTC, so no log row and no forecast archive row of the window was read beyond the ones named above; (2) the follow-up files: the orchestrator read the newest one once, at 00:43 UTC on 29 November (readings before 01:50); the five files pulled from 03:02 to 06:35 UTC on 29 November were never opened; (3) the forecast source check ran every four hours through the rise: what was displayed for the Little Falls reach was the name of each series, its number of points and how far ahead it reaches, never a flow; flows were displayed once, on 29 November at 14:13 UTC, for the control reach on the Susquehanna, which says nothing about the Potomac; the saved answers were never opened; (4) the study's third auditor compared readings with USGS only for dates on or before 2026-11-09.
- **Not checkable:** whether a subagent of 28 November saw more than its memo and its check say, and whether the follow-up loop printed anything anywhere after 02:05 UTC. Nothing in the record says so.
- The whole creek-fed window was seen before.

## 8. The rule: which sentence for which counts

Applied to the capped runs of the main-stem window, in each cell, on two sets: the capped runs **not seen before**, and all capped runs.

- **Too few:** fewer than 5 capped runs in the set: no sentence, "too few runs to say". (Five is a floor for a description. It does not guard against one episode deciding the sentence.)
- **One measure, nearer.** With `n` all capped runs of the set in the cell, ties included: **"the cap helped"** when `3 × A >= 2 × n`; **"the cap hurt"** when `3 × B >= 2 × n`; **"no clear difference"** otherwise. Two thirds is a plain majority bar, the same for both sides, fixed here so that one run cannot flip a sentence. It is not tuned to anything.
- **What can come out:** at the central and the long clock all three labels can. At the short clock "the cap hurt" would need Little Falls to rise by well over 20% in about an hour, so that clock is nearly forced toward the cap; it is shown and is not evidence for the cap. The long clock leans toward the model on rising water.
- **The headline** is the label for the runs **not seen before**, at the **central clock**. If yardstick 1 and yardstick 2 carry the same label, that is the sentence: "On the part of this rise that nobody had seen, the cap helped", "... the cap hurt", or "... the cap made no clear difference". If one yardstick says "helped" and the other "hurt": "it depends on whether the creek water is counted". In any other disagreement both labels are given, yardstick 1 first. The labels at the long and the short clock are always given beside it, as "if the water was slower" and "if the water was faster".
- **The sentence for the whole rise** comes second and only with this clause: "of its n capped hourly runs, k had Little Falls later at or below the cap, where the card is the nearer number whatever the model said; of those, j were already known on 28 November."
- **The owner's "too high slightly worse"** is not turned into a number; that would need a constant nobody has fixed. "Nearer" is measured in cfs and treats both sides alike, and the side of every miss is shown.

## 9. Checks

**Stopping:**
1. The saved log file has the MD5 the query returned.
2. The run of hour `2026-11-28T20` reads: `rnd(raw.cfs) = 20541`; `rnd(corr.c) = 4062`; `corr.unc` within 1.0 of 16,479; `in.lf.q = 12400`; `ceil.lim = 14880`; `final.cfs = 14880`; `ceil.bound` true. (The log keeps one decimal; 16,479 is a difference of two rounded figures.)
3. For the rows of the creek-fed window, every column shared with the creek look's file `tick_log_event.csv` is equal.
4. On every run with `out = predicted`: `ceil.bound` is true exactly when `corr.unc > ceil.lim`, except where the two lie within 0.1 of each other (there a disagreement is reported, not stopped); `ceil.lim` lies within 0.05 of `1.2 × in.lf.q`; on capped runs `final.cfs` lies within 1 of `rnd(ceil.lim)`.
5. The two analysts' files are identical byte for byte (decimals written with six places, as in the study). A mismatch stops the work and is investigated; the two are never averaged and neither is picked.

**Reported, not stopping:**
- Little Falls readings that differ from the ones written down on 28 November (23:10 13,400; 23:15 13,500; 23:50 13,900; 29 November 00:45 14,900; 01:50 16,500).
- For every run: Little Falls in the pull at exactly `in.lf.qT` against `in.lf.q`, and Edwards Ferry stage at `in.ef.hT` against `in.ef.h`. A difference means USGS revised the value or it was misread; the newer value is used and the difference is named.
- `ef.type` against the exponent chosen from `in.tC`, where the stage was in range (the log keeps the temperature to one decimal, so 10.04 °C is logged as 10.0).

## 10. Expectations, written before the pull (orchestrator's guesses; the guesses in the last study were mostly wrong)

They lean on what is already known (section 7) and on the replay, so they lean toward the cap.

1. The cap was holding on 10 to 25 of the 49 runs.
2. At the central clock against yardstick 1, Little Falls later read above the cap on 4 to 14 runs, most of them between 23:00 UTC on 28 November and midday on 29 November; the largest excess between 5 and 15%; larger at the long clock.
3. Capped runs not seen before, central clock: the card the nearer number on most, so "the cap helped"; the model's number the nearer one on 1 to 3 runs, in the hours when Little Falls rose fastest. At the long clock "no clear difference".
4. Whole rise, central clock: "the cap helped", with more than half of its capped runs at or below the cap.
5. Classes: spoiled 0 runs at the central clock; rescued several.
6. The card was badly low (15% or more) on 0 to 4 runs at the central clock, on more at the long clock.
7. Creek-fed window: the card too high against yardstick 2 on most of its capped runs.

What would surprise me: "the cap hurt" at the central clock on the part not seen before.

## 11. What each outcome means

| Outcome (headline) | What it means | What follows |
|---|---|---|
| "the cap helped" | On the unseen part of this night the card was mostly the nearer number. In line with the replay's description of capped hours, on one night. | Nothing in the app. |
| "the cap hurt" | On the unseen part of this night the model's number was mostly the nearer one. One night against the replay's record; it does not overturn it. | Nothing in the app from this alone. It is the owner's call whether to have the idea of a cap with a moving centre and a smaller margin written up; any rule would have to be tried on the replay and on rises after 30 November. |
| "no clear difference", "depends", two labels | The night does not settle it either way. | Nothing in the app. |

## 12. What may not be said

- Anything general from this rise: "the cap is right", "the cap is wrong", "the cap costs x%".
- That it is a test of the study's result or of any candidate, or that "the cap helped" confirms the replay. It is a description of one night, with a rule fixed beforehand for its words.
- The whole-rise sentence without its clause (section 8).
- A count as "k cases"; it is "k of n hourly runs of one night".
- A ranking of Y0, Y1, YE, CEF, C125, F0, or "x would have been better", from the table of section 6 (c); a label from the four classes.
- That the yardstick is the flow at Great Falls.
- That the log's number is what the owner saw on his screen at a given minute.
- Any sentence to the owner before the report has been checked by a fresh agent.

**Where this plan differs from section 18 of the study's plan:** that section wanted a table "with no reading and no label"; the owner's "open" was given on "the rule written first", so this plan adds the rule of section 8 and the counts of section 6 (a) and (b). The log query takes two more columns and re-reads the creek-fed rows (already read) so that one file with one set of columns serves both windows. The USGS request has no end time and a named fallback. `YE_run` and `CEF_run` are dropped. Everything else is taken over.

## 13. Not in this plan

- **The scoring under the dated TODO row "First rise above 3,000 cfs since the revision (D24 a)".** It asks a different question (how the learned corrections of the higher flow ranges fit after USGS's revision) and waits on the owner's word. The table of section 6 (c) already shows the card's error run by run in both windows; nothing more of D24 a is done here.
- Any change to the app, any warning on the card, any new rule.
- The hours between the two windows.

## 14. Order of work and roles

1. This plan (orchestrator). 2. Independent audit (Opus, fresh agent), rulings, version 2: done. 3. The owner's short ok to the rule. 4. The one pull (orchestrator; section 3). 5. A short specification (Sonnet), reviewed once (Opus). 6. Two blind analysts (Sonnet; Python `python3 -I`, base R), files compared byte for byte. 7. Third audit (Opus, own program; the readings against USGS by the cross-checks of section 9 and at least 5 readings fetched afresh). 8. Report (orchestrator), checked by a fresh agent (Opus) before any sentence goes to the owner; with one chart of the night (card, model before the cap, cap, Little Falls later). 9. `TODO.md`: the log rows of 28 to 30 November recorded as read (they lie in the period reserved for D20).

## 15. The open points of version 1

All seven were answered by the audit (`PLAN_AUDIT.md`, "Answers to the plan's seven open points") and are settled by the rulings below.

## 16. Rulings on the audit of version 1 (`PLAN_AUDIT.md`): all 19 taken up, one in part

| Finding | Ruling | Where |
|---|---|---|
| F1 (major) the second measure can in practice only favour the cap | **Accepted.** The label rests on "nearer" alone; "mixed" and the margin of 2 are gone; the four classes stay as a description with their two thresholds stated | 6 (a), 8 |
| F2 (major) the whole-rise sentence is largely settled beforehand | **Accepted.** The headline is the part not seen before, in every case; the whole-rise sentence only with a fixed clause; new split by "yardstick at or below the cap / above the cap" and by "Little Falls rising at the run" | 0, 6 (a), 8 |
| F3 (major) earlier exposure not fully declared | **Accepted,** and checked against the session's own record (commands only). Result: no database query after 2026-11-28 13:24 UTC; the five late follow-up files never opened; the forecast source check displayed no flow for the Little Falls reach; its saved answers never opened. The seal now names these copies. Two things stay uncheckable and are said | 3, 7 |
| F4 (major) stopping check 2 could stop on rounding | **Accepted** as worded by the audit | 9 |
| F5 (major) one source, no fallback | **Accepted.** Fallback named, parse rules fixed, a dry run on days outside both windows first | 3 |
| F6 tolerance and scope of check 4 | **Accepted** | 9 |
| F7 `ceil.bound` is the right mark; say why | **Accepted** | 5 |
| F8 one set of runs for both yardsticks | **Accepted** | 4 |
| F9 "depends on the creek water" only for helped against hurt | **Accepted** | 8 |
| F10 integers for two thirds; which numbers are rounded | **Accepted** | 4, 8 |
| F11 runs by the hour of `tick`; two rows in one hour | **Accepted** | 2 |
| F12 four added columns feed nothing | **Accepted.** `in.tT`, `por.est`, `ef.est`, `ef.w` dropped; `ef.type` added for a reported check only | 3, 9 |
| F13 end of the USGS request | **Accepted.** No end time | 3 |
| F14 two cross-checks at the reading times | **Accepted** | 9 |
| F15 fixed words for (b); 17.6% | **Accepted** | 6 (b) |
| F16 the first unseen runs were partly foreseeable | **Accepted in part.** Said in section 7. The optional extra row (unseen runs with a yardstick after 04:50 UTC) is not added: one more split of a handful of runs adds noise and no rule would read it | 7 |
| F17 the two holds said plainly; `YE_run`, `CEF_run` | **Accepted.** Both holds stated; the two variants dropped, said so | 4, 5 |
| F18 four wordings | **Accepted** | 0, 2, 7 |
| F19 the rise was picked for its impression; byte comparison | **Accepted** | 0, 9 |

Also taken from the audit's answers: "in line with the replay's description of capped hours, on one night" (section 11); counts written as "k of n hourly runs" (sections 6 and 12); the minimum of 5 described as a floor, not a guard (section 8).
