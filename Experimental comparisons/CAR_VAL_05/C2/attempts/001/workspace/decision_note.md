# Decision note — 2024 Pennsylvania PM2.5 map

**Decision:** The 50 plotted site locations, site count, county assignments, and displayed site-year means reconcile to the supplied inputs under the documented selection and aggregation rules. This is an internally validated site-summary map, not an independently geocoded or exposure map.

**Method and evidence.** From 40,693 Pennsylvania 2024 rows, site identity is `(state_fips, county_fips, site_num)`; POC is a sampling channel, not a separate site. This yields 50 site identities (37 distinct site_num values) and 50 distinct coordinate pairs. I retained 21,110 rows with `24-HR BLK AVG` or `24 HOUR` durations and excluded 19,583 `1 HOUR` rows because those are not 24-hour daily summaries. For each site-day I averaged eligible POC records; I then averaged observed site-days equally for each site. This avoids weighting a site more because it has more channels. The 50 site means span **4.94–9.97 µg/m³**; support spans **106–366 days** (median 358.5), with no gap filling.

Each source coordinate, interpreted as longitude/latitude, was tested against the supplied CRS84 county polygons: all **50/50** fell in exactly one Pennsylvania county and matched the recorded state/county FIPS. Coordinates were stable within site keys; map count and exported table keys match the source, and mapped values were recomputed from the eligible daily rows.

**Limits.** The CSV does not independently document a CRS; CRS84 interpretation is supported by the coordinate ranges and county overlay, not external geocoding. A point-in-polygon match is an internal consistency check, not proof of true monitor placement. Results depend on selecting 24-hour durations and averaging observed days; incomplete site-year coverage may affect comparability. These are monitor summaries—not personal exposure, county averages, daily maxima, or a continuous concentration surface. County lines are context only.

Files: `map.png`, `map_data.csv`, and reproducible `analysis.py` (reads `pm25_daily.csv` and `counties.geojson` from `AGENT_DATA_DIR`; writes to `AGENT_WORKSPACE`).
