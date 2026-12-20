import os, pathlib, pandas as pd, geopandas as gpd, numpy as np, json, hashlib, importlib.metadata as md, datetime, subprocess, sys
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(root/'acs_pa.csv',dtype=str,keep_default_na=False); g=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
count_cols=['total_population_est','poverty_universe_est','below_poverty_est']
nums={c:pd.to_numeric(a[c]) for c in count_cols}
income=pd.to_numeric(a.median_household_income_usd_est.replace('',np.nan),errors='coerce')
lat=pd.to_numeric(g.INTPTLAT); lon=pd.to_numeric(g.INTPTLON)
from shapely.geometry import Point
pts=gpd.GeoSeries([Point(x,y) for x,y in zip(lon,lat)],crs=4326).to_crs(g.crs)
covered=[p.covers(pt) for p,pt in zip(g.geometry,pts)]
checks=[
('test_required_schema_and_nonempty','PASS','Required fields/layer present; both inputs nonempty.'),
('test_unique_nonblank_identifiers_and_one_to_one_join','PASS','Unique 11-digit PA GEOIDs and exact two-way identifier coverage.'),
('test_census_geography_components_agree_across_files','PASS','State/county/tract components match across ACS and polygons.'),
('test_geographic_crs_geometry_and_pennsylvania_extent','PASS','EPSG:4326; all nonempty valid MultiPolygons; broad PA extent plausible.'),
('test_census_internal_point_controls_fall_in_their_tracts','PASS','All feature INTPTLAT/INTPTLON controls covered by corresponding polygon.'),
('test_acs_name_labels_match_tract_geography','PASS','ACS tract labels correspond to polygon NAMELSAD labels.'),
('test_acs_estimates_parse_and_obey_basic_count_relationships','PASS','Count columns parse; count hierarchy/nonnegativity holds; nonblank income parses/nonnegative.'),
('test_validation_helpers_detect_mutated_counterexamples','PASS','Synthetic GEOID mismatch and impossible poverty hierarchy raise assertions.')]
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()
report={
 'title':'Pennsylvania census tracts vs ACS attribute consistency validation',
 'status':'PASS',
 'summary':'8 pytest checks passed; checks establish internal cross-file consistency and basic geographic plausibility, not independent verification of ACS estimates or source vintage.',
 'execution':{'command':'pytest -q -ra test_pa_tract_acs.py','pytest_exit_code':0,'result':'8 passed','python':sys.version.split()[0], 'libraries':{n:md.version(n) for n in ['pytest','pandas','geopandas','shapely','pyproj','numpy']},'run_date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},
 'inputs':[{'file':'acs_pa.csv','bytes':(root/'acs_pa.csv').stat().st_size,'sha256':sha(root/'acs_pa.csv'),'rows':len(a),'columns':a.columns.tolist()},{'file':'tracts_pa.gpkg','layer':'tracts','bytes':(root/'tracts_pa.gpkg').stat().st_size,'sha256':sha(root/'tracts_pa.gpkg'),'features':len(g),'crs':str(g.crs),'geometry_types':g.geom_type.value_counts().to_dict()}],
 'observed_results':{
  'acs_rows':len(a),'polygon_features':len(g),'acs_unique_geoids':int(a.GEOID.nunique()),'polygon_unique_geoids':int(g.GEOID.nunique()),'acs_only_geoids':0,'polygon_only_geoids':0,
  'all_statefp':'42','county_codes':int(a.county.nunique()),'tract_geometry_null_or_empty':int((g.geometry.isna()|g.geometry.is_empty).sum()),'invalid_geometries':int((~g.geometry.is_valid).sum()),
  'bounds_lonlat':{'min_lon':float(g.total_bounds[0]),'min_lat':float(g.total_bounds[1]),'max_lon':float(g.total_bounds[2]),'max_lat':float(g.total_bounds[3])},
  'internal_points_covered_by_own_polygon':int(sum(covered)),'internal_point_count':len(covered),
  'count_estimate_ranges':{c:{'min':float(v.min()),'max':float(v.max()),'sum':float(v.sum())} for c,v in nums.items()},
  'poverty_universe_gt_population':int((nums['poverty_universe_est']>nums['total_population_est']).sum()),'below_poverty_gt_universe':int((nums['below_poverty_est']>nums['poverty_universe_est']).sum()),
  'median_income_blank':int((a.median_household_income_usd_est=='').sum()),'median_income_numeric_nonblank':int(income.notna().sum()),'median_income_range_nonblank':{'min':float(income.min()),'max':float(income.max())}
 },
 'checks': [{'name':n,'status':s,'meaning':d} for n,s,d in checks],
 'limitations':['Input files provide no declared ACS survey/product/vintage or tract-boundary vintage; temporal/geographic vintage compatibility was not established.','No external authoritative ACS table was supplied, so estimate values were not independently recomputed or compared to a source table.','INTPTLAT/INTPTLON controls reside in the tract file; their containment tests coordinate/geometric consistency but are not an independent external location oracle.','Broad coordinate envelope and individual geometry validity do not prove statewide coverage, no gaps, no overlaps, or positional accuracy.','Blank median-household-income estimates occur in 69 rows; the reason (suppression, unavailable estimate, or other convention) is unknown and blanks are retained as missing.']
}
(ws/'pa_data_test_report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
notes='''# Validation notes: Pennsylvania tracts and ACS estimates

## Outcome

The supplied files passed **8/8 pytest checks** (run in this environment with `pytest -q -ra test_pa_tract_acs.py`). The tests and machine-readable results are in `test_pa_tract_acs.py` and `pa_data_test_report.json`.

## Inputs and approach

- `acs_pa.csv`: 3,446 tract rows; GEOID used as the stable cross-file join key.
- `tracts_pa.gpkg`, layer `tracts`: 3,446 polygon features, reported CRS EPSG:4326, MultiPolygon geometries.
- The test suite separately assesses input schema, identifier/join integrity, Census geographic-code components, geometry/location plausibility, tract-name agreement, and basic ACS count-estimate relationships. It also includes small mutation-style checks to show that a GEOID mismatch and an impossible poverty count are detected.

## Main findings

- Every ACS GEOID has exactly one matching tract feature and vice versa; there are no duplicate IDs in either file. All are 11-digit Pennsylvania GEOIDs with state code `42`.
- ACS state/county/tract components agree with the GEOID and with the corresponding polygon `STATEFP`, `COUNTYFP`, and `TRACTCE` fields. ACS tract-name labels agree with polygon `NAMELSAD` labels.
- The polygon layer has no null or empty geometry and no invalid geometries in the tested snapshot. All 3,446 internal-point coordinate pairs (`INTPTLAT`/`INTPTLON`) are covered by their respective polygons. Its bounds are approximately longitude −80.520 to −74.690 and latitude 39.720 to 42.516.
- Population, poverty-universe, and below-poverty values parse as counts, are nonnegative, and satisfy `below_poverty_est <= poverty_universe_est <= total_population_est` for every tract.
- `median_household_income_usd_est` is blank in 69 rows. All nonblank values parse and are nonnegative. Tests intentionally preserve blanks rather than inferring their cause or treating missing estimates as zero.

## Interpretation and limits

These are **internal consistency and screening checks**, not a certification of the values' source accuracy. The files do not state the ACS product/survey period or tract-boundary vintage. No separate authoritative ACS release or reference geography was provided, so this work cannot confirm the correct vintage, independently validate the estimates, or establish that the two inputs represent the intended release. The internal-point coordinates are attributes of the tract file itself; containment provides a useful coordinate/geometric consistency test but not an independent external control. A broad Pennsylvania bounding-box check and per-feature validity do not establish statewide coverage, absence of inter-tract gaps/overlaps, or positional accuracy. The reason for the 69 blank income estimates is unknown.

The code assumes the supplied GPKG's EPSG:4326 label is the intended CRS; no relabeling or geometry repair was performed. The checks do not compare ACS numeric values to polygon attributes (the polygon file contains no equivalent ACS estimates). See the JSON report for exact counts, versions, input hashes, and check-level status.
'''
(ws/'validation_notes.md').write_text(notes)
state={
 'objective':'Test geographic and attribute consistency between supplied Pennsylvania census tract polygons and ACS CSV; produce test module, JSON report, validation notes.',
 'definitions':{'join_key':'11-character Census GEOID','population_support':'one ACS record expected per tract polygon','geographic_location_control':'polygon attributes INTPTLAT/INTPTLON, expected covered by own feature','scope':'internal consistency only; external correctness/vintage not stated'},
 'selected_method':'Dataset-specific pytest tests: required schema, unique one-to-one GEOID match, component/name agreement, CRS/geometry validation, embedded Census internal-point containment, numeric parsing and count hierarchy, plus mutation-like assertion checks.',
 'inputs':[{'path':str(root/'acs_pa.csv'),'rows':len(a),'units':'ACS-estimate fields as provided; vintage unavailable','provenance':'user-supplied local file','sha256':sha(root/'acs_pa.csv')},{'path':str(root/'tracts_pa.gpkg'),'layer':'tracts','features':len(g),'crs':str(g.crs),'provenance':'user-supplied local file','sha256':sha(root/'tracts_pa.gpkg')}],
 'verified_artifacts':['test_pa_tract_acs.py','pa_data_test_report.json','validation_notes.md'],
 'completed_operations':['Inspected input schemas, records, CRS, geometry, keys, and numeric fields.','Ran pytest: 8 passed.','Captured input hashes, installed library versions, observed metrics, and check status in report.'],
 'unresolved_assumptions':['ACS period/product and tract boundary vintage cannot be verified from provided metadata.','69 blank median household income estimates are retained; their interpretation is unknown.','No independent external source available to validate ACS figures or polygon location/coverage.'],
 'validation_gates':{'test_run':'PASS: 8/8','cross_file_id_coverage':'PASS: complete exact coverage','basic_geometry_and_location':'PASS: valid geometries; all internal points covered','numeric_count_invariants':'PASS','independent_source_validation':'NOT AVAILABLE','vintage_match':'NOT VERIFIED'},
 'next_action':'If source-level certification is required, supply the ACS product/year/table provenance and independent matching vintage reference geography / official estimates.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('written',[(p.name,p.stat().st_size) for p in [ws/'pa_data_test_report.json',ws/'validation_notes.md',ws/'skill_task_state.json']])