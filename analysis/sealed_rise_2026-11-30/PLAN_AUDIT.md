# Audit of PLAN.md version 1: opening the sealed rise of 28 to 29 November 2026

Auditor: independent, fresh agent (Opus). Written 2026-11-30. Documents and code only. No sealed file was opened, no database was queried, no network was used. The only `tick_log` export read is `analysis/creek_look_2026-11-27/data/tick_log_event.csv`. I listed the file names in `analysis/cap_first_principles_2026-11-28/data/raw/followup/` and the folder dates of `analysis/` with `ls`. I opened no file in either place, and nothing under `analysis/forecast_source_check_2026-11-26/`.

## Verdict

**READY AFTER CHANGES.** The formulas match the audited specification. The windows, row counts and log field names are right. The rule of section 8 leans toward the cap in a way the plan does not state. The whole-rise sentence is largely settled by readings already seen. Two stopping checks can halt the work for harmless rounding. One source of earlier exposure is not declared. All four are fixable on paper before the pull.

Count: 0 BLOCKER, 5 MAJOR, 14 MINOR.

---

## Findings, most serious first

### F1. MAJOR. Measure 2 can in practice only favour the cap, so the label scheme leans toward "the cap helped"

**What is wrong.** On a capped run the card is P = 1.2 x L and the model's number is N > P. Work out the four classes at the 15% line:

- **Rescued** (N badly off, P within): needs `1.0435 L < T < N / 1.15`. P is within only when T lies between P/1.15 = 1.0435 L and P/0.85 = 1.4118 L.
- **Spoiled** (N within, P badly off): P cannot be badly high while N is within, because N > P. So P must be badly low: `T >= P / 0.85 = 1.4118 L`. Little Falls must read at least 41% above the reading the run held, within the reading's age plus the clock. That is about 2.7 hours at the central clock and 3.4 hours at the long clock.

Worked example from what is already known (CHECK.md section 2): Little Falls went from 14,900 (00:45) to 16,500 (01:50), about 11% an hour. Over 2.7 hours that compounds to about 1.32 x L, so not spoiled. Over 3.4 hours it is about 1.41 x L, only just at the line. So "spoiled" can occur, if at all, only at the long clock and only in the steepest hour or two of the rise. "Rescued", in contrast, happens on every capped run where the model overshot by 15% or more and Little Falls rose at least 4.4%. The 20:01 run is one: T is about 13,000 to 13,300, P is +12 to +14% (within) and N is +24 to +27% (badly off).

Now combine this with the labels of section 8. "The cap helped" can come from Measure 1 alone, or from Measure 2 alone when Measure 1 is even. "The cap hurt" can in practice come only from Measure 1, and then only if Measure 2 is even. If the model was nearer on two thirds of runs but the model also overshot badly on two runs where the card was within, the label is "mixed", not "hurt". The scheme is not symmetric in what it can produce. A "margin of 2" does not scale either: 2 rescued runs out of 20 capped runs is enough to turn "no clear difference" into "the cap helped".

**Change.** Set the label on Measure 1 alone:

- "the cap helped" when A >= two thirds;
- "the cap hurt" when B >= two thirds;
- "no clear difference" otherwise.

Keep the four classes as a description row with no label. Write beside it the two thresholds in plain words: "rescued needs Little Falls later between 1.04 and N/1.15 times the reading held; spoiled needs it 1.41 times or more". If the owner wants a second measure, it must be one that can fall either way. One option is the count of runs on which each number's absolute error is the smaller one. That is Measure 1 again, which shows that a second measure adds little here. Section 8 should then say in one line which outcomes are reachable and which are nearly forced, as the study's plan did in its section 8 table.

### F2. MAJOR. The whole-rise sentence is mostly settled before the pull, and Measure 1's structure needs to be shown

**What is wrong.** On a capped run the card is nearer exactly when `T < (P + N) / 2`. That midpoint always lies above the cap. So every capped run on which Little Falls later stayed at or below the cap counts for the card automatically, whatever N was.

CHECK.md section 2 already shows T below the cap at the central clock for every estimate time up to about 23:00 UTC. Every capped run of the falling side counts the same way, because there T < L < cap. Section 7 of the plan admits the first part. Section 8 still gives the whole-rise sentence equal standing and, when the two sentences agree, leads with it. With 12 window runs seen at the central clock (12:01 to 23:01) and a falling side of at least 12 hours inside the window, the whole-rise Measure 1 could reach two thirds for the card even if the model was nearer on most rising runs after midnight.

