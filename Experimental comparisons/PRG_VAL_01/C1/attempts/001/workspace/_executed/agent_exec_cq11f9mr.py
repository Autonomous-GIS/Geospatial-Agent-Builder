import os,json,xml.etree.ElementTree as ET, pandas as pd, geopandas as gpd, numpy as np, pytest, shapely, pyproj, sys
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(d/'acs_pa.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
g=gpd.read_file(d/'tracts_pa.gpkg')
root=ET.parse(w/'pytest-results.xml').getroot(); cases=[]
for tc in root.iter('testcase'):
 children=list(tc); st='passed' if not children else ('skipped' if any(x.tag=='skipped' for x in children) else 'failed')
 case={'name':tc.attrib.get('name'),'status':st,'duration_seconds':float(tc.attrib.get('time',0))}
 if st=='failed':
  fail=next(x for x in children if x.tag=='failure'); case['failure']=fail.attrib.get('message','')
 cases.append(case)
# independent report details
ag=set(a.GEOID.astype(str)); gg=set(g.GEOID.astype(str))
report={
 'report_title':'Pennsylvania census tract and ACS consistency test report',
 'run_status':'passed' if all(x['status']=='passed' for x in cases) else 'failed',
 'test_summary':{'passed':sum(x['status']=='passed' for x in cases),'failed':sum(x['status']=='failed' for x in cases),'skipped':sum(x['status']=='skipped' for x in cases),'total':len(cases),'framework':'pytest'},
 'tests':cases,
 'inputs':{
  'tracts':{'file':'tracts_pa.gpkg','bytes':(d/'tracts_pa.gpkg').stat().st_size,'features':len(g),'crs':str(g.crs),'geometry_types':{str(k):int(v) for k,v in g.geom_type.value_counts().items()},'valid_geometries':int(g.geometry.is_valid.sum()),'null_geometries':int(g.geometry.isna().sum()),'empty_geometries':int(g.geometry.is_empty.sum()),'unique_counties':int(g.COUNTYFP.nunique()),'geographic_bounds_lonlat':[float(x) for x in g.total_bounds], 'zero_land_area_feature_count':int((g.ALAND==0).sum())},
  'acs':{'file':'acs_pa.csv','bytes':(d/'acs_pa.csv').stat().st_size,'rows':len(a),'unique_geoids':int(a.GEOID.nunique()),'missing_median_income':int(a.median_household_income_usd_est.isna().sum()),'attribute_ranges':{c:{'min':float(a[c].min()),'max':float(a[c].max()),'null_count':int(a[c].isna().sum())} for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']}}
 },
 'cross_dataset':{'geoid_match':gg==ag,'boundary_only_geoid_count':len(gg-ag),'acs_only_geoid_count':len(ag-gg),'tract_count':len(g),'acs_row_count':len(a),'unique_boundary_geoids':len(gg),'unique_acs_geoids':len(ag)},
 'runtime':{'python':sys.version.split()[0],'pandas':pd.__version__,'geopandas':gpd.__version__,'shapely':shapely.__version__,'pyproj':pyproj.__version__}
}
(w/'pa_data_test_report.json').write_text(json.dumps(report,indent=2)+'\n')
notes='''# Validation notes: Pennsylvania tracts and ACS

## Scope and execution

The test suite in `test_pa_tract_acs.py` was run against the read-only inputs `tracts_pa.gpkg` and `acs_pa.csv` using pytest. Result: **7 passed, 0 failed**. Per-test outcomes, dataset measurements, runtime versions, and the GEOID reconciliation are recorded in `pa_data_test_report.json`.

Run again with:

```bash
pytest -q test_pa_tract_acs.py
```

By default the tests resolve inputs from `AGENT_DATA_DIR`. Optional `PA_TRACTS_PATH` and `PA_ACS_PATH` environment variables can point to alternate files.

## Checks performed

- Required vector and ACS columns, nonempty inputs, unique/non-null GEOIDs.
- Polygon geometry presence, validity, non-emptiness, expected EPSG:4326 CRS, and internal-point coordinates covered by their corresponding tract geometry.
- Broad Pennsylvania longitude/latitude envelope checks to catch gross mislocation or coordinate-axis swaps. This envelope is deliberately not a precise state-boundary test.
- State/county/tract FIPS concatenation and formatting on both inputs; Pennsylvania state FIPS `42`.
- Exact, one-to-one equality of the tract and ACS GEOID sets.
- ACS estimate numeric/finite/nonnegative checks and logical population/poverty ordering (`below_poverty <= poverty_universe <= total_population`). Count estimates are expected to be whole persons.

## Observations and interpretation

Both inputs contain 3,446 distinct tract keys and their GEOID sets match exactly. The boundary layer uses EPSG:4326 and has 3,446 valid, nonempty multipolygons across 67 county codes. The reported geographic bounds are approximately -80.520 to -74.690 longitude and 39.720 to 42.516 latitude. All supplied tract internal points lie within/on their respective geometries.

There are 69 missing median-household-income estimates. These are retained as permissible missing/suppressed estimates; the tests do not require income to be present. One Census feature (GEOID `42049990000`) has zero land area but positive water area; this is a water tract and is not treated as an error.

## Limits

These tests establish internal consistency of the supplied boundary and ACS files, not their authoritative correctness. The geographic envelope is a coarse sanity check rather than a comparison against a separately sourced Pennsylvania boundary. The suite does not validate ACS vintage, margin-of-error fields, methodology, population totals against an external benchmark, or exact correspondence of the `NAME` text to official county/tract naming beyond required broad labels. It does not repair inputs or write to them. All tests are deterministic for the supplied files; changed source data could legitimately change counts and summary values.
'''
(w/'validation_notes.md').write_text(notes)
# discard incidental intermediate runner outputs
for p in [w/'pytest-results.xml']:
 if p.exists(): p.unlink()
print('created report and notes; status',report['run_status'],report['test_summary'])
print('report bytes',(w/'pa_data_test_report.json').stat().st_size,'notes bytes',(w/'validation_notes.md').stat().st_size)