# Plan audit: the simple rule built on Little Falls (PLAN_v1.md)

2026-11-28. Independent audit of `PLAN_v1.md`. Read-only. Nothing in the data was analysed; I only checked that files, columns and counts exist (one count of the age column of the OLD replay, finding 10, and the hour count of one row of the creek look's `B2_errors.csv`, finding 1). Sources were checked in the original files, not only in `FACTS.md`.

**Verdict: READY AFTER CHANGES.** One blocker (the set of hours is defined two incompatible ways, so the first reproduction check cannot pass), seven major findings, twelve minor ones. The core of the plan is sound: two-sided main measure, one-sided shares never read as benefit, rows reproduced against earlier work, no constant tuned, "qualifies" never means "build". But several reading rules and expectations are fixed by construction or already known, and Part B, as written, will hand the owner a predictable "no" without answering his question.

Paths below are relative to `analysis/` unless they start with a top-level folder. CB = `clock_build_2026-11-27/`, CK = `creek_look_2026-11-27/`, CAP = `cap_study_2026-11-26/`.

---

## Findings

### 1. BLOCKER. Section 4 (last bullet) and section 8 (first two checks): the set of hours is defined two incompatible ways, so "a mismatch stops the work" fires on the first table.

**What is wrong.** The plan says valid hours and hard flags "are taken word for word from the two earlier specifications". The two specifications disagree:
- The clock build drops every hour with `truthDependentHard == "1"` in EITHER the OLD or the NEW file (`CB/ANALYSIS_SPEC.md:190`). The NEW file is not an input of this plan.
- The creek look drops no hour for a hard flag (`CK/ANALYSIS_SPEC.md:547`, "Hard flags are not a rule here"), but drops hours with Difficult Run missing (`b_missing`) and with `T_falls <= 0` from every set, Little Falls columns included (`CK/ANALYSIS_SPEC.md:163, 229`).
- Result on disk: Little Falls rising, test years, central clock is 4,464 hours in the creek look (`CK/py/B2_errors.csv`, row `real,test,lf_rising,shown,central,floor`, n = 4464) and 4,397 in the clock build (`CB/REPORT.md:23`). The check "reproduce the creek look's rows ... and, for Y0 and Y1, the hour counts of the clock build" cannot pass on one set of hours.
- Section 2 adds a third rule: an hour without Difficult Run is "dropped from the falls comparisons" only. That contradicts A1 ("on the same hours") and makes A2 (gain against truth 1 minus gain against truth 2) a difference over two different sets. It also differs from the creek look, which drops such hours from both.

**Recommended change.** Write one hour set and its expected counts into the plan. My suggestion: an hour is in the study when it has an estimate, both truths are present and in range at that clock, `T_falls > 0`, and the hour is not hard-flagged in the OLD file (the app never scores those, and they mark ice or a stage and flow mismatch). Then name two separate reproduction checks, each on its own declared set: (a) the creek look's `B2_errors.csv` rows for P and N on the creek look's set (no hard-flag drop); (b) the clock build's `new_cap_yardsticks.csv` columns `mae_other` and `n_low_other` for Y0 and Y1 (these do not depend on which app is compared) on the clock build's set, which needs the NEW file's `truthDependentHard` read for that check only. State the expected n of each.

### 2. MAJOR. Sections 7, 8 and 9: several readings and expectations are fixed by construction or already known, and the plan does not say which.

The plan's own lesson (cap study plan audit; `.claude/HANDOFF.md` dead ends: "pass conditions that can only come out one way") applies here. Directions forced by construction:
- **Truth 2 is below truth 1 on every hour** (Difficult Run never reads below 3 cfs, `CK/RESULTS_AUDIT.md:23`, finding 7). So for every number, the signed error, the badly-high share and the share of hours above the truth are higher against truth 2, and the badly-low share lower. Expected outcome 1 ("every number that leans on Little Falls looks worse against truth 2") is forced for the signed error and the high share; only the mean absolute error and "badly off" can go either way.
- **A2 and R3 point one way.** For two numbers with Y >= P on an hour, the difference `|Y - T| - |P - T|` (in cfs) can only grow when T is lowered (it is a non-increasing function of T). Y1 is above P on most Little Falls rising hours (906 badly low for the app, 157 for Y1, `CB/REPORT.md:67`). So the "creek part" of the rule's gain is positive by construction on those hours; only its size carries information. Percent errors with different denominators blur this, but do not reverse it. The placebo of 336 hours earlier also subtracts a positive amount, so it also produces a positive share.
- **Y1 >= Y0 on every hour** (`CB/ANALYSIS_SPEC.md:224`). Any comparison of their one-sided shares is forced.
- **Part B ladder.** C110 <= P <= C125 <= C130 <= C140 <= N hour by hour (`CAP/RESULTS_AUDIT.md:103`), F0 >= P, F1 >= F0, and CY >= P apart from rounding. So R5's "with the cap the average is lower" and expected outcome 7 are forced. Expected outcome 7's size is also already on disk: 4.5 points against truth 1 and 4.8 against truth 2 on rising hours at the central clock (`cap_options_2026-11-28/EVIDENCE.md:111-112`, from `CK/py/B2_errors.csv`).
- **Falls ahead** (section 5): Y0 is at least about 9% low on every hour of that group, by selection. See finding 4.

Readings already all but known:
- **R2** (all hours): truth 1 and truth 2 differ on few hours (median creek share 0.5% of Little Falls, `CK/REPORT.md:43`), and against truth 1 both Y0 and Y1 are already closer than the app over all hours in both periods, on all three clocks (`CB/REPORT.md:72`). R2 and expected outcome 3 can fail in principle, but it is close to a foregone result.
- **Expected outcome 2, second half** (Y1 closer than the app on the rising limbs at central and short): already `yardstick_closer` on all three truths against truth 1 (`FACTS.md` 1.8, from `CB/py/new_readings.csv`).

**Recommended change.** Add a short table to section 8 or 9: for each reading and each expectation, "can fail" / "direction forced" / "largely known from (file)". Drop expected outcome 7 as a prediction (it is a fact), and say that R3 measures a size, not a direction.

### 3. MAJOR. Sections 6 and 7 (A2 and R3): the measure of "gain" is not named, and on the natural reading R3 is undefined.

**What is wrong.** A2 is "the rule's gain over the app against truth 1 minus its gain against truth 2, as points and as a share". It does not say gain in what: mean absolute error, or "badly off". On Little Falls rising hours Y1's mean absolute error is already worse than the app's against truth 1 (12.2% against 10.7%, `CB/REPORT.md:66`; there the app was NEW, but the OLD app is similar). So if gain means mean absolute error, R3 is "not defined" at the central clock before anything runs. If gain means "badly off", its sign against truth 1 is not known. An analyst would have to choose, which is a fork. "Net of what the placebo produces" is also not given as a formula.

**Recommended change.** Name the measure (I suggest "badly off", in points of hours, as in R1), give the formula of the share and of the placebo netting (for example: net share = (gain T1 minus gain T2, real) minus (the same with the placebo series), divided by gain T1), and keep "not defined" for a gain against truth 1 at or below zero.

### 4. MAJOR. Section 5, "Falls ahead": picked on the outcome, defined on the wrong truth, and the comparison is close to fixed.

**What is wrong.**
- The group is "Little Falls not rising, and truth 1 at the central clock at least 10% above the reading". On it Y0's error is at most about minus 9% on every hour by selection, and Y1 is close to Y0 because Little Falls is not rising. Any number above the reading looks better there, so "is the app closer" largely tests whether the app is above Little Falls, which the cap allows up to 20%.
- It is defined on truth 1. A later jump at Little Falls caused by Difficult Run (a summer flash) enters the group although the falls did not rise. That is exactly the water this study is meant to remove.
- Description only, but it answers A3, so it will be quoted.

**Recommended change.** Replace it with groups picked on what was known at the hour of the estimate (no outcome in the definition):
- (a) "upstream says rising, Little Falls not yet": the model's `flowState == "rising"` (from Point of Rocks) and the hour not Little Falls rising;
- (b) "the app says the falls are ahead": `u >= 1.10 * L` and the hour not Little Falls rising. This conditions on the app's claim and asks whether it came true, which is a fair question.
Report both truths and the signed error. If the outcome-picked group is kept, define it on truth 2 and label every row "picked on the outcome; Little Falls now is low here by construction".

### 5. MAJOR. Sections 3 and 4: the clocks favour the rule over the app in a way the plan does not name.

**What is wrong.**
- Y1 carries the rise forward over `clock + a`, with `clock` the measured central clock. The central truth is read at exactly `t + clock`. So Y1's horizon is matched to the central truth by construction. On the long and short truths it is not.
- The app (OLD file) learned its corrections against Little Falls at its own clock, which is 1.7 to 1.9 times the long end of the measurement (`CB/CLOSEOUT.md` section 2). It aims at a later moment than the one it is scored at.
- So on the central truth the rule is aimed at the scoring moment and the app is not. Part of any lead of Y1 is this mismatch, not information. The plan's section 0 names the same-gauge advantage and the creek water but not this.
- The NEW replay (`CB/replay_NEW/shadow_L.csv`, on disk) is the app relearned on the measured clock. It leans the other way (it learned against a truth next to the central one, `CB/REPORT.md:13`), so the two runs bracket the effect.

**Recommended change.** Add one number, `P_NEW` (the app relearned on the measured clock, `predictedCFS` of the NEW file), as a sensitivity row in every R1, R2 and R4 table, with no reading of its own and the sentence "NEW learned against a truth next to the central one; it is a bracket, not a candidate" (this also respects the dead end "ship conditions scored on a truth the new version learned against"). Require R1, R2 and R4 to hold at all three clocks (R1 already does; R2 is silent; R4 does not, finding 6). Say in section 0 that Y1 uses the scoring clock as an input.

### 6. MAJOR. Section 7, R4: the bar is weak, central-clock only, partly foreknown, and "both truths" is close to one bar.

**What is wrong.**
- "Not worse than P on all hours" is passed whenever the interval touches zero: a non-inferiority test without a margin, which noise passes.
- Central clock only. The cap study found its verdicts move with the timing of the truth (`CAP/REPORT.md:122-127`), and the short-end truth favours persistence and the cap (`CB/ANALYSIS_SPEC.md:239`). A floor built from Little Falls now (F0) gets the same built-in help on a short truth. One clock hides that.
- "Both truths" are nearly the same series except on creek hours, so asking for both is not two bars.
- Results are partly known per variant: the 110% cap was already better overall and on rising water on the app's clock (badly off on rising water -2.6 points, interval -3.9 to -1.4, `CAP/REPORT.md:133`), so C110 is likely to "qualify", which the owner, who wants to loosen, will read oddly, and which the cap audit forbids turning into "a tighter cap is better" (`CAP/RESULTS_AUDIT.md`, may-not item 1). Every looser fixed cap was worse on rising water on the app's clock, and an earlier truth made them worse still (`CAP/REPORT.md:14, 122-127`); the measured clock is the earlier direction, and truth 2 is lower. So C125 to C140 and N are foreknown to fail, as expected outcome 6 already says.
- The plan reports "later years only" but does not require the earlier years for a qualification, although neither period is unseen.

**Recommended change.** R4: qualify only if both conditions hold at all three clocks, against both truths, in both periods; give the all-hours condition a margin (for example the upper end of the interval below +0.10 points of mean absolute error, a value to be fixed now); list next to each variant what the earlier tables already show about it; and add the sentence that a C110 result may not be reported as "a tighter cap is better" (it can only be "worth a check on new rises").

### 7. MAJOR. Part B and R5: as planned it will not answer the owner's question in a form he can act on. A calibration table answers it more directly with fewer variants.

**What is wrong.** The owner's claim is "the cap suppresses an unbiased estimate of Great Falls". The question behind it: when the model says more than 120% of Little Falls, is the river at the falls really that high on average? The ladder answers a different question (which setting scores best), and its outcome is largely foreknown (finding 6). R5 gives 36 cells of signed errors (P and N, three groups, two truths, three clocks) with "no label; the numbers answer it", which leaves the owner to read the tables himself. The "capped hours" in R5 are picked by `u > 1.2 L`, so N is too high on them partly by selection (`EVIDENCE.md:30`). The plan does not say what result would support "adjust it".

**Recommended change.** Make the core of Part B one table picked on the input, not the outcome: bins of `r = u / L` (for example below 0.9, 0.9 to 1.0, 1.0 to 1.1, 1.1 to 1.2, 1.2 to 1.3, 1.3 to 1.5, 1.5 to 2.0, 2.0 and above), split by Little Falls rising and not rising; per bin the hour count, the mean and the median of `T / L` against both truths at the three clocks, and the share of hours with `T > 1.2 L`. Reading, fixed now: if in the bins above 1.2 the median of `T / L` stays near `r`, the model before the cap is about right there and the cap suppresses it; if it flattens near or below 1.2, the cap is doing its job; anything between is stated as such. This gives the owner a direct answer to "unbiased?" and shows where a cap would sit without searching for one. Then keep at most two variants under R4: the one the owner names (for example C125) and F0 (a floor tied to Little Falls now). Keep the rest of the ladder as description only, with no reading. Write in section 11 what each outcome means for the owner's decision ("keep", "a candidate for the check on new rises", never "adjust now").

### 8. MAJOR. Sections 0 and 7: the main period is not a test, and the plan still lets the later years decide.

**What is wrong.** The plan admits that both periods are seen for the rule against Little Falls (section 0.1), and the app against both truths is seen too (`CK/py/B2_errors.csv`). Still, R1, R2, R3 and R5 read the later years only. The comparisons are many: 11 numbers (4 in Part A, 7 in Part B) times about 12 groups times 2 truths times 3 clocks times 2 periods, about 1,600 cells with 5 measures each, and about 3,000 paired intervals against P. The plan does not state the count.

**Recommended change.** State the count in the plan. Treat both periods as description with the same rule; a reading "holds up" or "qualifies" only when it holds in both periods (the clock build's own Y1 expectation held in design and not in test, `CB/REPORT.md:79`, so this is not a formality). Say plainly in section 0 that the only test is a later check on rises after 2026-11-09, and estimate how many rises the 180-day log is likely to hold, so the owner knows how long "a check on new rises" means.

### 9. MINOR. Section 3 and 4: where the clock and Row(3) come from in the OLD file.

The plan's Y1 follows `FACTS.md` 1.1, which reads `clockQ` and Row(3) from the NEW file. The OLD file has 87 columns and no `clockQ` or `clockHrs` (`CB/ANALYSIS_SPEC.md:58`). The creek look computed the clock from `lfCap` of the OLD row (`CK/ANALYSIS_SPEC.md:133`), and the clock build's information check I03 found `clockQ` equal to `lfCap` on every estimate hour (`CB/py/checks.csv` row `I03_clockq_lfcap`, value 0). Write: clock from `lfCap` of the OLD row; Row(3) by hour key `K - 3` in the OLD file ("three hours earlier by key", not "three hours of rows", which reads like three rows).

### 10. MINOR. Section 3: hours after a gap, and the age of the reading.

In the OLD replay, of the 120,783 estimate hours of both periods, 713 have `age_lf_h` between 1.05 and 2 hours, 429 between 2 and 6, and 442 above 6 (counted for this audit; a count of a column, not a result). Y1 then carries a rise built from two possibly stale readings over `clock + a`, up to about 50 hours (`CB/ANALYSIS_SPEC.md:224`, "a known limit"). A few such hours can dominate a mean absolute error on a small group. Recommend: hours with `a > 2` reported as their own group and left out of R1 to R4 (fixed now), with their count. On the live age: the replay cannot make a fresher reading without using the hourly median of the hour ahead, so do not try. An age ladder is possible the other way (Y0 and Y1 from a reading 1, 2 and 3 hours older, by key); see answer to question 3.

### 11. MINOR. Section 5: the creek-fed split is weak, and the "creek-heavy rises" the handoff asked for are not defined.

`share_lower` includes Seneca and Broad Run, which the model gauges; rise 34 sits at 0.1556 next to the 0.15 cut; the split is 5 and 8 rises, "anecdotes, not a split" (`CB/RESULTS_AUDIT.md:22`). The handoff asks for the gain "reported separately on creek-heavy rises" (`.claude/HANDOFF.md:55`). Recommend a split on Difficult Run's own share of the rise volume (the creek look's measure: at least 10% on 14 of 48 test rises, `CK/REPORT.md:46`), reported per rise, with the audit's sentence attached; no reading rule on it.

### 12. MINOR. Section 2: provisional and revised input data.

Little Falls values after 2026-06-14 are provisional (`rising-limb-travel-backtest/hourly_backtest_data_v39.PROVENANCE.txt` line 5), three May 2026 values differ from today's record by about 1% (`CAP/RESULTS_AUDIT.md` F7), and in the 5-minute era the hourly truth is read about 5 minutes early (`CB/RESULTS_AUDIT.md:20`, finding 8). Recommend one sensitivity row for R1 and R4 with the later years cut at 2026-06-14, description only.

### 13. MINOR. Section 3: CY is not the rule the owner was offered, and rounding of the variants is not stated.

The owner's option B2 ("a cap that follows Little Falls' rise", `EVIDENCE.md:133`, `TODO.md` D32) refers to the cap study's LF3 and LF6 (`CAP/ANALYSIS_SPEC.md:142-149`: divisor is the real elapsed time, the app's clock, and a limit of 2 x L). CY is a new formula (divisor 3.0, measured clock, built on the rounded Y1). Either use LF3 exactly as specified there (results on the app's clock already exist, so it is comparable) or say that CY is new and why. State `floor(x + 0.5)` for every variant, and build CY from the unrounded Y1.

### 14. MINOR. Sections 6 and 7: the 15% line and the symmetric weight.

15% is right for continuity (every earlier study and the "reading low" note's latch at minus 15%). But "badly off" counts a 15% high like a 15% low; whether a paddler is hurt more by a number too high or too low is the owner's value choice, and the plan should ask him. Truth 2 has smaller denominators at low water, which inflates percent errors there; the creek look drops only `T_falls <= 0`. Recommend 10% and 25% lines as description for R1 and R4, and a per-year table of the R1 and R4 differences (the creek look's net share ran from 11.6 to 35.1 across single test years, `FACTS.md` 3.3 item 6).

### 15. MINOR. Section 5, "Not rising": the sentence is imprecise.

"A rule that never goes below the reading can only err high on a recession." "Not rising" (less than 10% over six hours) includes steady water and slow rises, where Y1 is above Y0 and the truth can be above both. Say "on falling water it mostly reads high"; and note that on falling hours Y1 equals Y0 (the rise term is zero).

### 16. MINOR. Sections 10 and 11: the standing "may not" lists and dead ends are not carried over.

The plan names no dead end. Add to section 10 and the report template: the cap audit's list (`CAP/RESULTS_AUDIT.md` "may NOT" items 1, 2, 5, 7), the creek look's list (`CK/REPORT.md:73-75`), the clock build's (`CB/REPORT.md:81-83`), and the handoff's "loosening the cap" (`.claude/HANDOFF.md`, dead ends). Part B tests looser caps again on the same data; that is allowed only because the truth and the clock are new, and the plan should say so in one sentence, together with A7's rule that a new idea needs new data (`TODO.md` A7), which the plan already respects in section 11. Also state that no outcome leads to a new note or warning on the card (owner's preference, `.claude/HANDOFF.md` dead ends).

### 17. MINOR. Section 11: the later check on the app's own log.

The later plan must name the fields it will read now. `corr.unc` (the number before the cap) depends on how the rising correction is applied, which is the baseline of the reserved mix check (`TODO.md:326`). Reading it on rising hours for this purpose partly uncovers what the mix check will look at. Say so in section 11 so the mix plan can deal with it.

### 18. MINOR. Section 12, point 3: "needs a new pull of public USGS readings" is imprecise.

The creek look's extract covers the log rows from 2026-11-25 12:01 to 2026-11-28 03:01 (`CK/data/tick_log_event.csv`, 64 rows) and the readings to 2026-11-28 01:50 (`CK/data/event_15min.csv`). The window the creek look judged (26 Nov 12:00 to 28 Nov 00:00) needs no new pull and no new log row. Only a tail after that would.

### 19. MINOR. Words the owner may misread (section 0, 4, 7, 9).

- "Floor" now has three meanings in one document: the creek look's "floor case" (truth 2), F0 and F1 ("a floor under the app's number"), and TODO row 36. Rename truth 2 "Little Falls minus Difficult Run" and F0 and F1 "lower guard".
- "The flow at the falls" and "truth" promise more than they are. Truth 2 removes only the measured creek; ungauged creeks would lower it further, and the aqueduct's withdrawal would raise it (`TODO.md` D22, row on the LF ground-truth note). Use "yardstick 1" and "yardstick 2" throughout, as `EVIDENCE.md` does.
- "Unkind" and "kind" (section 0.3) are vague; say "the replay's reading is older than the live one, which hurts the rule; the truth is the same gauge, which helps it".
- "Holds up" in R1 reads to a non-specialist like "works"; add "on this record, against these yardsticks, not a design".
- R5 "the numbers answer it" should be replaced by the reading of finding 7.
- Section 0.4 states as an expectation what is largely forced (finding 2).

### 20. MINOR. Section 5: the group list is ambiguous.

"The rising limbs of all rises" can be `rl_rises` or `rl_rises_bump` (`CB/ANALYSIS_SPEC.md:133-148`); the plan names nine of the clock build's ten groups. List the group ids exactly.

---

## What the plan gets right

- It says first, in plain words, that this is not a clean test, that there is no gauge at Great Falls, and that the rule's numbers against Little Falls are already known.
- Its main measure is two-sided ("badly off"), and one-sided shares are never read as benefit or harm.
- It reuses the clock build's exact-time truths, so it does not walk into the hourly-grid dead end, and it uses only the measured creek, not the refuted scaled-up cases.
- It reproduces earlier rows before anything new is read, and keeps the creek look's placebo.
- No constant is tuned; "qualifies" means "worth a check on new rises", never "build"; no release follows.
- Part B runs only on the owner's word, and the order of work (specification, two blind analysts, compare tool, third auditor) is the standing one.
- It writes its expectations down before the run.

---

## Answers to the plan's open points (section 12)

1. **Is "Falls ahead" fair? A better way to show where the upstream model earns its keep?** Not as written (finding 4): it is picked on the outcome, on the truth that still holds the creek water, and the comparison is nearly fixed. Use groups picked on what was known at the hour: the model's own flow state rising while Little Falls is not, and the app's number at least 10% above Little Falls while Little Falls is not rising. Add the cap study's split of the large rises by where they started (`upstream` against `lfled`, `CAP/ANALYSIS_SPEC.md:226`), as description, with the rule that the single Little-Falls-led rise is not quoted.

2. **Fewer variants in Part B?** Yes (finding 7). The calibration table by `u / L` replaces the ladder as the answer to the owner. Keep at most two variants under R4 (one cap setting the owner names, and F0), and the rest as description only. Each kept variant should carry what earlier tables already show about it.

3. **Score the rise of 26 to 28 November from the app's log?** Not in the tables of this study. It is one creek-led event on provisional readings, the cap held for 20 runs (no judgement of the model from those hours, `CK/REPORT.md:73-75`), and against truth 2 any number tied to Little Falls is pushed high there by construction, so the event can only show what is known. If the owner wants it, one descriptive paragraph from the creek look's existing extract (no new log row and no new pull for the judged window, finding 18), with the creek look's "may not" list attached.

4. **R4 at the central clock only, or all three?** All three, both truths and both periods, with a margin on the all-hours condition (finding 6). The cap study showed truth timing moves the verdict; the short end favours anything built on Little Falls now.

5. **The two-way form of the rule?** Keep it out of the reading rules; it is a new rule invented after seeing Y1's high readings on recessions. It may appear as one description row on "not rising" and "all hours", labelled as added after the clock build, because the price of the one-way form on falling water is the first thing a design would have to settle. On Little Falls rising hours it equals Y1 almost everywhere, so it changes nothing in R1.

---

## Answers to the auditor's questions not covered above

- **Question 3, the built-in advantage.** No data on disk can measure the part that comes from the truth being the same gauge (shared rating error, shared smoothing of the hourly median, the intake). What can be done: (a) report the three clocks as a horizon curve for Y0, Y1 and P; a lead that shrinks fast with horizon is persistence, one that holds at the long end is less so; (b) an age ladder as description: Y0 and Y1 built from a reading 1, 2 and 3 hours older (Row(1), Row(2), Row(3) by key, with `a` raised to match), to show how fast their lead decays with the age of the reading; (c) the P_NEW bracket of finding 5 for the clock mismatch. Upstream gauges are not a usable outside truth: Edwards Ferry is a stage with a fitted power law that has negative skill below 6,000 cfs (`CLAUDE.md`, EF weight), and anything built from Point of Rocks is the app's own construction, so it would favour the app as strongly as Little Falls favours the rule. If used at all, only as a description above 10,000 cfs, labelled "favours the app".
- **Question 5, the NEW run.** Yes, as one bracketing number (finding 5), never as a candidate and never as a basis for a pass.
- **Question 5, hard flags and the stale-reading case.** See findings 1 and 10.
- **Question 6, the reserved log.** This plan reads no log row; the follow-up of section 11 must deal with the mix check (finding 17). No collision with the creek look's refuted scenarios. No new warning is proposed; finding 16 asks that this be stated.
