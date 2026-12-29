# NOTES (Python analyst)

Spec amendment A1 (fixed rise spans) implemented; the section G rule was run first and stopped at 45 rises (reported earlier, no scoring).
Ambiguities resolved:
- Usable filter cannot see Point of Rocks request failures (series not exported).
- Rule 1 robustness: interval condition (hi <= -1) on b5 and on each no_rise_k (b3); the trend_rising conditions are re-evaluated on subset trend_rising&no_rise_k (point estimates). Same for rule 2 (subset a3p&no_rise_k) and rule 5 (Rset:no_rise_k).
- Rule 5 CLOSE read per horizon: (lo >= -0.5 and hi <= 0.5) or lo > 0, required at both 6 and 12 h.
- Rule 2 PROPOSE needs hi<=-1 at 6 or 12 h and hi<=0.5 at all four h (b3), and the same on b5 and each a3p&no_rise_k.
- Rule 3 NOT_RECOMMENDED is the label for "not recommended". Rule 3 flips, rule 4: n/a.
- Rule 4 gives only F0 MAE for backed/held and age bands (Y1); the plan's held-minus-backed interval and within-row measure are not in the spec and not computed.
- F0-p: previous usable row = previous usable row in the candidate window; offset = lfq - interp(prev points, 0) literal (no "zero -> first point" fallback); first row has no previous (offset 0).
- Interpolation exact-hit (before is after) returns that point.
- Fidelity: usable nws_fc row chosen across all dates (not only the candidate window); T_f from that row's fin; horizons rebuilt with persistenceCFS.
- Bootstrap: pairs whose day is absent from the index file are ignored (none; all usable days are in the index). no_rise and cross subsets use b3 only. R-set subsets are prefixed "Rset:", R-all-hours "Rany:" (all subset only).
- checks.csv lists only rows with a nonzero difference (none for lfq; 3 for porq? see file).
