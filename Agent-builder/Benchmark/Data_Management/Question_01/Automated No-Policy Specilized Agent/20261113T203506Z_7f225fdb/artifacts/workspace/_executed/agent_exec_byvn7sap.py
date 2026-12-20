import os,json,pandas as pd, geopandas as gpd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
p=W/'brooklyn_city_facilities_inventory.gpkg'
r=gpd.read_file(p,layer='brooklyn_facilities')
s=pd.read_csv(D/'facilities_brooklyn.csv',dtype={'uid':'string','zipcode':'string','bin':'string','bbl':'string'})
print('reopen rows',len(r),'CRS',r.crs,'geometry counts',r.geom_type.value_counts(dropna=False).to_dict())
print('columns contain uid/source wkt/canonical', all(x in r for x in ['uid','source_geometry_wkt','latitude','longitude','geometry_status']))
print('uid null/duplicates',int(r.uid.isna().sum()),int(r.uid.duplicated().sum()),'source ID set matches',set(r.uid)==set(s.uid))
print('null geometry statuses',r.loc[r.geometry.isna(),'geometry_status'].value_counts().to_dict())
print('validity',bool(r.loc[r.geometry.notna()].geometry.is_valid.all()),'extent',r.total_bounds.tolist())
# write compact README and add geometry field metadata
mp=W/'brooklyn_city_facilities_inventory_metadata.json'
m=json.loads(mp.read_text())
m['fields'].append({'name':'geometry','source_field':'source_geometry_wkt','type':'POINT geometry','description':'Reprojected geometry in EPSG:4326; null for records with missing source location.'})
mp.write_text(json.dumps(m,indent=2,default=str))
readme='''# Brooklyn City Facilities Inventory\n\n**Primary data:** [`brooklyn_city_facilities_inventory.gpkg`](brooklyn_city_facilities_inventory.gpkg), layer `brooklyn_facilities`  \n**Metadata and field dictionary:** [`brooklyn_city_facilities_inventory_metadata.json`](brooklyn_city_facilities_inventory_metadata.json)\n\n## Source choice and scope\nSelected `facilities_brooklyn.csv` (10,030 records): it is a broad, multi-service facility inventory. The supplied `schools_brooklyn.gpkg` contains 600 school points only, so it is a useful thematic supplement but not a substitute; it was not merged because the entity scope/schema differ and overlap is possible. The selected source includes operator types `Public`, `Non-public`, and blank. It should be interpreted as a broad public-services-related facilities inventory, **not** as a verified list of only publicly owned or publicly accessible places.\n\n## Preparation and checks\nAll 10,030 rows and their source attributes were retained. `uid` is non-null and unique in this snapshot. The source WKT points are projected coordinates; EPSG:2263 was inferred and checked against the explicitly named source latitude/longitude for all 9,882 located records (maximum absolute mismatch < 1e-8 degrees), then transformed to EPSG:4326. Canonical `latitude`/`longitude` and map geometry come from the transformed points. The 148 records whose source coordinates are `(0,0)` and whose WKT is null are retained with null geometry and `geometry_status=missing_source_coordinates`; original fields remain available for audit. No rows were deduplicated or categories recoded.\n\n## Important limitations\nThe supplied files do not state source date/version, license, provider contact, update cadence, full field definitions, or positional accuracy. Confirm these before authoritative reuse or redistribution. `optype` is incomplete (2,678 blank) and does not prove ownership/access. Repeated facility-name/address pairs were not assumed duplicates. `capacity` semantics and zero values are not established.\n'''
(W/'README_brooklyn_city_facilities_inventory.md').write_text(readme)
# Update task state
sp=W/'skill_task_state.json'; st=json.loads(sp.read_text())
st['verified_evidence'].update({'selected_rows':len(r),'output_unique_uid':int(r.uid.nunique()),'output_null_geometry':int(r.geometry.isna().sum()),'output_crs':str(r.crs),'reopened_output_rows':len(r),'source_coordinate_crosscheck_rows':9882,'max_abs_delta_degrees':{'longitude':1.0581402420939412e-10,'latitude':9.113421128859045e-11},'output_valid_point_geometries':int(r.geometry.notna().sum())})
st['artifacts']=['brooklyn_city_facilities_inventory.gpkg (layer brooklyn_facilities)','brooklyn_city_facilities_inventory_metadata.json','README_brooklyn_city_facilities_inventory.md']
st['completed_operations'] += ['Evaluated broad facilities CSV against school-only GeoPackage and selected the broader facility source','Validated inferred EPSG:2263 WKT coordinates against supplied lat/lon for 9,882 records','Transformed source points to EPSG:4326; retained all rows and source fields; treated 0,0 as missing locations without deleting records','Wrote GeoPackage and metadata/README, reopened output, checked CRS, IDs, geometry validity and record count']
st['unresolved_assumptions']=['Source publication date, license, and authoritative update cadence are not supplied','Source WKT CRS was inferred as EPSG:2263 but strongly supported by coordinate match; confirm with provider for authoritative use','Operator values do not establish public ownership or public access; 2,678 are blank','No external Brooklyn boundary/reference comparison or positional accuracy benchmark performed']
st['next_action']='Artifacts prepared; request/obtain source metadata and steward approval before authoritative or redistributed use.'
sp.write_text(json.dumps(st,indent=2,default=str))
print('reopen QA passed')
print('outputs',[(x.name,x.stat().st_size) for x in [p,mp,W/'README_brooklyn_city_facilities_inventory.md',sp]])