**Change.**
1. The sentence for the part not seen before is the headline in every case, not only when the two differ.
2. The whole-rise sentence may be given only with a fixed clause: "of its n capped runs, k had Little Falls later at or below the cap, where the card is nearer by construction; of those, j were already known on 28 November."
3. Add one description count per cell: capped runs with T at or below the cap, and capped runs with T above the cap. Among the second group, give A and B. Those runs are where the two numbers really compete. Show this split also by "Little Falls rising at the run" (L > L3, known at the run). That way the automatic falling-side runs cannot carry the sentence unseen.

### F3. MAJOR. Earlier exposure is not fully declared: the forecast-source folder, the forecast archive rows, and the follow-up loop

**What is wrong.** Section 7 lists only the gauge readings up to 01:50 and three log runs. But:

- (a) `analysis/forecast_source_check_2026-11-26/` was modified on 2026-11-30 at 09:39 Eastern (14:39 UTC), after the rise. By the brief I was given, its samples hold readings of those days. If they include Weather Service river products for Little Falls, these normally carry an observed series beside the forecast. Then readings of the rise after 01:50, or the forecast crest, may already have been in front of the plan's author. I could not open the folder.
- (b) The forecast archive rows `nws_fc` (v39.15) copy, for every run, the Little Falls flow and time, the Point of Rocks flow and the model's estimate, rounded as `tick_log` rounds them (CLAUDE.md, v39.15). They are a second copy of sealed app numbers. The seal in TODO.md names only `tick_log`. The plan does not say whether any `nws_fc` row of 28 to 30 November has been read.
- (c) The follow-up loop kept writing after the check's last pull at 02:05 UTC. File names show pulls at 03:02, 03:32, 04:19, 04:49 and 06:35 UTC on 29 November. The plan says they "stay unread". It does not say whether the loop printed anything (for example the newest reading) into a session the author saw.
- (d) `analysis/cap_first_principles_2026-11-28/check/raw/` holds the check's own three pulls (to 02:05 UTC). These are the source of the "seen up to 01:50" readings. The plan's data and "not used" lists do not name them.

**Change.** Section 7 gets four more lines. They say what `forecast_source_check_2026-11-26` holds for 28 to 30 November and who read it. They say whether any `nws_fc` row of the window was read. They say whether the follow-up loop showed any output after 02:05 UTC. They name `check/raw/` as the source of the seen readings. If (a) or (b) turn out to be "seen", move the seen cut-off to match, or state that the "not seen before" part is not blind. Section 0 point 3 must then be reworded.

### F4. MAJOR. Stopping check 2 can stop the work for harmless rounding

**What is wrong.** The log stores `raw.cfs`, `corr.c` and `corr.unc` with one decimal (`logNum(x)` with `d = 1`, `scheduled-update.js` 2390 to 2394, 2865 to 2866). The figures 20,541 and 4,062 are the payload's `Math.round` values (`scheduled-update.js` 1112 to 1114). The 16,479 is CHECK.md's subtraction of those two rounded figures, not a value the app stored. The true `corr.unc` lies anywhere in (16,478, 16,480). So the logged value can be 16,478.6 or 16,480.3, and a literal "before the cap 16,479" check would stop.

**Change.** Write check 2 as: `rnd(raw.cfs) = 20541`; `rnd(corr.c) = 4062`; `abs(corr.unc - 16479) < 1.0`; `in.lf.q = 12400`; `ceil.lim = 14880.0`; `final.cfs = 14880`; `ceil.bound = true`.

### F5. MAJOR. The pull has one source and no fallback, so a failed old service forces an unplanned second look

**What is wrong.** Section 3 (2) names only `waterservices.usgs.gov/nwis/iv`. The app itself has moved to the new service (v39.11 to v39.13). If the old service answers with an error or an empty series at 20:00 UTC, "may be repeated" does not help. The orchestrator would then have to choose a new source with the rise's rows already on disk.

**Change.** Name a fallback now: the new service at `api.waterdata.usgs.gov`, without a key, same sites, parameters and times, run only if the old service fails twice. Fix how its answer is converted, for example with the same adapter rules as `netlify/functions/shared/usgs-adapter.js`. Also fix the parse:

