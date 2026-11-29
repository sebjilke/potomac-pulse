# Raw data, how each file was fetched (2026-11-28, UTC)

All USGS requests: plain GET to the public USGS instantaneous-values service, no key, no custom header, nothing but site numbers, parameter codes and a period. All values are PROVISIONAL (qualifier "P") and may be revised.

- `iv_flow_P8D.json` (fetched 21:01 UTC): `https://waterservices.usgs.gov/nwis/iv/?format=json&sites=01646500,01638500,01643000,01644000,01644280,01645000,01646000&parameterCd=00060&period=P8D` (discharge: Little Falls, Point of Rocks, Monocacy, Goose Creek, Broad Run, Seneca Creek, Difficult Run).
- `iv_stage_P8D.json` (21:02 UTC): same service, `sites=01644148,01646500,01638500&parameterCd=00065&period=P8D` (stage: Edwards Ferry, Little Falls, Point of Rocks).
- `iv_upstream_flow_P4D.json` (about 21:03 UTC): same service, `sites=01618000,01636500,01619500,01613000,01614500,01631000&parameterCd=00060&period=P4D` (Shepherdstown, Millville, Antietam, Hancock, Conococheague, Front Royal), to confirm the main-stem wave.
- `followup/iv_lf_ef_por_<UTC>.json`: a background loop, every 30 minutes from 21:03 UTC, `sites=01646500,01638500,01644148&parameterCd=00060,00065&period=PT12H`.
- `app_sync_gf_20261128T2102Z.json`: plain GET of `https://potomac-pulse.netlify.app/api/sync?endpoint=gf` at 21:02 UTC (the app's public learning payload: correction bins, the pending prediction of the 20:01 UTC run, metadata).

Derived: `../hourly_usgs_P8D.csv` (scripts/hourly_from_usgs.py), `../today_table.csv` (scripts/today_table.py).
