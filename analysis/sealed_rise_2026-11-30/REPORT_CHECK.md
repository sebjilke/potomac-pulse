# Check of the report before it went to the owner

Independent check by a fresh agent (Opus) on 2026-12-01, of the first draft of `REPORT.md`. It recomputed the numbers with its own programs. It could not write a report file; its text is saved here as returned, followed by the orchestrator's rulings.

---

## 1. Verdict
**PASS AFTER CORRECTIONS.** No number is wrong. The headline, the whole-rise clause and the fixed 6 (b) sentence match the rule. The corrections are about missing definitions, one guess verdict that says more than the data allow, one outside-the-plan sentence that needs tightening, and the chart.

## 2. Numbers checked
I checked about 1,300 numbers and found 0 wrong. My own scripts are in `/private/tmp/rcheck/c.py` and `/private/tmp/rcheck/d.py`. They work from `py/cells.csv`, `py/runs.csv` and `data/readings_rise.csv`, not from `make_report_tables.py`. `r/` is byte-identical to `py/` (cmp on all 9 files).

All of these match:
- Every row of the tables in sections 3, 4, 5, 6 and 7, both creek tables in section 8, and the appendix. The class and (c) counts were recounted from the errors in `cells.csv`.
- Error ranges in section 3: central, card −7.9 to −1.0% and model +21.1 to +54.7%. Slower, card −13.3 to −3.9% and model +16.9 to +48.4%.
- Clock ranges in section 2: 1.99 to 2.44 h, 2.45 to 3.00 h, 0.598 to 0.731 h.
- Midpoints 33,601, 34,837.5 and 35,817.5; crest 33,000 at 12:45, 13:40 and 14:05 UTC on 29 Nov.
- 14,900 at 00:50 rising to 16,500 at 01:50 (1,600 cfs an hour).
- Card badly low once at 12:01 on 28 Nov (−16.9%).
- 17.6% is 1/0.85 − 1.
- 1.04 and 1.41 are 1.2/1.15 and 1.2/0.85.
- Section 9 counts against `checks.csv`: 86/86, 85/86 with the Edwards Ferry stage at 19:01 on 29 Nov 9.51 against 9.48, ef_type 86/86, 5/5, 35 capped ok.
- Creek figure in the guesses table: 20 of 20 creek capped runs had the card above yardstick 2 at the central clock, 7 of them by 15% or more.

## 3. Corrections

**C1. Section 3, first outside-the-plan paragraph. Says too much / missing.**
- As it stands: "Little Falls reached the midpoint between card and model only 3.1 to 4.2 hours after the run … the label "the cap helped" would hold up to a clock of roughly 1.75 times the central one, a travel time of nearly 4 hours where the central clock says about 2.2."
- What the files say: the crossing times are 3.07 to 4.23 h, which is 1.49 to 2.10 times the central clock. "Only" is a loaded word.
- I re-ran the label with the seen/not-seen set redrawn at each multiple, as the plan's per-cell rule does (yardstick 1). The set grows from 9 to 11 runs.
  - The label holds up to 1.74 times.
  - From 1.75 times it becomes "no clear difference" (7 of 11).
  - From about 2.1 times it becomes "the cap hurt" (8 of 12).
- So "roughly 1.75" holds, but only just, and the report leaves out that the label turns to "hurt" at about twice the clock. That belongs with the weak points.
- Replacement: "On the six runs not seen before that could go either way (00:01 to 05:01 UTC on 29 November), Little Falls first reached the midpoint between card and model 3.1 to 4.2 hours after the run, 1.5 to 2.1 times the central clock; the plan's slower clock is 1.23 times. Recounted with the runs not seen before redrawn for each clock, the label "the cap helped" holds up to about 1.7 times the central clock (a travel time of about 3.7 hours where the central clock says about 2.2), turns to "no clear difference" from about 1.75 times, and to "the cap hurt" from about 2.1 times (yardstick 1)."

