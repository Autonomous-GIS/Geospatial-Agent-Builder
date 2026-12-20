import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'skill_task_state.json'
s=json.loads(p.read_text())
s['completed_operations'].append('Final artifact audit: inspected GeoPackage SQLite CRS/extent and row count; reopened with GeoPandas; matched output record IDs and selected source attributes exactly against source snapshot; confirmed CRS EPSG:4326 and geometry/status counts.')
s['validation_gates']=['PASS: output GeoPackage reopened, contains 10,030 records, reports EPSG:4326, and has valid point geometry for 9,882 records with 148 intentional null geometries.','PASS: 10,030 unique non-null uid values and exact source/output matching for retained identifiers and representative original attributes.','PASS: transformed source locations cross-check against named latitude/longitude in 9,882 records at <1e-8 degree maximum difference.','OPEN: provider confirmation of source CRS, date/version, license, field definitions/update cadence, and suitability/accuracy remains needed before authoritative use.']
p.write_text(json.dumps(s,indent=2,default=str))
print('state updated')