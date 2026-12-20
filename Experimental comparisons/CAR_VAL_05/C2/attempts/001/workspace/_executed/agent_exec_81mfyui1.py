from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note — 2024 Pennsylvania PM2.5 map

**Decision:** The 50 plotted site locations, site count, county assignments, and displayed site-year means reconcile to the supplied inputs under the documented selection and aggregation rules. This is an internally validated site-summary map, not an independently geocoded or exposure map.

**Method and evidence.** From 40,693 Pennsylvania 2024 rows, site identity is `(state_fips, county_fips, site_num)`; POC is a sampling channel, not a separate site. This yields 50 site identities (37 distinct site_num values) and 50 distinct coordinate pairs. I retained 21,110 rows with `24-HR BLK AVG` or `24 HOUR` durations and excluded 19,583 `1 HOUR` rows because those are not 24-hour daily summaries. For each site-day I averaged eligible POC records; I then averaged observed site-days equally for each site. This avoids weighting a site more because it has more channels. The 50 site means span **4.94–9.97 µg/m³**; support spans **106–366 days** (median 358.5), with no gap filling.

Each source coordinate, interpreted as longitude/latitude, was tested against the supplied CRS84 county polygons: all **50/50** fell in exactly one Pennsylvania county and matched the recorded state/county FIPS. Coordinates were stable within site keys; map count and exported table keys match the source, and mapped values were recomputed from the eligible daily rows.

**Limits.** The CSV does not independently document a CRS; CRS84 interpretation is supported by the coordinate ranges and county overlay, not external geocoding. A point-in-polygon match is an internal consistency check, not proof of true monitor placement. Results depend on selecting 24-hour durations and averaging observed days; incomplete site-year coverage may affect comparability. These are monitor summaries—not personal exposure, county averages, daily maxima, or a continuous concentration surface. County lines are context only.

Files: `map.png`, `map_data.csv`, and reproducible `analysis.py` (reads `pm25_daily.csv` and `counties.geojson` from `AGENT_DATA_DIR`; writes to `AGENT_WORKSPACE`).'''
(ws/'decision_note.md').write_text(note+'\n')
print('words',len(note.split()))
# update inspectable task record
sp=ws/'skill_task_state.json'; state=json.loads(sp.read_text())
state['verified_evidence']=[
 {"observation":"PA 2024 source rows 40,693; 50 distinct state/county/site keys; 37 unique site_num; all 50 site coordinates stable and unique.","provenance":"pm25_daily.csv; recomputed by analysis.py"},
 {"observation":"Eligible durations 24-HR BLK AVG and 24 HOUR: 21,110 rows; excluded 19,583 1 HOUR rows; 16,983 site-days; 3,506 site-days have multiple POCs.","provenance":"pm25_daily.csv; site-day aggregation; analysis.py"},
 {"observation":"50/50 site points covered by exactly one PA county polygon and matched reported FIPS; 50 mapped rows and all site means recalculated from daily table.","provenance":"counties.geojson CRS84; point-in-polygon plus recomputation in analysis.py"},
 {"observation":"Means 4.9354–9.9704 µg/m3; valid days 106–366, median 358.5; all 50 have output statistics.","provenance":"Computed site-year output map_data.csv"},
 {"artifact":"map.png"},{"artifact":"map_data.csv"},{"artifact":"analysis.py"},{"artifact":"decision_note.md"}
]
state['completed_operations'] += ["Aggregated eligible 24-hour channel records to site-day then equal-weight site-year means; asserted source-to-map keys/count, recomputed concentrations, audited coordinates and point counties.","Rendered and visually inspected the map; reduced symbol size and removed a scale bar that risked colliding with a monitor marker.","Wrote and checked the decision note word limit and artifacts."]
state['unresolved_assumptions']=["CSV lacks an explicit CRS; coordinates interpreted as lon/lat based on schema values and consistent CRS84 county overlay. County match is not independent location ground truth.","24-HR BLK AVG and 24 HOUR chosen as daily-scale statistics; 1 HOUR excluded. Annual site means average available days only; incomplete coverage may affect comparison."]
state['next_action']='Deliver the four requested files; note internally validated county matching and limits on geographic/exposure interpretation.'
sp.write_text(json.dumps(state,indent=2))
print('files',[(x.name,x.stat().st_size) for x in ws.iterdir() if x.name in ['map.png','map_data.csv','decision_note.md','analysis.py','skill_task_state.json']])