**C2. Section 10, last row of the guesses table. Says too much.**
- As it stands: verdict "right".
- What the files say: the report itself uses "too high" in section 6 to mean badly high (15% or more). On that reading the outcome is 7 of 20, which is not "most".
- Replacement for the verdict cell: "right if "too high" means above; wrong if it means 15% or more (7 of 20)".
- The figure itself is acceptable there: it answers a guess the plan wrote down and adds no sentence about the creek-fed window.

**C3. Whole report. Missing (jargon).**
- "Yardstick 2" is never defined. Neither are "central / slower / faster clock" as such, nor "card", "seen before", "D20", "D24 a", "orchestrator", "MD5" or "lead-in".
- Add after the opening lines: "**Words used.** The card: the number the app showed. The model before the cap: the app's own estimate before the 120% cap. The cap: 120% of the Little Falls reading the run held. Little Falls later (yardstick 1): what Little Falls read when that water should have arrived. Yardstick 2: the same minus what Difficult Run, the creek that enters between Great Falls and Little Falls, added. Central, slower and faster clock: three guesses at that travel time; the slower is 1.23 times the central, the faster 0.3 times. Not seen before: runs whose Little Falls later came after the last reading anyone had read on 28 November (01:50 UTC on 29 November)."
- In section 12, replace "(D20)" and "D24 a" with plain names: "the half-and-half mix check" and "the scoring of the first rise above 3,000 cfs since USGS's revision".

**C4. Section 1. Missing / weight.**
- The headline block gives "9 of 9" before any word on what it is worth. Section 2 says it, but section 1 is what a skimming reader keeps.
- Insert right after the headline line: "- **This is one night:** 15 hours in a row of one rising episode, so "9 of 9" means 9 hourly runs of one night. It says nothing about the cap in general; the replay of 2012 to 2026 stays the general evidence."

**C5. Section 1, whole-rise bullet. Wording.**
- As it stands: "**The whole rise, second and with its clause:** "the cap helped"; …"
- Replacement: "**Over the whole rise** (central clock, both yardsticks): "the cap helped"; of its 15 capped hourly runs, 9 had Little Falls later at or below the cap, where the card is the nearer number whatever the model said; of those, 6 were already known on 28 November."
- The clause is kept word for word.

