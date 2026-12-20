import os, pandas as pd, geopandas as gpd, numpy as np, json
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
df=pd.read_csv(os.path.join(base,'hospitals.csv'))
all_n=len(df); az=df[df['state'].astype(str).str.upper().eq('AZ')].copy()
# Preserve integer IDs and values; stable county GEOID field supports join.
az['county_geoid']=az['county_fips'].astype('Int64').astype(str).str.zfill(5)
# source coords are longitude/latitude, use WGS 84 geographic CRS
hosp=gpd.GeoDataFrame(az, geometry=gpd.points_from_xy(az['longitude'],az['latitude']), crs='EPSG:4326')
counties=gpd.read_file(os.path.join(base,'counties.geojson'))
azc=counties[counties['STATEFP'].astype(str).eq('04')].copy()
# enrich canonical county keys, summaries by source-reported FIPS
azc['county_geoid']=azc['GEOID'].astype(str)
summary=az.groupby('county_geoid',dropna=False).agg(
 hospital_count=('hospital_id','size'),
 open_count=('status',lambda x:(x=='OPEN').sum()),
 closed_count=('status',lambda x:(x=='CLOSED').sum()),
 known_beds_sum=('beds','sum'),
 records_with_beds=('beds','count'),
 records_missing_beds=('beds',lambda x:x.isna().sum()),
).reset_index()
azc=azc.merge(summary,on='county_geoid',how='left',validate='one_to_one')
for c in ['hospital_count','open_count','closed_count','known_beds_sum','records_with_beds','records_missing_beds']:
 azc[c]=azc[c].fillna(0)
azc[c for c in []] if False else None
for c in ['hospital_count','open_count','closed_count','records_with_beds','records_missing_beds']:
 azc[c]=azc[c].astype('int64')
# geometry quality and spatial validation
join=gpd.sjoin(hosp[['hospital_id','county_geoid','geometry']],azc[['GEOID','NAME','geometry']],how='left',predicate='within')
inside=join['GEOID'].notna()
mismatch=join[inside & join['county_geoid'].ne(join['GEOID'])]
# Checks manifest
checks=[]
def add(check,status,n,details,ids=''):
 checks.append({'check':check,'status':status,'count':int(n),'details':details,'affected_hospital_ids':ids})
add('input_records', 'INFO', all_n,'All rows in hospitals.csv; the source table contains five states.')
add('Arizona_records_selected','PASS',len(hosp),f"Selected rows where state == AZ; excluded {all_n-len(hosp)} non-Arizona rows.")
add('geometry_created','PASS',len(hosp),'Point geometry created as (longitude, latitude), assigned EPSG:4326 (WGS 84).')
add('coordinates_missing_or_nonfinite','PASS' if np.isfinite(hosp[['latitude','longitude']].to_numpy()).all() else 'FAIL',int((~np.isfinite(hosp[['latitude','longitude']].to_numpy())).any(axis=1).sum()),'Missing/non-finite latitude or longitude among selected rows.')
valid_range=hosp.longitude.between(-180,180)&hosp.latitude.between(-90,90)
add('coordinates_out_of_lonlat_range','PASS' if valid_range.all() else 'FAIL',int((~valid_range).sum()),'Coordinates checked against geographic longitude/latitude limits.')
add('duplicate_hospital_ids','PASS' if hosp.hospital_id.is_unique else 'REVIEW',int(hosp.hospital_id.duplicated().sum()),'Duplicate hospital_id values in Arizona subset.')
add('duplicate_coordinate_pairs','INFO',int(hosp[['latitude','longitude']].duplicated().sum()),'Exact duplicate latitude/longitude pairs in Arizona subset.')
add('points_within_arizona_county_coverage','PASS' if inside.all() else 'FAIL',int((~inside).sum()),'Point-in-polygon check against supplied Arizona county polygons; boundary points are not included by within predicate.')
add('reported_county_fips_vs_point_county','REVIEW',len(mismatch),'Reported county_fips differs from county polygon containing point; source county/FIPS retained unchanged.',','.join(map(str,mismatch.hospital_id.tolist())))
# county/name/fips match
mapnames=dict(zip(azc.GEOID,azc.NAME))
name_mismatch=hosp[hosp.apply(lambda r: mapnames.get(r.county_geoid)!=r.county,axis=1)]
add('reported_county_name_vs_fips','PASS' if len(name_mismatch)==0 else 'REVIEW',len(name_mismatch),'County name and county_fips compared with supplied Arizona county reference.')
add('missing_beds','INFO',int(hosp.beds.isna().sum()),'Missing bed counts retained as null; county known_beds_sum excludes missing values.')
add('missing_staff','INFO',int(hosp.staff.isna().sum()),'Staff values are null; retained without imputation.')
add('counties_without_reported_hospitals','INFO',int((azc.hospital_count==0).sum()),'Arizona counties with zero source records after summary by reported county_fips.',','.join(azc.loc[azc.hospital_count==0,'GEOID'].astype(str).tolist()))
add('closed_records','INFO',int((hosp.status=='CLOSED').sum()),'Closed records retained; use status field to filter active facilities.')
# county validity
add('invalid_county_geometries','PASS' if azc.geometry.is_valid.all() else 'REVIEW',int((~azc.geometry.is_valid).sum()),'Validity check on supplied Arizona county polygon geometries.')
# Write GPKG layers
path=os.path.join(out,'az_hospitals.gpkg')
if os.path.exists(path): os.remove(path)
hosp.to_file(path,layer='hospitals',driver='GPKG',index=False)
azc.to_file(path,layer='county_summary',driver='GPKG',index=False)
pd.DataFrame(checks).to_csv(os.path.join(out,'import_checks.csv'),index=False)
print('saved',path, 'hosp',len(hosp),'county',len(azc),'checks',len(checks))
print('mismatch',mismatch[['hospital_id','county_geoid','GEOID']].to_dict('records'))
print('beds missing',hosp.beds.isna().sum(),'state county count',hosp.county_geoid.nunique(),'coverage counties',len(azc))
print(azc[['GEOID','NAME','hospital_count','open_count','closed_count','known_beds_sum','records_with_beds','records_missing_beds']].sort_values('GEOID').to_string(index=False))