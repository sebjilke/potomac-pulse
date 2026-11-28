# Clarifications to `ANALYSIS_SPEC.md` version 1.1 (version review, step replay tables)

The specification itself is not edited after the analysts started (its checksum stays `7dac3a6547840820ab7bb627e415b64c3d925bbedd5a0cfecd0e65b75b07169d`). Each clarification below was sent to both analysts in the same words, at the same time, by the orchestrator. A clarification settles an ambiguity; it changes no definition of a result.

## C1 (2026-11-28, sent while both analysts were working)

From the reviewer's second pass (`SPEC_REVIEW.md`, "Second pass on version 1.1"). The stopping check B03 reads the column `replay_predTs` of the fidelity table, which the column list of section 1.3 leaves out (the reviewer's own replacement text for his finding 5 had omitted it), and B03 did not say whether fields are compared as text or as numbers, what a missing row counts as, or whether a row with several differing fields counts once.

**Clarification 1 to the specification version 1.1 (section 1.3 and check B03).**
(a) Add `replay_predTs` to the fidelity columns of 1.3; it is read as text and is covered by S11 like the other names.
(b) In B03 every comparison is of the field text exactly as read from the file, before any conversion to a number, for the fidelity columns and for the shadow S columns `predTs, rawUnc, corrUsed, predictedCFS, lfCap, porQ`.
(c) A fidelity row with `replay_predTs` non-blank for which shadow S has no row with that `predTs` counts as one violation of B03.
(d) Each fidelity row counts at most once in B03, however many of its fields differ.

Also noted by the second pass, for the orchestrator only (section 15 is not used by the analysts): open point 15.3 still gives the old reason for not excluding hard-flagged hours. The right sentence is: "Hard-flagged hours are not excluded in Table 1: the plan names none (the clock build dropped an hour hard-flagged in either run; this specification does not)."