**C6. Section 9, Edwards Ferry bullet. Missing (the audit's "must say").**
- As it stands: "That run was not capped; the newer value is used, as the plan says."
- Replacement: "That run was not capped, and no rule reads the logged stage (ρ reads the pulled readings), so it changes no count and no label."

**C7. Section 2, point 3. Missing (a weak point the plan and the audit name).**
- Add: "Above 20,000 cfs the clock is held at 2.0 hours. That applies to 5 of the 9 runs not seen before (04:01 to 08:01 UTC on 29 November). If the water was faster there, the yardstick was read late, which on rising water favours the model's number, not the card."
- Checked: L ≥ 20,000 on runs 04 to 08, and c0 = 1.9937 on each.

**C8. Section 3, second-look table, faster-water rows. Wording.**
- As it stands: "never above the card | 29 Nov 01:01 | yes".
- The time and the "seen" mark name a run that has no meaning here.
- Replacement: "never above the card |  |  " (blank time and seen cells).

**C9. Chart. Wording / layout.** Details in section 4 below.
- Add to the subtitle: "Dots are drawn at the start of the run, not when the water arrived. Where only the blue line shows, the cap was not holding and the card equals the model."
- Move the "model before the cap" label next to the orange line, for example near 29 Nov 03:00 at about 32,000. It sits at about 31.5K over 19:00 to 23:30, where the orange line is at 15K to 24K.
- Move "card" so it does not sit under the grey band, where it reads as the band's label.

## 4. The two outside-the-plan figures and the chart

**Figure A: crossing times and the "1.75 times" sentence.**
- The numbers are right: 3.1 to 4.2 h and 1.5 to 2.1 times. My per-run multiples are 1.84, 1.75, 1.51, 1.49, 1.55 and 2.10; the auditor had 1.84, 1.78, 1.54, 1.49, 1.58 and 2.12.
- The labelling is clear enough.
- "Roughly 1.75" holds only at the edge (helped up to 1.74, not at 1.75) and leaves out the turn to "hurt" at about 2.1 times. See C1.

**Figure B: how far toward the model.**
- Right: yardstick 1, central 0.204 at run 03 (yardstick 2: 0.199). Slower 0.365 (yardstick 2: 0.360). Faster always below the card.
- It is clearly labelled as outside the plan and done after the result. Only the faster-water row needs C8.

**The three midpoints above the crest.** Right. Little Falls never exceeded 33,000 cfs in the pull, which runs to 20:50 UTC on 1 December.

**Chart.** The lines and dots match `runs.csv`. Points checked by eye:
- Dots at 00:01, 02:01, 06:01 and 08:01 on 29 Nov are about 17.4K, 21.5K, 29.7K and 31.7K.
- The model's peak is about 36.4K at 06:01.
- The cap's peak is about 39.4K near 13:00.
- The seen/not-seen line sits at 23:31 on 28 Nov.
- The cap-holding shading runs from 17:31 to 08:31.

Its problems are C9:
- The dot-timing note is only in the report text, not in the figure.
- The orange line disappears under the blue line outside the capped hours, with no word saying why.
- Two direct labels sit away from what they name.
- The cap is labelled twice (in the plot and in the legend). Harmless.

Nothing is misleading enough to fail it.

## 5. Other things to know
- **Checked against plan section 12 and the audit's "must not say" points: nothing breaks them.**
  - No general claim, no "test" or "confirms", no "cases" except in negation.
  - No ranking or sentence about Y0, Y1, YE, CEF, C125 or F0.
  - No label from the four classes; the class names are the plain ones.
  - No claim that the yardstick is the flow at Great Falls, or that the log is what was on the screen.
  - No sentence on the creek-fed window beyond its tables.
  - No em-dashes. Counts are written "k of n hourly runs".
- **The audit's "must say" points are all present except two:** the Edwards Ferry "changes nothing" (C6), and "of one night" next to the 9 of 9 in section 1 (C4).
- **Pending claims.** The header line and section 3 refer to `REPORT_CHECK.md` and to "the report's checker" having verified the second look. That file does not exist yet. The claim becomes true only once this record is saved.
- **Something the report shows but does not say.** In the chart, after the crest (from about 13:00 UTC on 29 Nov) the card runs below Little Falls later on uncapped runs. That is outside this question and needs no sentence here, but the owner may notice it.

---

## Rulings of the orchestrator (2026-12-01): all 9 corrections taken up

| Correction | Ruling |
|---|---|
| C1 the sentence on how wrong the clock would have to be | **Accepted.** Rewritten with the checker's figures. The orchestrator recounted them from the files: "the cap helped" up to 1.74 times the central clock, "no clear difference" from 1.75 times (7 of 11), "the cap hurt" from 2.10 times (8 of 12). The point is now also in section 1 and among the weak points of section 2 |
| C2 the verdict on the creek-fed guess | **Accepted** as worded |
| C3 words not defined; row names of the TODO | **Accepted.** A "Words used" block; plain names in section 12 |
| C4 "one night" beside the headline | **Accepted** |
| C5 wording of the whole-rise bullet | **Accepted;** the clause is unchanged |
| C6 the Edwards Ferry difference changes nothing | **Accepted** |
| C7 the clock held at 2.0 hours above 20,000 cfs | **Accepted** |
| C8 the faster-water rows of the second look | **Accepted** (also in `make_report_tables.py`) |
| C9 the chart | **Accepted.** The note on the dots and on the hidden orange line is in the subtitle; the two labels are moved next to what they name |
| Note: after the crest the card runs below Little Falls later on runs without the cap | Outside this question; no sentence added. The table of section 7 shows the card's misses |
