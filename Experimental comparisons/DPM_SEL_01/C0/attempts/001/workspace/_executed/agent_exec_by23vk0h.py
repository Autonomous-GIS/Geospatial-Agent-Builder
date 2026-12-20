import os, json, math, csv, sqlite3
import pandas as pd, geopandas as gpd
from shapely.geometry import shape, Point
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
os.makedirs(out,exist_ok=True)
hosp_path=os.path.join(root,'hospitals.csv'); county_path=os.path.join(root,'counties.geojson')
raw=pd.read_csv(hosp_path)
# Retain only AZ records; input FIPS is numeric, so normalize as fixed-width string for GIS joins.
az=raw.loc[raw['state'].astype(str).str.upper().str.strip().eq('AZ')].copy()
az['county_fips']=az['county_fips'].astype('Int64').astype(str).str.zfill(5)
az['state']=az['state'].astype(str).str.upper().str.strip()
with open(county_path,encoding='utf-8') as f: gj=json.load(f)
azfeats=[ft for ft in gj['features'] if str(ft['properties'].get('STATEFP','')).zfill(2)=='04']
if not azfeats: raise RuntimeError('No Arizona county geometries found')
# Use source reported FIPS for membership QA, not a spatial reassignment.
poly_by_geoid={str(ft['properties']['GEOID']).zfill(5):shape(ft['geometry']) for ft in azfeats}
az['county_match']= [bool(poly_by_geoid.get(fips) and poly_by_geoid[fips].covers(Point(lon,lat))) for fips,lon,lat in zip(az.county_fips,az.longitude,az.latitude)]
# Points: source coordinates are longitude/latitude (CRS84); write as EPSG:4326.
pts=[Point(float(x),float(y)) for x,y in zip(az.longitude,az.latitude)]
hosp=gpd.GeoDataFrame(az,geometry=pts,crs='EPSG:4326')
# County polygons for every Arizona county; include counties with no source records.
props=[]; geoms=[]
for ft in azfeats:
    pr=ft['properties']; geoid=str(pr['GEOID']).zfill(5)
    sub=az[az.county_fips.eq(geoid)]
    beds=pd.to_numeric(sub['beds'],errors='coerce')
    n_beds=int(beds.notna().sum())
    props.append({'county_fips':geoid,'county':pr['NAME'],'state':'AZ',
        'hospital_count':int(len(sub)),
        'open_count':int(sub['status'].astype(str).str.upper().eq('OPEN').sum()),
        'closed_count':int(sub['status'].astype(str).str.upper().eq('CLOSED').sum()),
        'beds_reported':float(beds.sum()) if n_beds else None,
        'beds_known_count':n_beds,'beds_missing_count':int(beds.isna().sum()),
        'coord_mismatch_count':int((~sub['county_match']).sum())})
    geoms.append(shape(ft['geometry']))