- a value of -999999, a non-numeric value, or a qualifier `Ice` or `Eqp` counts as absent;
- if a site returns more than one series for one parameter, the work stops before any number is computed.

### F6. MINOR. Stopping check 4 needs a tolerance and a scope

`ceil.bound` is set on unrounded numbers (`correctedFinal > lfCFS * CEILING_RATIO`, `shared/model.js` 711 to 716). N and cap are then logged to 0.1. A run with `corr.unc` within 0.05 of the cap would make "ceil.bound agrees with N > cap" fail for no reason. Runs whose `out` is not `predicted` have null fields.

**Change.** "On every run with `out = predicted`: `ceil.bound` is true exactly when `corr.unc > ceil.lim`, except when `abs(corr.unc - ceil.lim) <= 0.1`, where a disagreement is reported, not stopped. `abs(ceil.lim - 1.2 x in.lf.q) <= 0.05`. On capped runs `final.cfs = rnd(ceil.lim)` within 1." On the 64 rows of `tick_log_event.csv` this check passes as written (my own run: 0 mismatches, 20 capped).

### F7. MINOR. `ceil.bound` is the right mark of "capped" (open point 4), but say why

It is the app's own strict comparison on unrounded values, identical to the specification's `u > 1.2 x L` (ANALYSIS_SPEC 3.7). Recomputing from logged values would only add rounding ties. Keep it, with F6's check.

### F8. MINOR. Use one set of runs for both yardsticks

The study's plan (section 2, "one set of hours", audit finding 1) requires both yardsticks present on every hour. Section 6 (a) here says "capped runs with a yardstick in hand", which lets the two yardsticks count different runs. **Change:** a run is counted in a cell only when yardstick 1 is present and in range, and yardstick 2 is present and above zero. Runs left out are listed with the reason.

### F9. MINOR. When the two yardsticks give different labels, "it depends on whether the creek water is counted" is not always true

If one says "no clear difference" and the other "mixed", the creek is not the reason. **Change:** use the "depends" sentence only when one yardstick says "helped" and the other "hurt". In every other disagreement give both labels, yardstick 1 first.

### F10. MINOR. Closing the definitions of Measure 1 and the counts

- Define "two thirds" in integers: `3 x A >= 2 x n`, where n counts every capped run in the cell, ties included.
- State which numbers are rounded. Following the specification: `N = rnd(corr.unc)`, `Y0`, `Y1`, `YE`, `CEF`, `C125` each `rnd(...)`; `P = final.cfs` as logged.
- "floor(x + 0.5) is the only rounding" is not literally true, since the server has already rounded P and logged N to 0.1. Say "the only rounding done by the analysts".

### F11. MINOR. Define runs by the hour key of `tick`, and say what happens with two rows in one hour

In `tick_log_event.csv` runs start between xx:00:57 and xx:01:07 (6 of 64 at xx:00). "Runs from 12:00 to 12:00 UTC, 49 runs" holds only if runs are counted by hour: the run of 30 November 12:00:58 or 12:01 lies after 12:00. **Change:**

- A run belongs to the window when the hour of its `tick` (characters 0 to 13) is from `2026-11-28T12` to `2026-11-30T12`.
- "The run three hours earlier" is the row whose `tick` hour is three hours earlier.
- If two rows share an hour, the earlier `tick` is used and the other is listed.

The query bounds as written handle :00:5x starts correctly.

### F12. MINOR. Columns read that no rule uses

Of the five added columns, only `in.tC` feeds a number (the exponent k). `in.tT`, `por.est`, `ef.est` and `ef.w` feed nothing in sections 4 to 8. Reading them invites unplanned remarks on the model's parts ("the Edwards Ferry part was right"). **Change:** drop the four, or list them as "read, shown in no table, no sentence". Consider adding `ef.type` (the app's own choice of law). Use it only as a reported check that k matches the app where the stage was in range: `in.tC` is logged to 0.1, so a temperature of 10.04 °C would be logged as 10.0.

### F13. MINOR. Make the end of the USGS request safe in the worst case

The latest yardstick needed is the run of 30 November 12:0x plus the long clock. At the clock's floor (1,400 cfs) that is 6.98 hours, so up to about 19:00 UTC, beyond the request's end at 18:00. This binds only if Little Falls is below about 2,080 cfs at that time, which is unlikely after this rise but not ruled out by the plan. **Change:** end the request at 20:00 UTC, or leave the end out as the creek look's `fetch_event.py` did. Runs whose yardstick lies beyond the last reading are listed as "no yardstick". The start (25 November 00:00) is enough: the earliest stage needed is the creek window's S2, at about 25 November 20:00 UTC at the longest lag of 15.1 hours plus a one-hour reading age.

