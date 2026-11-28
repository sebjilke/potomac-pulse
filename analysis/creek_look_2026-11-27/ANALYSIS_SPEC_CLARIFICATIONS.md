# Clarifications to `ANALYSIS_SPEC.md` version 1.2 (creek look)

The specification itself is not edited after the analysts started (its checksum stays `4f496365bccea595f7c954042af37089e2c61bd6cda5539c091d71392dfa8fbc`). Each clarification below was sent to both analysts in the same words, at the same time, by the orchestrator. A clarification settles an ambiguity; it changes no definition and no number.

## C1 (2026-11-28, sent while both analysts were working)

Raised by the builder of the compare tool. Section 7.9 gives the row order of `listing_rows.csv` as "kind (`impossible`, `within_breaks_floor`), clock, scenario, period, then file order".

**Ruling:** "file order" means the order of the rows in the replay file, which is ascending time of the estimate (`predTs` ascending). Clock, scenario and period follow the standard orders used everywhere else in the specification: clocks `central`, `long`, `short`; scenarios `floor`, `central`, `ceiling`; periods `design`, `test`. So the rows are sorted by kind, then clock, then scenario, then period, then `predTs`, each ascending in those orders.

## C2 (2026-11-28, after the Python analyst stopped at a unit test, as the rules require)

Unit test `U24_creek_group` (section 11) contains the toy case "`Tc(i) = 110.0`, `Tc(Row(6)) = 100.0`: falls rising (`110.0 >= 1.10 * 100.0`)". The rule of section 3.2 computes the product first, in doubles, and `1.10 * 100.0` is `110.00000000000001` in Python and in R (checked in both by the orchestrator). So `110.0 >= 1.10 * 100.0` is false, and the test's stated outcome contradicts the rule. The analyst stopped and reported, and changed neither the rule nor the test. The reviewer's recomputation of the unit tests had missed this.

**Ruling:** the rule stands exactly as written (`Tc(i) >= 1.10 * Tc(Row(6))`, product first, in doubles; the same form as the rule for Little Falls rising, here and in the clock build). The unit test's stated outcome for that one toy case is wrong. In `U24_creek_group` the case "`Tc(i) = 110.0`, `Tc(Row(6)) = 100.0`" has the expected outcome **not falls rising**. The other four toy cases of U24 are unchanged (`DR = 5.0` with `T_LF = 100.0`: creek hour; `DR = 4.999`: not; `Tc(i) = 109.9`: not falls rising; `Tc(Row(6))` undefined: not). The expected value of the check row stays 0 (no violation). No rule, no group and no result changes.
