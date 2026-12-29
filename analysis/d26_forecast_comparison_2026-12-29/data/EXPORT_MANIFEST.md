# D26 export manifest

Project sabbonifrduiunuebxzf, table potomac_observations. Read-only SELECTs only.
Export started 2026-12-29 14:18:42 UTC; files verified 2026-12-29 14:34:40 UTC (`date -u`).
Line format: one JSON object per line, text exactly as `jsonb_build_object(...)::text` returns it, sorted by key, newline after every line.

Transport note: lines were not copied verbatim from query output. Each chunk was pulled from the database in a lossless compact encoding (repeated values, time deltas, and a dictionary for the repeated `pts` arrays), rebuilt locally with a script, and kept only if the MD5 of the rebuilt lines matched the database MD5 for that chunk's WHERE. No line was hand-edited. Chunks were half-open key ranges and did not overlap.

| File | Rows | Database md5 | Local md5 | Match | SHA-256 of file |
|---|---|---|---|---|---|
| nws_fc.jsonl | 830 | a45184761557420db23a05eab2e8d10e | a45184761557420db23a05eab2e8d10e | yes | 1d501717077f7732368fd1621580aa9f5aecb716ec309741875075753e54263b |
| tick_log.jsonl | 856 | c5a6533512541b9459c2871d1006b765 | c5a6533512541b9459c2871d1006b765 | yes | 73e3f615c2c35cc8e93f1001202991b1bb0c3ed16bae437631c9e97be8ea4a8d |
| forecast_pending.jsonl | 158 | f791ad99c7daea70f2af843d51efe49f | f791ad99c7daea70f2af843d51efe49f | yes | ccfc7ea71336f428e7a2ac1dd8f5e7a59d443a1119ea6813bb6cb2eec4487e4a |
| nws_fc_times.jsonl | 830 | 109573b7d7d03d9137e8da393eb210e7 | 109573b7d7d03d9137e8da393eb210e7 | yes | cbaee7221b3053b8e6c53ad98fbe46a82d2ed5e297c67035d70cd19d7dd4bc67 |

Md5 is over `string_agg(line, E'\n' ORDER BY key)` (no trailing newline); local md5 is over `'\n'.join(lines)` UTF-8. Per-chunk md5s all matched as well.

## A: nws_fc.jsonl (key gauge_id)
WHERE `observation_type='nws_fc' AND gauge_id < '2026-12-29T14:30:00Z'`
Line expression:
```
jsonb_build_object('t',gauge_id,'iss',data->'g'->'BRKM2'->'iss','why',data->'g'->'BRKM2'->'why','http',data->'g'->'BRKM2'->'http','u',data->'g'->'BRKM2'->'u','pts',data->'g'->'BRKM2'->'pts','lfq',data->'in'->'lfq','lfT',data->'in'->'lfT','fin',data->'in'->'fin','porq',data->'in'->'porq','porT',data->'in'->'porT','out',data->'in'->'out')::text
```
Range of keys: 2026-11-25T01:01:01.373Z to 2026-12-29T14:01:24.945Z.

## B: tick_log.jsonl (key gauge_id)
WHERE `observation_type='tick_log' AND gauge_id >= '2026-11-24T00:00:00Z' AND gauge_id < '2026-12-29T14:30:00Z'`
Line expression:
```
jsonb_build_object('t',gauge_id,'gf2lf',data->'trv'->'gf2lf','trvt',data->'trv'->'t','nohist',data->'trv'->'nohist','histts',data->'hist'->'ts','porq',data->'in'->'por'->'q','porqT',data->'in'->'por'->'qT','lfq',data->'in'->'lf'->'q','lfqT',data->'in'->'lf'->'qT','rst',data->'rise'->'rst','fin',data->'final'->'cfs','out',data->'out')::text
```
Range of keys: 2026-11-24T00:01:01.908Z to 2026-12-29T14:01:24.945Z. One row (2026-12-27T04:01:09.158Z) is an error tick with all fields null except `out`="error".

## C: forecast_pending.jsonl (key id)
WHERE `observation_type='gf_forecast_pending'` (no time cap, as specified)
Line expression:
```
jsonb_build_object('id',id,'created_at',created_at,'d',data)::text
```
This table is live (rows are inserted and resolved). The first totals query (about 14:19 UTC) returned 154 rows, md5 8be4848341f485249e36e4e320c41557. By the time of export the table held 158 rows. The file is one single-statement snapshot (count, md5 and lines from the same query, so internally consistent): 158 rows, md5 f791ad99c7daea70f2af843d51efe49f. A re-query at 14:34 UTC still returned 158 rows with the same md5. The 154-row totals are superseded and should not be used.
Exported as one chunk (158 rows).

## D: nws_fc_times.jsonl (key gauge_id)
WHERE `observation_type='nws_fc' AND gauge_id < '2026-12-29T14:30:00Z'`
Line expression:
```
jsonb_build_object('t',gauge_id,'ft',data->'ft','genLF',data->'g'->'BRKM2'->'gen','sigLF',data->'g'->'BRKM2'->'sig','ms',data->'ms')::text
```
Same 830 keys as A.
