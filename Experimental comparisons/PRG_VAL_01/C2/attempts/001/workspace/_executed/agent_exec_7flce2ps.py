import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
rp=w/'pa_data_test_report.json'; r=json.loads(rp.read_text())
for c in r['checks']:
 if c['name']=='test_geographic_crs_geometry_and_pennsylvania_extent':
  c['meaning']='CRS metadata present; nonempty valid areal polygons; transformed WGS84 extent lies in a broad Pennsylvania screening envelope.'
r['summary']='8 pytest checks passed; checks establish internal cross-file consistency and basic geographic plausibility, not independent verification of ACS estimates or source vintage.'
rp.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
np=w/'validation_notes.md'; s=np.read_text()
s=s.replace('The polygon layer has no null or empty geometry and no invalid geometries in the tested snapshot.', 'The polygon layer records EPSG:4326 and has no null or empty geometry or invalid geometries in the tested snapshot. The test requires CRS metadata, transforms to WGS84, and checks a broad PA screening envelope; the CRS label itself is not independently certified. Polygon and MultiPolygon geometries are accepted.')
s=s.replace('The code assumes the supplied GPKG\'s EPSG:4326 label is the intended CRS; no relabeling or geometry repair was performed.', 'The GPKG reports EPSG:4326; coordinate interpretation is screened using its CRS metadata, a WGS84 extent, and the embedded internal-point controls, but the CRS assignment has no independent authoritative confirmation. No CRS relabeling or geometry repair was performed.')
np.write_text(s)
sp=w/'skill_task_state.json'; st=json.loads(sp.read_text())
st['selected_method']='Dataset-specific pytest tests: required schema, unique one-to-one GEOID match, component/name agreement, CRS-present polygon checks and WGS84 extent plausibility, embedded Census internal-point containment, numeric parsing and count hierarchy, plus mutation-like assertion checks.'
st['validation_gates']['basic_geometry_and_location']='PASS: defined CRS, valid polygon geometries, WGS84 bounds in broad PA screening envelope, all embedded internal points covered; independent CRS/control verification unavailable'
sp.write_text(json.dumps(st,indent=2)+'\n')
print('updated report/notes/state')