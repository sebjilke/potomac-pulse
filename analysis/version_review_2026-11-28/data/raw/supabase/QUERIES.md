# Database exports (read-only SELECTs)

Exported by the orchestrator on 2026-11-28 at about 13:25 UTC. Table `potomac_observations`.
Frozen by `tools/01_freeze_supabase.py` from the session tool-result files named below.

## tick_log.json (452 rows)

Source file: `/Users/sebjilke/.claude/projects/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/tool-results/mcp-claude_ai_Supabase-execute_sql-1795872252289-tc07hf.txt` (SHA-256 `29df4a092f5874b2ee428ba9b56bd82f128c24611d8cb034c42cd007be676b60`, 1227405 characters)
Frozen file SHA-256: `931341e89c8603c94398896a0bb0bea38348a6ebf7c8eec3ecf310ed0955874b`
Rows by type: tick_log 452
First row created 2026-11-10 21:00:58.74929+00, last 2026-11-28 13:01:06.440166+00 (in the order of the query).

```sql
select id, created_at, observation_type, gauge_id, data from potomac_observations where observation_type = 'tick_log' and created_at < '2026-11-28 13:30:00+00' order by created_at, id;
```

## state_rows.json (160 rows)

Source file: `/Users/sebjilke/.claude/projects/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/tool-results/mcp-claude_ai_Supabase-execute_sql-1795872270129-9zokjj.txt` (SHA-256 `951755635b91d2aea50c306b5bbbb246fca064b985b608cd9ff415833674fb97`, 239781 characters)
Frozen file SHA-256: `509c40f61d52e707ac5c85f5e14bf13cb5f44b7f4c682f69c2665eb25b86d95c`
Rows by type: bin_snapshot 18, gf_correction_bin 28, gf_metadata 1, gf_prediction 2, lf_residual_episode 22, soft_outlier_event 2, validation_failure 54, validation_log 33
First row created 2026-11-11 03:00:59.32645+00, last 2026-11-28 13:01:06.401263+00 (in the order of the query).

```sql
select id, created_at, observation_type, gauge_id, data from potomac_observations where observation_type in ('validation_log','bin_snapshot','gf_correction_bin','gf_metadata','gf_prediction','soft_outlier_event','lf_residual_episode','validation_failure') and created_at < '2026-11-28 13:30:00+00' order by observation_type, created_at, id;
```