### F14. MINOR. Two reported cross-checks that cost nothing and catch revisions and misreadings

For every run:

- Little Falls in the pull at exactly `in.lf.qT` against `in.lf.q`;
- Edwards Ferry stage at `in.ef.hT` against `in.ef.h` (both already in the query).

A difference means USGS revised the value, or the analyst misread it. Report it; do not stop. This also covers the third audit's "readings against USGS" without a second fetch.

### F15. MINOR. Section 6 (b) answers the owner's own complaint but has no fixed words

"Little Falls later above the cap" is the direct form of "the cap held the card too low". Without a template the report can word it freely. **Change:** fix the sentence now: "At the central clock, against yardstick 1, Little Falls later read above the cap on k of n runs (of them, j not seen before); the largest excess was x% of the cap, at [time]." Then give the long and the short clock beside it. Note in the table that the card is badly low only when T is at least 17.6% above the cap (P/0.85), so the "15% or more above the cap" row is not the same as "badly low".

### F16. MINOR. The first runs "not seen before" were partly predictable

At 01:50 Little Falls was 16,500 and rising about 1,600 cfs an hour (CHECK.md section 2). For the runs of about 00:01 to 01:01, the central yardstick falls at about 02:15 to 03:15. A short extrapolation from what was seen gives it roughly. **Change:** say so in section 7. Optionally add a description row for the unseen runs with yardstick time after 04:50 UTC (3 hours past the last seen reading). It gets no sentence.

### F17. MINOR. Clock and lag holds on this rise, said plainly

- Above 20,000 cfs the clock is held at 2.0 hours. If the water is faster at higher flow, the yardstick is read late. That raises T on the rising side, which favours the model, and lowers it on the falling side, which favours the card.
- The Edwards Ferry lag is held at 12,050 cfs (7.05 hours). On this rise it is probably too long, so S1 is read too early and ρ is too low on the rising side. That makes YE and CEF too low. The study showed `YE_run` and `CEF_run` for exactly this. This plan drops them without saying so.

**Change:** one line each in section 4. Either add `YE_run` and `CEF_run` as table columns or state that they are dropped.

### F18. MINOR. Wording that two analysts could read differently

- Section 2: "If the highest Little Falls reading of the pull lies less than 12 hours before 2026-11-30 12:00 UTC". The pull also holds the creek window, and "less than" does not cover a crest after 12:00. **Change:** "If the highest Little Falls reading between 2026-11-28 12:00 and 2026-11-30 18:00 UTC is at or after 2026-11-30 00:00 UTC".
- Section 0 point 3 and section 7: "read on 28 November". In UTC the check was written at 02:33 UTC on 29 November (CHECK.md file time 21:33 Eastern). Say "28 November, Eastern (to 02:05 UTC on 29 November)".
- Section 7: the mark is per cell, so one run can be seen at the short clock and unseen at the long one. Say so explicitly.
- Yardstick 2 also reads Difficult Run. Difficult Run was seen only to about 21:00 UTC on 28 November (`iv_flow_P8D.json`; the follow-up and check pulls hold no Difficult Run). The mark by Little Falls time is therefore slightly conservative for yardstick 2. That is acceptable; say so.

### F19. MINOR. Section 0 should add that this rise was not picked at random

The rise is opened because the owner's doubt arose on it. Whatever the result, it describes a night chosen for its impression, so it is even weaker as a guide than "one rise" suggests. One sentence in section 0.

A related point on stopping check 5: byte-identical files can fail on a last-digit difference in `pow` or `exp` output. The specification should fix the number format (%.6f, as the study did) and say that a mismatch stops the work and is investigated, never averaged. That is what CLAUDE.md asks.

---

## Answers to the plan's seven open points

