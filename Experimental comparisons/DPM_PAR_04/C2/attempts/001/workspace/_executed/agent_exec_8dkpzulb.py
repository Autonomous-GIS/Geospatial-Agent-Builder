import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# 2024 Travis County PM2.5 site inventory

## Result
The input contains **3 recorded site IDs** in Travis County in 2024, with **7 distinct POC codes** and 2,151 daily records. Travis County scope was checked by both state/county FIPS (48/453) and point-in-polygon against GEOID 48453; all 2,151 records passing either test also passed the other. Site IDs are preserved as `state-county-site` strings, including leading zeros. POC is retained as a monitor-level qualifier, not treated as another physical site.

| Recorded site ID | POCs | Records | Coordinates (lat, lon) | Rounded to 4 decimals |
|---|---:|---:|---|---|
| 48-453-0014 | 1 | 720 | 30.354934, -97.761737 | 30.3549, -97.7617 |
| 48-453-0021 | 4 | 732 | 30.263207, -97.712885 | 30.2632, -97.7129 |
| 48-453-1068 | 2 | 699 | 30.353840, -97.691587 | 30.3538, -97.6916 |

## Identity comparison and limits
No discrepancy was found: each recorded site ID has exactly one coordinate key after rounding to four decimal places, and no rounded coordinate key is shared by different site IDs. Thus both grouping methods yield three groups for this extract. This is a consistency check, not independent proof of physical-site continuity or a registry adjudication; no site names, histories, positional-accuracy metadata, or authoritative identity crosswalk were supplied. The analysis assumes the CSV latitude/longitude values are geographic coordinates compatible with the supplied CRS84 county polygon; the CSV has no explicit CRS metadata. County selection required both FIPS and polygon agreement. POC codes and sample-duration values remain visible in the output context; they are not used to split sites.

`results.csv` is the site-level inventory/comparison; `analysis.py` reproduces it from the read-only inputs. Discrepancy flags indicate record-key inconsistencies only, not confirmed physical merges or splits.
'''
(ws/'decision_note.md').write_text(note)
# factual state record
state={
 "objective":"Inventory 2024 physical PM2.5 monitoring-site records in Travis County, TX; compare recorded identifier grouping with latitude/longitude rounded to four decimals.",
 "definitions":{"operational_site_grain":"state FIPS + county FIPS + site_num; POC is retained as a monitor-level qualifier and is not treated as a distinct physical site.","coordinate_comparison":"lat/lon formatted to four decimal places; candidate identity check only, not proof of real-world identity.","period":"date_local calendar year 2024","geography":"Texas Travis County GEOID 48453, using FIPS 48/453 and county-polygon coverage."},
 "method":"Read CSV preserving identifier strings; filter 2024; point-in-polygon check against CRS84 county feature and require FIPS and polygon agreement; summarize site-ID-to-rounded-coordinate cardinality and rounded-coordinate-to-site-ID cardinality.",
 "inputs":[{"path":"input/pm25_daily.csv","size_bytes":25798705,"fields":"state_fips, county_fips, site_num, poc, latitude, longitude, date_local, PM2.5 daily measures and context"},{"path":"input/counties.geojson","size_bytes":357660,"provenance":"supplied county polygons; Travis GEOID 48453 has CRS84 declaration"}],
 "verified_evidence":{"rows_all":278056,"rows_2024":129923,"rows_passing_fips":2151,"rows_passing_polygon":2151,"rows_passing_both":2151,"site_ids":3,"POCs":7,"rounded_coordinate_keys":3,"discrepancy_counts":{"NO_DISCREPANCY":3}},
 "artifacts":["Workspace/results.csv","Workspace/decision_note.md","Workspace/analysis.py"],
 "completed_operations":["2024 temporal filter","county FIPS and polygon cross-check","site-level aggregation preserving POC context","identity cardinality comparison at four decimals","count reconciliation assertions"],
 "assumptions_unresolved":["CSV coordinate CRS is not specified; interpreted lat/lon as geographic coordinates compatible with CRS84 polygon based on field semantics and observed local Texas ranges.","No source history or authoritative registry was supplied; recorded site key is an operational proxy, not definitive proof of continuous physical-site identity."],
 "validation_gates":{"input_output_record_reconciled":True,"site_key_unique_in_results":True,"no_site_key_collisions_from_numeric_cast":True,"CRS_metadata_for_csv":False,"independent_identity_validation":False},
 "next_action":"No further feasible local evidence. Treat results as auditable inventory and identity-consistency screen, not independent site registry validation."
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()), 'written', [p.name for p in ws.iterdir() if p.name in {'results.csv','analysis.py','decision_note.md','skill_task_state.json'}])