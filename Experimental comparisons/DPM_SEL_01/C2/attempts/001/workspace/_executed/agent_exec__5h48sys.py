import os,pathlib,geopandas as gpd,pandas as pd,numpy as np,json
out=pathlib.Path(os.environ['AGENT_WORKSPACE']); gp=out/'az_hospitals.gpkg'
h=gpd.read_file(gp,layer='hospitals'); c=gpd.read_file(gp,layer='county_summary'); q=pd.read_csv(out/'import_checks.csv')
print('layers read',len(h),len(c),'CRS',h.crs,c.crs,'types',h.geom_type.value_counts().to_dict(),c.geom_type.value_counts().to_dict())
print('hosp bounds',h.total_bounds,'null/empty/invalid',h.geometry.isna().sum(),h.geometry.is_empty.sum(),(~h.geometry.is_valid).sum())
print('county bounds',c.total_bounds,'null/empty/invalid',c.geometry.isna().sum(),c.geometry.is_empty.sum(),(~c.geometry.is_valid).sum())
print('id unique',h.hospital_id.nunique(), 'county sums',c.hospital_records.sum(),c.open_records.sum(),c.closed_records.sum(),'points open closed',h.status.value_counts().to_dict())
print('county summary',c[['county_name','hospital_records','open_records','closed_records','beds_reported_sum','beds_known_records','beds_missing_records']].sort_values('county_name').to_string(index=False))
print('audit rows/scope',len(q),int(q.in_scope_AZ.sum()),int(q.included_in_hospital_layer.sum()),q.exclusion_reason.value_counts(dropna=False).to_dict())
print('audit flags',q.review_flag.value_counts().to_dict())
print('conflicts',h.loc[~h.county_match,['hospital_id','county','county_fips','county_geom','county_geoid','longitude','latitude']].to_dict('records'))
print('coord check roundtrip errors',float((h.geometry.x-h.longitude).abs().max()),float((h.geometry.y-h.latitude).abs().max()))
print('field list',h.columns.tolist())
