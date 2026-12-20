import os, pathlib, pandas as pd, numpy as np, geopandas as gpd, json
from shapely.geometry import Point
src=pathlib.Path(os.environ['AGENT_DATA_DIR']); out=pathlib.Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(src/'hospitals.csv')
df.insert(0,'source_row',np.arange(1,len(df)+1,dtype='int64'))
# Deliberate typed numeric parsing without overwriting the raw columns.
x=pd.to_numeric(df['longitude'],errors='coerce'); y=pd.to_numeric(df['latitude'],errors='coerce')
parse_ok=x.notna() & y.notna(); finite=parse_ok & np.isfinite(x) & np.isfinite(y)
range_ok=finite & x.between(-180,180) & y.between(-90,90)
in_scope=df['state'].eq('AZ')
# Source county polygons are declared EPSG:4326 / CRS84; point coordinates are assigned EPSG:4326 conditionally.
all_counties=gpd.read_file(src/'counties.geojson')
az_counties=all_counties.loc[all_counties['STATEFP'].astype(str).str.zfill(2).eq('04')].copy()
# Use normalized string FIPS rather than numeric FIPS to preserve leading zero.
az_counties['GEOID']=az_counties['GEOID'].astype(str).str.zfill(5)
pts=gpd.GeoDataFrame(df.loc[in_scope].copy(),geometry=gpd.points_from_xy(x.loc[in_scope],y.loc[in_scope]),crs='EPSG:4326')
joined=gpd.sjoin(pts,az_counties[['GEOID','NAME','geometry']],how='left',predicate='within')
if len(joined)!=len(pts): raise RuntimeError('Spatial join changed row count; point rows may match multiple polygons')
joined=joined.rename(columns={'NAME':'county_geom'})
joined['county_fips_source5']=joined['county_fips'].astype('Int64').astype(str).str.zfill(5)
joined.loc[joined['county_fips'].isna(),'county_fips_source5']=pd.NA
joined['county_match']=joined['county'].astype(str).eq(joined['county_geom'].astype(str)) & joined['county_fips_source5'].eq(joined['GEOID'])
# Explicitly keep disagreement source fields untouched, using point-derived county for spatial summaries.
if joined['county_geom'].isna().any(): raise RuntimeError('An AZ point did not fall within a supplied Arizona county polygon')
# Row-level audit ledger covers every source row, including out-of-state scope exclusions.
check=pd.DataFrame({'source_row':df.source_row,'hospital_id':df.hospital_id,'source_state':df.state,'in_scope_AZ':in_scope,
 'coordinates_parse_ok':parse_ok,'coordinates_finite':finite,'lonlat_range_ok':range_ok,
 'inside_AZ_county':pd.Series(pd.NA,index=df.index,dtype='boolean'),
 'source_county_name_matches_spatial':pd.Series(pd.NA,index=df.index,dtype='boolean'),
 'source_county_fips_matches_spatial':pd.Series(pd.NA,index=df.index,dtype='boolean'),
 'included_in_hospital_layer':False,'exclusion_reason':'outside_requested_state','review_flag':''})
idx=joined.index
check.loc[idx,'inside_AZ_county']=joined['county_geom'].notna().to_numpy()
check.loc[idx,'source_county_name_matches_spatial']=joined['county'].astype(str).eq(joined['county_geom'].astype(str)).to_numpy()
check.loc[idx,'source_county_fips_matches_spatial']=joined['county_fips_source5'].eq(joined['GEOID']).to_numpy()
check.loc[idx,'included_in_hospital_layer']=True
check.loc[idx,'exclusion_reason']=''
check.loc[idx[~joined['county_match'].to_numpy()],'review_flag']='source_county_disagrees_with_point_overlay; inspect source attribution/coordinates'
# Include explicit duplicate ID and coordinate diagnostics in ledger.
check['hospital_id_unique']=~df.hospital_id.duplicated(keep=False)
check['duplicate_coordinates_in_scope']=False
check.loc[idx,'duplicate_coordinates_in_scope']=joined.duplicated(['latitude','longitude'],keep=False).to_numpy()
# Summary polygons based on spatially assigned county, not source county fields.
joined['beds_reported']=pd.to_numeric(joined['beds'],errors='coerce')
joined['is_open']=joined['status'].eq('OPEN')
joined['is_closed']=joined['status'].eq('CLOSED')
rows=[]
for _, c in az_counties.iterrows():
 sub=joined[joined['GEOID'].eq(c['GEOID'])]
 beds=sub['beds_reported']
 open_beds=sub.loc[sub.is_open,'beds_reported']
 rows.append({'GEOID':c['GEOID'],'county_name':c['NAME'],'hospital_records':len(sub),
 'open_records':int(sub.is_open.sum()),'closed_records':int(sub.is_closed.sum()),
 'beds_reported_sum':float(beds.sum(min_count=1)) if beds.notna().any() else np.nan,
 'beds_known_records':int(beds.notna().sum()),'beds_missing_records':int(beds.isna().sum()),
 'open_beds_reported_sum':float(open_beds.sum(min_count=1)) if open_beds.notna().any() else np.nan})
summary=az_counties.merge(pd.DataFrame(rows),on=['GEOID'],how='left',validate='one_to_one')
# use source feature attributes limited to useful county geography fields and computed summaries
summary=summary[['GEOID','NAME','STATEFP','COUNTYFP','LSAD','CENSUSAREA','hospital_records','open_records','closed_records','beds_reported_sum','beds_known_records','beds_missing_records','open_beds_reported_sum','geometry']].rename(columns={'NAME':'county_name'})
# Hospital output: retain all source fields, source row id, plus transparent overlay fields.
hosp=joined.drop(columns=['index_right','county_fips_source5']).copy()
hosp['county_geoid']=joined['GEOID'].astype(str)
hosp['county_geom']=joined['county_geom'].astype(str)
hosp['county_match']=joined['county_match'].astype(bool)
hosp=hosp.drop(columns=['GEOID'])
# Arrange with geometry last, make county_fips preserved as source numeric attribute.
hosp=gpd.GeoDataFrame(hosp,geometry='geometry',crs='EPSG:4326')
# Write audit ledger and multi-layer GeoPackage.
check.to_csv(out/'import_checks.csv',index=False)
gpkg=out/'az_hospitals.gpkg'
if gpkg.exists(): gpkg.unlink()
hosp.to_file(gpkg,layer='hospitals',driver='GPKG',index=False)
summary.to_file(gpkg,layer='county_summary',driver='GPKG',mode='a',index=False)
print('Wrote',gpkg,'bytes',gpkg.stat().st_size,'ledger',len(check))
print('Point rows',len(hosp),'county rows',len(summary),'mismatches',int((~hosp.county_match).sum()),'county totals',int(summary.hospital_records.sum()))
print('Summary rows',summary[['county_name','hospital_records','open_records','closed_records','beds_reported_sum','beds_missing_records']].to_dict('records'))