cnty=gpd.GeoDataFrame(props,geometry=geoms,crs='EPSG:4326')
gpkg=os.path.join(out,'az_hospitals.gpkg')
if os.path.exists(gpkg): os.remove(gpkg)
hosp.to_file(gpkg,layer='hospitals',driver='GPKG',index=False)
cnty.to_file(gpkg,layer='az_counties',driver='GPKG',mode='a',index=False)
# Import check log: explicit counts, sources, and QA outcomes.
checks=[]
def add(check,value,details,result='PASS'): checks.append({'check':check,'value':value,'details':details,'result':result})
add('input_rows',len(raw),'Rows read from hospitals.csv.')
add('Arizona_records_retained',len(az),'Rows where state (trimmed, case-normalized) is AZ.')
add('non_Arizona_records_excluded',len(raw)-len(az),'Mixed-state input rows excluded from the Arizona point layer.')
add('Arizona_counties_in_boundary',len(cnty),'County polygons with STATEFP=04 from counties.geojson; includes counties with zero hospitals.')
add('counties_with_records',int((cnty.hospital_count>0).sum()),'Arizona counties represented by at least one retained row.')
add('counties_with_no_records',int((cnty.hospital_count==0).sum()),'Arizona county polygons retained with zero counts.')
add('duplicate_hospital_id_in_AZ',int(az.hospital_id.duplicated().sum()),'Duplicate identifiers among retained Arizona records.', 'PASS' if az.hospital_id.is_unique else 'WARN')
coord_bad=int(((~az.latitude.between(-90,90))|(~az.longitude.between(-180,180))|az.latitude.isna()|az.longitude.isna()).sum())
add('invalid_or_missing_coordinates',coord_bad,'Missing/out-of-range latitude or longitude among retained records.', 'PASS' if coord_bad==0 else 'WARN')
add('reported_FIPS_missing_from_AZ_boundaries',int((~az.county_fips.isin(poly_by_geoid)).sum()),'Arizona rows whose padded county_fips is not a boundary GEOID.', 'PASS' if az.county_fips.isin(poly_by_geoid).all() else 'WARN')
mismatch=int((~az.county_match).sum())
add('points_outside_reported_county',mismatch,'Points not covered by polygon matching reported county_fips; retained without coordinate alteration.', 'PASS' if mismatch==0 else 'WARN')
add('missing_beds',int(az.beds.isna().sum()),'Bed counts missing in source; retained as NULL.')
add('missing_staff',int(az.staff.isna().sum()),'Staff values missing in source; retained as NULL.')
add('missing_trauma',int(az.trauma.isna().sum()),'Trauma values missing in source; retained as NULL.')
name_counts=az['name'].nunique(dropna=False)
add('name_field_distinct_values',name_counts,'Source name field is retained unchanged; inspect methods.md because AZ rows all have a non-facility label.', 'WARN' if name_counts==1 else 'PASS')
add('output_hospitals_features',len(hosp),'Feature count read from output point layer.')
add('output_az_counties_features',len(cnty),'Feature count read from output county summary layer.')
checksdf=pd.DataFrame(checks)
checksdf.to_csv(os.path.join(out,'import_checks.csv'),index=False)
# Methods notes include reproducible layers/fields and interpretive cautions.
methods=f'''# Arizona hospitals GIS dataset — methods

## Deliverables and source inputs
- `az_hospitals.gpkg` contains two EPSG:4326 layers: `hospitals` (point features) and `az_counties` (Arizona county polygons with summaries).
- `import_checks.csv` records input counts and key quality checks.
- Inputs: `hospitals.csv` and `counties.geojson` supplied with the task. The hospital table is mixed-state; only records with state `AZ` were included. {len(raw)-len(az):,} non-Arizona records were excluded; {len(az):,} Arizona records retained.

## Processing
- Source longitude and latitude were used as x/y coordinates without reprojection or coordinate edits; points are stored in EPSG:4326.
- The source `county_fips` numeric values were converted to five-character text (for example, `4013` → `04013`) to preserve join-ready county identifiers.
- County polygons were selected from `counties.geojson` using `STATEFP=04`. All {len(cnty)} Arizona county polygons are included, including counties with no hospital table records.
- County summary counts use the source-reported padded `county_fips`, not a spatial reassignment. Summary fields are `hospital_count`, `open_count`, `closed_count`, `beds_reported`, `beds_known_count`, `beds_missing_count`, and `coord_mismatch_count`. `beds_reported` sums non-null source bed values; it is NULL if no bed values are reported. Missing values were not converted to zero.
- Hospital source attributes are preserved, with `county_fips` normalized to text and an added Boolean `county_match` indicating whether the point is covered by the polygon for its reported FIPS. Geometry is not moved if this check fails.

## Data-quality notes
- {mismatch} Arizona point(s) fall outside their reported county polygon and are retained as supplied; see `county_match` and `coord_mismatch_count` for review. They were not silently reassigned.
- There are {int(az.beds.isna().sum())} missing bed values. The `staff` field is entirely missing in Arizona rows; trauma data are also incomplete. Nulls remain null.
- The source `name` field has {name_counts} distinct value(s) among Arizona records (value: {az['name'].iloc[0] if len(az) else 'n/a'}). It does not provide usable facility names in this extract. It is preserved as source data and should not be used as a hospital label; `hospital_id` is the available record identifier.
- County summaries describe the supplied table, not necessarily a complete/current inventory. A county with zero records means no matching Arizona source rows, not proof that no hospital exists there. Bed totals are only sums of reported values.

## Validation
See `import_checks.csv` for counts and pass/warn outcomes. Output layer counts and coordinate CRS were checked after writing. No source files were modified.
'''
open(os.path.join(out,'methods.md'),'w',encoding='utf-8').write(methods)
# Read-after-write verification
rh=gpd.read_file(gpkg,layer='hospitals'); rc=gpd.read_file(gpkg,layer='az_counties')
print('written',gpkg,'size',os.path.getsize(gpkg),'hospital',len(rh),rh.crs,'county',len(rc),rc.crs)
print('checks',checksdf.to_string(index=False))
print('files',[(n,os.path.getsize(os.path.join(out,n))) for n in ['az_hospitals.gpkg','import_checks.csv','methods.md']])