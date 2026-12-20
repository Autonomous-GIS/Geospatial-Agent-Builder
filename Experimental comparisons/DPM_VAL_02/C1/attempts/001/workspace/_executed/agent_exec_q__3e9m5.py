import os, pandas as pd, geopandas as gpd
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']; audit=pd.read_csv(os.path.join(W,'tx_hospital_county_audit.csv'),dtype={'recorded_county_fips':str,'mapped_county_fips':str})
# Point layer mirrors audit fields and avoids duplicated/suffixed source columns.
sub=audit.loc[audit.audit_status.ne('MATCH')].copy()
ex=gpd.GeoDataFrame(sub,geometry=gpd.points_from_xy(sub.longitude,sub.latitude),crs='EPSG:4326')
p=os.path.join(W,'tx_hospital_exceptions.gpkg')
if os.path.exists(p): os.remove(p)
ex.to_file(p,layer='hospital_exceptions',driver='GPKG',index=False)
r=gpd.read_file(p,layer='hospital_exceptions')
print(r.shape, list(r.columns),r.crs,r.audit_status.value_counts().to_dict(),r.hospital_id.nunique())