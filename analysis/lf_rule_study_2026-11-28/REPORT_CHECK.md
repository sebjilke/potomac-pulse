# Check of REPORT.md (the Little Falls rule study, 2026-11-29)

Independent checker. I had no part in the study or in the report. I checked `REPORT.md` against the fifteen result files in `py/` (the copies in `r/` are identical byte for byte; I compared all fifteen with `cmp`), `RESULTS_AUDIT.md` section 6, `PLAN.md` version 4 (sections 0, 7, 9, 11, 12) and `ANALYSIS_SPEC.md` version 1.3 (section 13, and the column meanings of sections 6, 7, 8, 11). The SHA-256 of `ANALYSIS_SPEC.md` matches the one in the report. Nothing was re-run. Nothing sealed was opened.

## 1. Verdict

**HOLDS WITH CORRECTIONS.** Every number in the report matches its row, rounding included. Every label is quoted exactly. The answer (today's cap stays on this record; the Edwards Ferry cap is closed in this form; no candidate qualified; the rule is closed) follows the plan's section 11. The corrections are about what the report says around the numbers, and about limits it leaves out:

1. Section 0, line 6 calls the sealed rise of 28 to 29 November "the first real test". The plan says the only real test is a later check on rises from the app's own log, and nothing general may come from that one rise.
2. Section 3.1, last paragraph: it mixes two measures without naming them, calls the hours "where Edwards Ferry signals a front" (these hours only need a ratio above 1; "front" is the plan's name for a ratio of 1.10 or more), and it leaves out the count the R6 rule says the table must give (hours on which today's card was already badly high).
3. Section 3.2, last paragraph: it quotes a share picked on the outcome, on the yardstick that keeps the creek water in, and says what the cap "held the card below", without saying that this is true by construction and says nothing about a looser cap.
4. Section 3.4, R1: it leaves out that in the earlier years, at the short clock, the rule was badly off clearly less often than today's app.
5. Section 3.6: the heading says the upstream model "earns its keep" where the result says it did not.
6. Section 4: four outcomes are given only in part (guesses 1, 3, 5, 7); the remark on "the orchestrator's guesses" is opinion.
7. Section 1 leaves out required limits (section 4 below).
8. Plain words: "interval", "points of hours", "clock", "lag", "in sample", "the cap holds" and "the river later" are not said in plain words (section 5 below).

## 2. The numbers checked

**112 numbers checked. 112 right. 0 wrong. 0 not found.** The table lists where each comes from. Files are in `py/`. "Earlier" is `design`, "later" is `test`.

| Report place | Numbers | Source row(s) | Result |
|---|---|---|---|
| Header, periods | 2012-12-01, 2019-12-31, 2020-01-01, 2026-11-09 (4) | PLAN section 2 | right |
| Section 0 | 120%, 125%, 28 to 29 November (3) | PLAN sections 3, 18 | right |
| Section 1 | under 5%; about 22 minutes; about an hour; 10 to 70 minutes; 13 rises; 6; 7; 3 above 6,000 cfs; 7.05 h; 12,050 cfs; 64 to 36; 1,400 to 20,000 cfs; no temperature before 2020 (14) | PLAN 0 points 4, 6, 7; PLAN 2; SPEC 13 last paragraph | right |
| Section 2 | three hours; 120%; 118,737; 59,487; 59,250; three clocks; 15%; 15 of 15 files; 539 checks passed, none failed; 26,491 rows; 9 of 9; 5 flows; 4 stages; 2013 to 2026 (14) | `row_accounting.csv` central step 9 (118,737); `groups.csv` `design,all,central` 59487 and `test,all,central` 59250; `checks.csv` (539 `P`, 15 information rows `I`, no `F`); RESULTS_AUDIT sections 3 and 4 | right |
| 3.1, hours | 1,841; 1,993 | `readings_ef.csv` `R6,CEF,n_g15|design|central` and `...|test|central` | right |
| 3.1, table | 582; 551; 31; 56 | `R6,CEF,n_through|y2|design|central` 582, `...test|central` 551; `n_rescue|y2|design|central` 31, `...test|central` 56 | right |
| 3.1, table | +29.9 (25.6 to 34.2); +24.8 (19.9 to 29.8) | `paired_ef.csv` `design,caps_differ,central,y2,CEF-P` d_off 29.929386 (25.567282, 34.197599); `test,...` 24.836929 (19.937036, 29.773714) | right |
| 3.1, table | +6.4 (5.3 to 7.4); +6.2 (4.9 to 7.6) | same rows, d_mae 6.386154 (5.315825, 7.437046); 6.171943 (4.851274, 7.595905) | right |
| 3.1, "all twelve cells" | 12 | `R6,CEF,off_above_cells` (12 cells); `R6,CEF,mae_classes` 0:12:0:0 | right |
| 3.1, last paragraph | 8.1, 8.2 (average signed error of P); 12.4, 13.3 (mean absolute error of P); 18.2, 18.9 (mean absolute error of CEF); 31.7, 33.0 (mean absolute error of N) | `cells_ef.csv` `design|test,caps_differ,central,y1,P` bias 8.053432, 8.249754, mae 12.392235, 13.293357; `...CEF` mae 18.176793, 18.947043; `...N` mae 31.737949, 33.013442 | right (but see 3.2 of this check: the CEF and N figures are mean absolute errors, which the sentence does not say) |
| 3.2, table | hours 319, 259; 249, 263; 173, 186; 100, 65 | `bands.csv` `rising,design|test,central,<band>` column n | right |
| 3.2, table | median claim 1.24, 1.24; 1.38, 1.38; 1.69, 1.61; 2.53, 2.35 | same rows, r_median 1.239950, 1.241162; 1.376414, 1.379366; 1.689241, 1.613259; 2.525689, 2.346141 | right |
| 3.2, table | river later 1.11, 1.13; 1.17, 1.15; 1.20, 1.18 | same rows, y1_median 1.114466, 1.125406; 1.174424, 1.148153; 1.195333, 1.178384 | right |
| 3.2, table | share above 120%: 14, 19; 40, 29; 49, 45 | same rows, y1_share_gt12 13.793103, 19.305019; 40.160643, 29.277567; 48.554913, 45.161290 | right |
| 3.2, "not judged" | 2.0 and above | `readings.csv` `R5,rising|ge_2.0,label,not judged` (later years 65 hours, below 100) | right |
| 3.2, "all twelve cells" | 12 | `readings.csv` R5 `cell|...` rows all `below_h` for the three judged bands, both splits | right |
| 3.2, not rising | 103 to 107% | `bands.csv` `not_rising,design|test,central`, judged bands, y1_median 1.035160 to 1.044230 (earlier), 1.028279 to 1.066513 (later): range 1.028 to 1.067 | right (yardstick 1 only; against yardstick 2 the range is 102 to 105%) |
| 3.2, "almost half" | 49%, 45% | as in the table | right (yardstick 1 only; see 3.4 of this check) |
| 3.3 | twelve cells (C125) | `readings.csv` `R4,C125,cell|...` all 0 | right |
| 3.4, R1 | +10.5 (6.2 to 14.9) | `paired.csv` `test,lf_rising,central,y2,Y1` d_off 10.459300 (6.187944, 14.947896) | right (14.947896 rounds to 14.9) |
| 3.4, R3 | near zero; below zero | `readings.csv` `R3,Y1,test|central|lead1_real` 0.250114; `test|long|lead1_real` -0.361909 | right |
| 3.6 | 6,801; 7,030 | `groups.csv` `design|test,upstream_rising,central` | right |
| 3.6 | 7.4, 8.2; 3.1, 3.8; 2.9, 3.9 | `cells.csv` `design|test,upstream_rising,central,y2,P|Y0|Y1` mae 7.432397, 8.163262; 3.077611, 3.808596; 2.854141, 3.926337 | right |
| 4, guess 8 | 52% | `bands_ef.csv` `design,central,ge_1.20` y1_share_gt12 51.960784 | right |
| 4, guess 9 | 33 to 45%; 26 to 42% | `cap_failed.csv` central rows: share_in_g15 44.974227, 44.372990, 33.215235, 34.344529; share_cef_below 29.226361, 26.449275, 41.866667, 40.694006 | right |
| 7 | SHA-256 of the specification | computed | right |

Labels quoted, compared with the readings files: "lets through more than it rescues" (`R6,CEF,label`), R6 `candidate` `no`, "does not qualify" for C125, F0 and CEF, `k_of_3` 0, "the cap was nearer" (each judged band, both splits), "the cap does its job" (`R5,rising,overall` and `R5,not_rising,overall`), "does not hold up" (R1), "holds up" (R2 Y0 and Y1), "not defined" (R3), R7 "unclear" (YE-P rising), "holds up" (YE-P all), "does not beat Little Falls now" (YE-Y0, both groups), "unclear" (YE-Y1 rising). All quoted exactly.

Statements of fact behind the words, also checked: R7 (b) is set by the short clock (`R7,YE-Y0,lf_rising|valid|y2|design|short` and `...test|short` are `above`): right. R7 (c): `below` at all three clocks in the later years and only at the long clock in the earlier years, against yardstick 2: right. 3.6 "It was not": the app was further than both simple numbers in all twelve cells, by both measures (`paired.csv`, `upstream_rising`, Y0 and Y1, every interval wholly below zero): right, and stronger than the report says. The 3.1 statement that today's card was on average above Little Falls later holds in all twelve cells, not only the one quoted (`cells_ef.csv`, `caps_differ`, P bias 5.85 to 17.88).

Table heads. 3.1: the rows "Difference in ..." do not say which number is subtracted from which, or that plus means the Edwards Ferry cap was worse, and "interval" is not said to be a 95% range. 3.2: "River later" is Little Falls later (yardstick 1), not the river at Great Falls; the head should say so. Section 4: heads are fine.

## 3. Statements that go too far or break a rule

**3.1 Section 0, line 6.**
Sentence: "The first real test is the rise of 28 to 29 November, which is sealed."
Problem: plan section 0 point 1 and specification 13 item 8 say the only real test is a later check on rises after 2026-11-09 from the app's own log. Item 18 forbids anything general from the one rise. No candidate is left, so there is nothing for that rise to test.
Replacement: "The only real test would be a later check on rises after 9 November from the app's own log. The 180 days the log keeps hold about three rises and one large one on average, and could hold none. No candidate is left for such a check. The rise of 28 to 29 November stays sealed, and one rise alone shows nothing general."

**3.2 Section 3.1, last paragraph (the description of today's capped number where the two caps differ).**
Sentences: "today's capped number read 8.1% and 8.2% high on average and had a mean absolute error of 12.4% and 13.3%; the Edwards Ferry cap 18.2% and 18.9%; the model's number with no cap 31.7% and 33.0%. So on the hours where Edwards Ferry signals a front and the cap holds, today's card was on average already above what later arrived at Little Falls."
Problems: (a) after the first clause gives two measures, 18.2/18.9 and 31.7/33.0 can be read as "read 18% high"; they are mean absolute errors (the average signed errors are 16.9/16.8 and 31.1/31.7). (b) "signals a front" is wrong for these hours: the group needs only a ratio above 1; the plan's "front" is a ratio of 1.10 or more (group 13). (c) "the cap holds" can be misread as "holds up". (d) The R6 rule (plan section 7) says the table gives the count of these hours on which today's card was already badly high; the report does not. (e) Quoted on yardstick 1 at one clock only; the direction holds in all twelve cells, which should be said rather than leaving a one-cell "So".
Replacement: "Description of the same hours (central clock, yardstick 1; `cells_ef.csv`, group `caps_differ`). On these hours the model's number is above 120% of Little Falls, so today's card shows exactly 120%, and Edwards Ferry shows some rise (any ratio above 1). Today's card was on average 8.1% and 8.2% above Little Falls later, and missed it by 12.4% and 13.3% on average (either side). The Edwards Ferry cap missed by 18.2% and 18.9%, the model's number with no cap by 31.7% and 33.0%. Today's card was already badly high (15% or more) on 568 and 651 of these hours against yardstick 1, and on 703 and 816 against yardstick 2 (`readings_ef.csv`, `n_p_high`); a higher number cannot help on those hours. Today's card was above Little Falls later on average in all twelve cells. This is description; the reading is R6."
Also add to the 3.1 table a row "Hours today's card was already badly high: 703 / 816" (yardstick 2, central), and change the two difference heads to "Edwards Ferry cap minus today's cap, ... (plus means the Edwards Ferry cap was worse; 95% range)".

**3.3 Section 0, line 5 (order of the reasons).**
Sentences: "The Edwards Ferry estimate is not a lead from this study. It did not beat 'Little Falls now', and against 'Little Falls now plus its rise' the result is unclear."
Problem: the first reason given is R7 (b), which by specification 13 item 20 says nothing about what the upstream gauge adds. The reason it is not a lead is R7 (c).
Replacement: "The Edwards Ferry estimate is not a lead from this study: against 'Little Falls now plus its rise', the comparison that tells what the upstream gauge adds, the result is unclear. (It also did not beat 'Little Falls now'; that comparison says nothing about the upstream gauge.)"

**3.4 Section 3.2, last paragraph (the band 150 to 200%).**
Sentences: "in the band 150 to 200% the river later did go above 120% of Little Falls on almost half of the hours. On those hours the cap held the card below what arrived. The model's own number was still the further one on the typical hour."
Problems: (a) the hours above 120% are picked on the outcome; on them any looser cap looks better by construction (plan section 12, specification 13 item 19 by the same logic), and "the cap held the card below what arrived" is true by definition, not a finding. (b) "almost half" is on yardstick 1, which keeps the creek water from below the falls in; against yardstick 2 it is 33% and 38%. (c) The files do not say whether the model's number was nearer on those hours. (d) "the river later" is Little Falls later.
Replacement: "In the band 150 to 200%, Little Falls later was above 120% of Little Falls now on 49% and 45% of the hours against yardstick 1, and on 33% and 38% against yardstick 2, which takes the measured creek out. On those hours the shown number was below the yardstick, as it must be whenever the yardstick is above the cap. These hours are picked on the outcome, so they cannot show whether a looser cap would be better. On the typical hour of the band, Little Falls later stood at about 120% of Little Falls now (medians 1.20 and 1.18), far below the model's claim of 1.69 and 1.61."

**3.5 Section 3.4, R1.**
Sentence: "In the earlier years there was no clear difference at the central and long clocks."
Problem: leaves out the one cell that went the other way (`readings.csv` `R1,Y1,y2|design|short,below`; `paired.csv` d_off -3.18, range -5.60 to -0.73). The label is right; the account is one-sided.
Replacement: "In the earlier years there was no clear difference at the central and long clocks, and at the short clock the rule was badly off less often than today's app (3.2 fewer hours in 100, range 0.7 to 5.6)."

**3.6 Section 3.5, R7 (c).**
Sentence: "The estimate was clearly better at all three clocks in the later years, and in the earlier years only at the long clock."
Problem: right as a description, but the owner could read "later years" as a test. Specification 13 item 17: the later years are no test of the Edwards Ferry numbers; plan section 8: the clocks favour this estimate more than the rule here.
Replacement: add "The later years are no test of the Edwards Ferry numbers (section 1), and the clocks favour this estimate here more than the rule."

**3.7 Section 3.6, heading.**
Heading: "Where the upstream model earns its keep (question A3, description only)".
Problem: the result is that it did not; the heading reads as a finding in its favour.
Replacement: "Hours when upstream says rising and Little Falls not yet (question A3, description only)". Optionally add: "The app was further than both simple numbers in all twelve cells, by both measures. On these hours Little Falls is by definition not yet rising, which is where yardsticks built on Little Falls favour 'Little Falls now' most."

**3.8 Section 4, the guesses (against plan section 9 as written).**
- Guess 1. Plan: R1 "unclear" or "does not hold up", and on the rising limbs of the rises the rule stays closer than the app at the central and short clocks. The report gives only the first half. Replacement outcome: "First half came true ('does not hold up'). Second half came true as description: on the rising limbs the rule was badly off less often than the app in all eight cells (central and short clocks, both yardsticks, both periods; `paired.csv`, `rl_rises`). The rising limbs are picked knowing the whole rise, so this is not a reading."
- Guess 3. The report says the second half "cannot be checked from the output files". Too strong. The `not_rising` bands from 1.1 up in `bands.csv` are exactly group 9 (their hours add up to the group counts at every clock: 3,434 and 4,365 central). The median of a union lies between the smallest and the largest band median. In 9 of 12 cells every band median is below 1.10, so the guess came true there; in 3 cells (later years: central yardstick 1, long yardstick 1, long yardstick 2) the top band's median is above 1.10 and the files do not settle it. Replacement outcome: "First half wrong (3.6). Second half: the files give medians by band only; from them it came true in 9 of 12 cells and cannot be settled in 3 (later years, top band above 1.10)."
- Guess 5. Plan: "mixed, by band", with every band from 1.3 up reading "the cap was nearer". Replacement outcome: "Wrong on the label and on the band 1.2 to 1.3: 'the cap does its job' in every judged band. The part 'every band from 1.3 up: the cap was nearer' came true."
- Guess 7. Plan: R6 "unclear"; long-clock cells against yardstick 1 wholly below zero; not so at the short clock against yardstick 2; the difference in absolute error not wholly below zero everywhere; CEF does not qualify. Replacement outcome: "Wrong on the label ('lets through more than it rescues', harm in all twelve cells, the long-clock cells included). The parts 'not below zero at the short clock against yardstick 2', 'the difference in absolute error is not wholly below zero everywhere' and 'CEF does not qualify under R4' came true."
- Last paragraph: "The orchestrator's guesses erred toward the looser options in guesses 4 to 7. The record was less kind to them than he expected." This is opinion, and guess 6 is not about a cap. Replacement: "In guesses 4 to 7 the guesses were kinder to the new or looser options than the record was." Or delete.

**3.9 Section 0, line 2.**
Sentence: "When the model said more than 120% of Little Falls, the river later was typically well below what the model said, and the cap at 120% was nearer than the model's number in every band that could be judged."
Problem: "the river later" is Little Falls later, not Great Falls; "nearer" is about the typical (median) hour, which R5 reads.
Replacement: "When the model said more than 120% of Little Falls, Little Falls a few hours later was typically well below what the model said, and on the typical hour the cap at 120% was nearer than the model's number in every band that could be judged."

No sentence breaks a numbered item of specification section 13 outright other than 3.1 above (items 8 and 18). Items 3.2 and 3.4 above sit close to items 3, 12 and 19 and are worded more strongly than the files allow. Section 5 and section 6 of the report agree with plan sections 11 and 12.

## 4. Missing limits

Plan section 0 and specification section 13 require these; the report's section 1 leaves them out or states them only in part:

1. **Plan 0, point 1 (missing):** the only real test is a later check on rises after 2026-11-09 from the app's own log; the 180 days of log hold about three rises of any size and one large one, and could hold none. Add to the first bullet of section 1.
2. **Plan 0, point 5 (in part):** the Edwards Ferry estimate is built to forecast the main yardstick, so it starts with a larger built-in advantage than "Little Falls now"; only the comparison with "Little Falls now plus its rise" and the long and short clocks take part of it out. The report says only that both simple numbers aim at the yardstick's moment.
3. **Plan 0, point 7 (in part):** the lag reaches only 12,050 cfs; above that the new numbers look up to about half an hour further ahead than the yardstick's central clock (0.1 hours at 12,050 cfs, about half an hour at 20,000).
4. **Plan 0, point 8 (in part):** say in section 1 that "too loose" means rises fed by creeks below the falls (the report says it only in section 6).
5. **Specification 13, last paragraph (missing):** the second Edwards Ferry stage takes the stamp of the Little Falls reading as the time of its water, as the rule does; read at the placed time, the group of rising hours with a valid ratio would hold about 13% fewer hours.
6. **Plan section 10 / specification 13 (missing or in part):** whether the lag above 12,050 cfs is right is not known (the early fit has no rise there); a faulty Edwards Ferry stage passes straight into the ratio (the report names "faulty" but not this); whether any number is close to the real flow at Great Falls (the report says neither yardstick is that flow, which is close but not the same statement).
7. **R6 rule, plan section 7 (missing):** the table gives the count of hours on which today's card was already badly high (703 and 816 against yardstick 2, central). See 3.2 above.

Points 2, 3, 4 and 6 of plan section 0, and the cold-water limit, are stated.

## 5. Wording

No em-dashes and no en-dashes in the report. Terms the owner could misread or that are not said in plain words:

- **"interval"** (sections 2, 3.1, 3.4): say once "a 95% range from resampling whole calendar months; a range wholly above zero means the difference is clear".
- **"points of hours"** (3.1, 3.4): say "more hours in every 100", e.g. "+10.5 points of hours" as "10.5 more hours in every 100".
- **"clock", "long end", "short end", "the measured clock"** (sections 2 and onward): never defined in the report. Say once "the clock is the assumed travel time from Great Falls to Little Falls; the long and short ends are 1.23 times and 0.30 times it".
- **"lag"** (section 1): say "the travel time from Edwards Ferry to Little Falls".
- **"in effect in sample"** (sections 0 and 1): say "built with these same years in view, so these years cannot test them".
- **"the cap holds"** (3.1, twice): easily confused with the label "holds up". Say "the cap is acting (the model's number is above 120% of Little Falls)".
- **"the river later"** (section 0 line 2; 3.2 text and table heads): it is Little Falls a few hours later, not the river at Great Falls. Say "Little Falls later".
- **"the model's flow state is 'rising'"** (3.6): say "the app's own upstream reading says the river is rising".
- **"Edwards Ferry signals a front"** (3.1): wrong for these hours, see 3.2 above.
- **"R4", "R5", "R6", "R7", "yardstick 2"**: these are defined; fine.
- **"lower limit at 'Little Falls now'"**: understandable; one plain gloss would help ("today's number, never shown below Little Falls now").

## Second pass: the corrected report

I read the rewritten `REPORT.md` in full and checked it against the same files. Nothing was re-run and nothing sealed was opened.

### Verdict: HOLDS

All twelve corrections are in. Every new number matches its row. No new sentence goes beyond its rule or breaks an item of specification section 13 or plan section 12. No required limit is still missing. Two optional wording points are at the end. Neither has to be fixed for the report to hold.

### The twelve corrections

| # | Correction | Status |
|---|---|---|
| 1 | Section 0, line 6: the only real test is the later check from the app's log | Applied as asked (section 0 line 6; also section 1, first bullet; section 6 adds "one rise shows nothing general") |
| 2 | Section 3.1, last paragraph | Applied as asked |
| 3 | Section 3.2, the band 150 to 200% | Applied as asked |
| 4 | Section 0, line 5: lead with R7 (c) | Applied as asked; section 3.5 (b) also adds "This comparison says nothing about what the upstream gauge adds" (sound, item 20) |
| 5 | Section 0, line 2: "Little Falls later", "on the typical hour" | Applied as asked |
| 6 | Section 3.4, R1: the earlier years, short clock | Applied as asked |
| 7 | Section 3.5, R7 (c): later years no test; clocks favour the estimate | Applied as asked |
| 8 | Section 3.6 heading | Applied as asked. The text now says "It was further than both simple numbers, in all twelve cells". The optional sentence on why Little Falls yardsticks favour "Little Falls now" on these hours was not added; the existing "description on yardsticks built on Little Falls" covers it. Sound |
| 9 | Section 4, guesses 1, 3, 5, 7 | Applied as asked (guess texts in the table shortened to name both halves where needed) |
| 10 | Section 4, closing remark | Applied as asked (the neutral form) |
| 11 | Section 1, missing limits | Applied, one item differently and correctly: the 13% sentence names the group "Edwards Ferry shows a front". **My first pass was wrong there.** It called the group "the rising hours with a valid ratio". The specification's group G16 is `ef_front` (ratio 1.10 or more; specification 5.7 and line 1146). The report's wording is right |
| 12 | Plain words | Applied as a "Words" paragraph near the top, and in the text ("the cap is acting", "Little Falls later", "hours in every 100", "the app's upstream reading says rising", "built with these same years in view") |

### New numbers in this version

| Number | Source row | Result |
|---|---|---|
| 703, 816 (already badly high, yardstick 2) | `readings_ef.csv` `R6,CEF,n_p_high|y2|design|central` 703, `...|y2|test|central` 816 | right |
| 568, 651 (already badly high, yardstick 1) | `R6,CEF,n_p_high|y1|design|central` 568, `...|y1|test|central` 651 | right |
| 33%, 38% (band 150 to 200%, yardstick 2) | `bands.csv` `rising,design|test,central,1.5_2.0` y2_share_gt12 32.947977, 37.634409 | right |
| 3.2 fewer, range 0.7 to 5.6 | `paired.csv` `design,lf_rising,short,y2,Y1` d_off -3.177527 (-5.596359, -0.730722) | right |
| "all twelve cells" in 3.1 (card above Little Falls later on average) | `cells_ef.csv` `caps_differ`, P, bias 5.85 to 17.88 in all twelve cells | right |
| "all twelve cells" in 3.6 (app further than both simple numbers) | `paired.csv` `upstream_rising`, Y0 and Y1, every d_mae and d_off range wholly below zero, twelve cells each | right |
| "all eight cells" (guess 1) | `paired.csv` `rl_rises`, Y1, central and short, both yardsticks and periods: d_off range wholly below zero in all eight | right |
| "9 of 12 cells" (guess 3) | `bands.csv` `not_rising`, bands from 1.1 up (hours add up to `groups.csv` `app_ahead` at every clock). Every band median is below 1.10 in the six earlier-years cells and in the later years at central yardstick 2 and short yardsticks 1 and 2. The top band is above 1.10 at later years central yardstick 1 (1.107), long yardstick 1 (1.137) and long yardstick 2 (1.113) | right |
| "Words": periods; clock ends 1.23 and 0.30; 95% range; badly off at 15% either side | PLAN sections 2 and 4; SPEC 6.3 and 6.4 (2.5% and 97.5% values); SPEC 6.3 (`abs(e) >= 15.0`) | right |
| Section 1: up to about half an hour ahead above 12,050 cfs; about 22 minutes; about 13% fewer | PLAN 0 point 7; SPEC 13 last paragraph and line 1146 (3,964 of 4,563 base rows) | right |

### Rules

No new sentence breaks specification 13 or plan 12. The 3.2 paragraph now says the picked-on-outcome hours cannot show that a looser cap is better (items 3 and 19 respected). Section 0 line 6 and section 6 now respect items 8 and 18. The answer and section 6 still follow plan section 11.

The limits of plan section 0, points 1 to 8, now lead in section 1. Point 4 ("that is unkind to the rule") is stated as the reading's age without the words "unkind to the rule". The weakness is there, so this is acceptable. The limits of specification 13 are all present.

### Optional wording (not required)

- Section 1, "A stamp convention": "Read the other way" is vague. It could say "Read at the time the hourly value stands for (about 22 minutes after its stamp)".
- "Words": "Little Falls later is Little Falls one travel time after the hour of the estimate" holds at the central clock. At the long and short ends it is 1.23 and 0.30 times that. The next sentence implies this, but "at the clock used" would make it exact.
