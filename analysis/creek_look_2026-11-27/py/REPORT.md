# REPORT (Python analyst)

## What was run
`python3 -I py/run_all.py`, run twice from `analysis/creek_look_2026-11-27/`; about 28 s each. Spec checksum 4f496365... matched before the start. All 100 checks computed; none failed (83 P, 17 I). The two runs gave byte-identical output files. Clarifications applied: C1 (listing order; the code already wrote kind, clock, scenario, period, predTs ascending) and C2 (U24 toy case `Tc(i) = 110.0` against `Tc(Row(6)) = 100.0` expects NOT falls rising; the rule is unchanged).

## Row counts
- A1_deadshape_rows.csv: 232 rows, sha256 9a4a9f5b3ea188923f87117d9ff7ab6c551100b0f801bce722c3594a2b9a37df
- A1_event_rows.csv: 232 rows, sha256 313a7c9ac37f8f8995a1e746288df5833b38370e9a25ce3759ad14a65d41c25e
- A2_volume_share.csv: 18 rows, sha256 c2b600712306bb92ce96e45dbadaa9735ac93326055f21f6d3a63f3158bf59c3
- A3_per_sqmi.csv: 4 rows, sha256 ab3d683db5a895adc5eb43928692373c7e1359bc377d9d84276bea616d4e7ba9
- A4_peaks.csv: 10 rows, sha256 178360a6d970956b050768ba397e14ab3d5e280391fdc8db9d0f6eae5d0c7f59
- A5_refuted.csv: 15 rows, sha256 d757d86b10b52c0c6242ea74512ec63b39e416991eb732cc369f9ec1630e0d07
- B1_share.csv: 126 rows, sha256 08ce35c8c817da7b02c43f2f8a3cd9aed630e5a309d1121e9098e351fdfb4844
- B2_envelope.csv: 252 rows, sha256 0a95a9937be7c54442a2fb5827b2942b3ce8cffcaad560dd019bc230f744bb75
- B2_errors.csv: 756 rows, sha256 e774f93edc290533d1ee9fbb14e7c8be524b2d074af1597110ffa773ec7139b1
- B2_intervals.csv: 168 rows, sha256 3e042150c8f06ea1279c66ffff87a26dcfe9f4eda291e591a950bf704ae99893
- B3_transition.csv: 324 rows, sha256 34b54c912d77c283e097474fc0b3839abb409abcb2f360f5eacad28ce921fe63
- B4_level.csv: 54 rows, sha256 841f169ee906325e854806b3a54dca539c588b9ef6b47d244e042fa915f2eb92
- B5_rises.csv: 774 rows, sha256 505159761cafe2dc44f06649f981e2e8235fce50b76d1af566d9c592bffc4002
- B5_summary.csv: 18 rows, sha256 b09bb95c3b878fb0af4b9858f87ffae07f450bc2929deb55e8b1bb63870a43aa
- checks.csv: 100 rows, sha256 92e20c6ff0e70a39a3a42ea47280890e381544b70851629a09078ea1225aabff
- floor_check.csv: 126 rows, sha256 63a503637a2eb9ccc96152608a9408effe3f0b1a11e3945406aef4ae37f232cf
- groups.csv: 16 rows, sha256 99e50c4c6410456108620ec3bd1295251ff762777a00073321cbd2858f8ce75d
- listing_rows.csv: 214 rows, sha256 9208d2663613fc11d3bcd51bf6c92385c197c542d8a88037dd88886122a2f339
- reading_rule.csv: 40 rows, sha256 5d7e87a7d337a996a548d2938cc93e280b06b56b12cc7dfbbec9e2129ea4494d
- row_accounting.csv: 317 rows, sha256 348d2be13ef5555c11d48ed08780c697007a67d670fddb15219cd9ccfd88f4b0

## Judgment calls
- Hourly and drh files: read with plain line splitting as in 2.3; shadow, units, boot, events, event and ticks with the csv module, quoting off.
- Maps are dicts keyed by integer epoch ms; look-ups use float keys (equal hash and value).
- Event series time values for A4 are the `time_utc` text and the value is written with `%.6f`.
- Event floor state: `na` if `t_lf` or `B` missing, then `impossible`, then `unknown`, then `ok`/`break`.
- In B3, `n_within_breaks_floor_lf_below` counts `within_breaks_floor` hours with `T_LF < m24` (an `unknown` hour has no `m24` and is not counted).
- Placebo B values were computed only for base-set hours with `LFt` in range; real B for all estimate hours (burn-in needed for `Tc(Row(6))`).
- Bootstrap: zero-count blocks are skipped in the sums (identical to adding 0).
- A2: a grid point is skipped (counted in `n_skipped`) when `LFev(x_i)` or a needed creek value is missing.
- B5 `n_hours` is `b - a + 1`.
- U-test toy cases that need no data file were implemented with the same functions the main code uses.

## Deviations from the specification
None, apart from the two clarifications (C1: no change needed; C2: one unit-test expectation).

## Checks
See `checks.csv` (100 rows: 83 P, 17 I, 0 F). Information rows: E03 1; E04 31.013814; E09 1640.000000; B12 0:0; I01 99:257; I02 509:578; I03 0; I04 0:4; M01 0; M02 68; M03 0; M04 36; M05 0; M06 0; M07 13; M08 0; M09 0.

C3: the creek_hours group in the code applies all three conditions of 3.2 (LFt in range 500 to 500000, DR(xDR) present, DR(xDR) >= 0.05 * LFt); the U24 toy cases test the comparison alone in the unit test. No change and no rerun.
