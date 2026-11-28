#!/usr/bin/env python3
"""Freeze two read-only database exports into data/raw/supabase/.

The exports were made by the orchestrator on 2026-11-28 with the database tool (SELECT only).
The tool saved each answer as a text file in the session's tool-results folder; this script
copies the rows out of those files, unchanged, into JSON files, and writes their checksums.
Run: python3 -I tools/01_freeze_supabase.py   (from the folder analysis/version_review_2026-11-28)
"""
import json, re, hashlib, collections, os, sys

SRC_DIR = '/Users/sebjilke/.claude/projects/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/tool-results'
JOBS = [
    ('mcp-claude_ai_Supabase-execute_sql-1795872252289-tc07hf.txt', 'tick_log.json',
     "select id, created_at, observation_type, gauge_id, data from potomac_observations where observation_type = 'tick_log' and created_at < '2026-11-28 13:30:00+00' order by created_at, id;"),
    ('mcp-claude_ai_Supabase-execute_sql-1795872270129-9zokjj.txt', 'state_rows.json',
     "select id, created_at, observation_type, gauge_id, data from potomac_observations where observation_type in ('validation_log','bin_snapshot','gf_correction_bin','gf_metadata','gf_prediction','soft_outlier_event','lf_residual_episode','validation_failure') and created_at < '2026-11-28 13:30:00+00' order by observation_type, created_at, id;"),
]
OUT = 'data/raw/supabase'
lines = ['# Database exports (read-only SELECTs)', '',
         'Exported by the orchestrator on 2026-11-28 at about 13:25 UTC. Table `potomac_observations`.',
         'Frozen by `tools/01_freeze_supabase.py` from the session tool-result files named below.', '']
for src, dst, sql in JOBS:
    raw = open(os.path.join(SRC_DIR, src), encoding='utf-8').read()
    outer = json.loads(raw)
    txt = outer['result'] if isinstance(outer, dict) else outer
    m = re.search(r'<untrusted-data-[0-9a-f-]+>\n(.*)\n</untrusted-data-[0-9a-f-]+>', txt, re.S)
    if not m:
        sys.exit('no data block in ' + src)
    rows = json.loads(m.group(1))
    body = json.dumps(rows, ensure_ascii=False, sort_keys=False, separators=(',', ':'))
    with open(os.path.join(OUT, dst), 'w', encoding='utf-8') as f:
        f.write(body + '\n')
    counts = collections.Counter(r['observation_type'] for r in rows)
    lines += ['## ' + dst + ' (' + str(len(rows)) + ' rows)', '',
              'Source file: `' + os.path.join(SRC_DIR, src) + '` (SHA-256 `' + hashlib.sha256(raw.encode()).hexdigest() + '`, ' + str(len(raw)) + ' characters)',
              'Frozen file SHA-256: `' + hashlib.sha256((body + '\n').encode()).hexdigest() + '`',
              'Rows by type: ' + ', '.join(k + ' ' + str(v) for k, v in sorted(counts.items())),
              'First row created ' + rows[0]['created_at'] + ', last ' + rows[-1]['created_at'] + ' (in the order of the query).',
              '', '```sql', sql, '```', '']
    print(dst, len(rows), dict(counts))
with open(os.path.join(OUT, 'QUERIES.md'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
