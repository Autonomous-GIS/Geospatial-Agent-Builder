import json,os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['validation_gates']=[
 {"gate":"Source-to-map measure and units","status":"passed","evidence":"A matches source age65_share_pct; B matches age65_count_estimate; audited all keys."},
 {"gate":"Geographic keys, geometry, missingness","status":"passed","evidence":"69 unique keys in all layers; one-to-one joins; identical draft geometries; 54 valid shares and 15 nulls preserved as no data."},
 {"gate":"Calculations and top result","status":"passed","evidence":"Share recomputed as age65_count_estimate / total_population_estimate * 100; top BK0504 4,752/16,410=28.957952%; Bay Ridge count 16,669, share 19.648035%."},
 {"gate":"Map legend, projection, appearance, export","status":"passed","evidence":"Unclassed sequential 0–30% choropleth, separate no-data gray, EPSG:2263 display; exported PNG visually reviewed and signature/dimensions verified."},
 {"gate":"ACS uncertainty and NTA aggregation","status":"conditional limitation","evidence":"Supplied metadata says estimates are tract-aggregated, not official NTA estimates; sampling MOEs not propagated, so ranking uncertainty unresolved."}
]
s['verified_evidence'].append({"item":"Final artifact QA: output PNG and CSV exist; PNG signature/dimensions valid; CSV has 69 rows, 54 nonnull percentages; first row is highest-share BK0504.","provenance":"Workspace artifact file checks and CSV readback."})
s['next_action']='None; report conditional inference and deliver map and table.'
p.write_text(json.dumps(s,indent=2))
print('task state finalized')