1. **Fair in both directions?** Not as written (F1). Measure 1 is symmetric: the card is nearer exactly when T is below the midpoint of card and model. Every label can come out of it at the central and long clocks. At the short clock "the cap hurt" needs a rise of more than 20% in about 1.2 hours, so that label is nearly forced toward the cap, as section 8 says. Measure 2 is one-sided: spoiled needs T >= 1.41 x L. Combined as written, the labels lean toward the cap. Two thirds is a defensible, plain majority bar, symmetric between A and B. The "margin of 2" does not scale with n and should go with Measure 2. The plainer rule is Measure 1 alone. Neither measure leans toward the model.
2. **Sentence on the unseen runs alone?** Yes, as the headline (F2). The whole-rise sentence may stand beside it only with the fixed clause that says how much of it was known.
3. **Central clock?** Yes. The short clock is nearly forced toward the cap and the long clock leans toward the model on rising water. The central clock is the study's main line. Keep the long and short labels beside it as written.
4. **`ceil.bound`?** Keep it, with the tolerance and scope of F6 (F7).
5. **Read too much or too little?** Four of the five added columns are unused (F12). Nothing needed for the rules is missing from the log query. Stopping check 2 needs `raw.cfs`, `corr.c`, `corr.unc`, `in.lf.q`, `ceil.lim`, `final.cfs` and `ceil.bound`, and all are in. The USGS request has no fallback (F5) and an end that is tight only at very low flow (F13). The row counts 34 + 52 = 86 are right. The query bounds handle runs that start at xx:00:57.
6. **Does the seen mark catch everything?** Not certainly (F3). The forecast-source folder changed on 30 November, the `nws_fc` rows, the loop's output and `check/raw/` are not accounted for. The yardstick-time rule is right for the Little Falls readings. It is slightly conservative for yardstick 2. It does not cover the partial predictability of the first unseen runs (F16).
7. **Honest about one rise?** Largely yes. Sections 0, 11 and 12 forbid anything general and tie "the cap hurt" to nothing in the app. Gaps:
   - the rise was picked for the impression it made (F19);
   - the whole-rise sentence is largely known (F2);
   - "the cap helped" must not be told to the owner as confirming the replay without the clause of F2;
   - section 11's "in line with the replay" should read "in line with the replay's description of capped hours, on one night".

## On the owner's weights (question 8)

Respected. The rule weighs a too-low and a too-high miss the same, as the owner allowed. "Nearer" is in cfs and so symmetric. The 15% line in percent of the yardstick is very slightly more lenient to a low card than to a high one: a low card is badly off at a ratio of 1.176, a high one at 1.15. That small tilt follows the owner's "too high slightly worse". Not turning that remark into a constant is right.

## On dependence and the minimum of 5 (question 3)

The plan claims no test and no interval, so it does not overclaim from counts as such. Hourly runs of one night are perhaps two or three independent episodes. "k of n runs" must be written as "k of n hourly runs of one night", never as k cases. The minimum of 5 is a sensible floor for a description. It is not a guard against one episode deciding the sentence, so do not describe it as one. The section 8 line "so that one run cannot flip a sentence" is fine as it stands.

---

## Facts in the plan checked against code and documents

| Fact in the plan | Verdict | Source |
|---|---|---|
| `final.cfs` = server's shown value | RIGHT | `scheduled-update.js` 2868 (`logNum(pred.predictedCFS, 0)`); 1112 (`Math.round(correctedFinal)`) |
| `corr.unc` = model before the cap | RIGHT, logged to 0.1 cfs | 2866; trace 1092 (`correctedFinalUnclipped`) |
| `ceil.lim` = 120% of the Little Falls reading held | RIGHT, logged to 0.1 | 2867; 1093 (`lf.q * CEILING_RATIO`); `CEILING_RATIO = 1.20` at `shared/model.js` 502 |
| `ceil.bound` = cap holding | RIGHT, strict `>` on unrounded values | 1094; `shared/model.js` 711 to 716 |
| `in.lf.q`, `in.lf.qT` | RIGHT; the same `lf.q` the cap uses | 2832, 1093 |
| `in.tC`, `in.tT` = water temperature and its time | RIGHT; Point of Rocks 01638500, the value the app used | 2843 to 2844; 306 to 307; 3401 to 3407 |
| `por.est`, `ef.est`, `ef.w` | RIGHT as field names | 2859 to 2863 |
| `out` (`predicted`) | RIGHT; every one of the 64 creek-file rows is `predicted` | 2818; `tick_log_event.csv` |
| k = 2.36 when temperature present and <= 10, else 2.46 | RIGHT (logging rounds to 0.1, F12) | `scheduled-update.js` 1043; `EF_MODEL.coldMaxTemp` 10 |
| Stage range 2.5 to 20.0 ft, else ρ = 1 | RIGHT | `shared/model.js` 103 to 104; ANALYSIS_SPEC 3.8 and 3.9 |
| Clock `98.2 x Qc^-0.3935`, Qc within 1,400 and 20,000; long 1.23, short 0.30 | RIGHT | ANALYSIS_SPEC 3.6 |
| About 2.4 / 3.0 / 0.7 h at 12,400; 2.0 / 2.5 / 0.6 at 20,000 | RIGHT (2.41, 2.96, 0.72; 1.99, 2.45, 0.60) | my arithmetic |
| Lag `exp(5.268869 - 0.352907 ln Qe)`, Qe within 1,400 and 12,050; 7.05 h above | RIGHT (7.047) | ANALYSIS_SPEC 3.8 |
| S1 at t - 0.64 lag; S2 at reading time minus lag | RIGHT (= t - a - lag) | ANALYSIS_SPEC 3.9 |
| Stages at least 4.5 h old | RIGHT (0.64 x 7.047 = 4.51) | ANALYSIS_SPEC 3.9 |
| Y1 formula with c0 + a, L3 from 3 h earlier, Y1 = Y0 when missing | RIGHT | ANALYSIS_SPEC 4.3 row 4 |
| Yardstick 2 = T1 minus Difficult Run at t + c - (7.3/9.1) c, only above zero | RIGHT | ANALYSIS_SPEC 4.2 |
| YE, CEF, C125, F0 | RIGHT (rounding not stated, F10) | ANALYSIS_SPEC 4.3, 4.5 |
| Error formula, 15% line, 10% and 25% rows | RIGHT | ANALYSIS_SPEC 3.7 |
| Event reading rule (linear, gap over 60 min not bridged, nothing beyond last reading) | RIGHT; the 500 to 500,000 range is added from 3.5, which is fine | creek look ANALYSIS_SPEC 2.4 |
| Query = creek look's plus five columns | RIGHT; the creek query already holds `raw_cfs`, `corr_c`, `corr_unc`, `ceil_lim`, `ceil_bound`, `final_cfs`, `out`, `in.lf`, `in.ef` | `tick_log_event.sql` |
| 34 + 52 = 86 rows | RIGHT | my count by hour |
| Creek file covers the creek window in full | RIGHT; 64 rows, 2026-11-25 12:01 to 2026-11-28 03:01, no hour missing | `tick_log_event.csv` |
| 20:01 run: 20,541; 4,062; 16,479; 12,400; 14,880; 14,880; holding | RIGHT as payload figures; 16,479 is a difference of rounded values (F4) | CHECK.md section 2 |
| Readings 23:10 13,400; 23:15 13,500; 23:50 13,900; 00:45 14,900; 01:50 16,500 | RIGHT | CHECK.md section 2 |
| LF later below the cap to about 23:00, 0.5 to 3% above at 23:15 and 23:30; about an hour earlier on the slower clock | RIGHT (1.005, 1.03; 45% clock 1.01 at 22:15) | CHECK.md section 2 table |
| Seen: log to 13:01, run of 20:01; readings to 01:50 | RIGHT as far as the documents go; incomplete (F3) | MEMO.md, CHECK.md, `data/raw/README.md`, study PLAN section 18 |
| "Three runs of the window are marked" (12:01, 13:01, 20:01) | RIGHT | study PLAN section 18 |
| Windows unchanged from section 18 | RIGHT | study PLAN section 18 |
| Short clock "cannot go against the cap" | RIGHT in substance (needs more than 20% in about 1.2 h including reading age) | arithmetic |
| Replay results leaned on (cap does its job; nothing general from one rise) | RIGHT | REPORT.md sections 0, 3.2, 5; RESULTS_AUDIT.md section 6 |

## What I could not check, and why

- What `analysis/forecast_source_check_2026-11-26/` holds for 28 to 30 November and who read it: sealed for me.
- Whether any `nws_fc` or `tick_log` row of the window was read by anyone after 13:01 on 28 November: no database access.
- Whether the follow-up loop printed readings after 02:05 UTC into a session: not documented.
- Whether the old USGS service still answers, and whether Little Falls returns one series: no network.
- The real counts of capped runs, seen and unseen, and so how close the whole-rise sentence is to forced: that needs the sealed log.
- Whether `tick_log` rows of the window are complete (log write failures, `log_health`): needs the database.
