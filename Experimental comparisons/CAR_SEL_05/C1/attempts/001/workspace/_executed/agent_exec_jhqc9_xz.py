import geopandas as gpd, pandas as pd, pathlib, os, time
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=time.time()
r=gpd.read_file(D/'roads_az.gpkg', engine='pyogrio')
print('read',len(r),'sec',round(time.time()-t,1),'crs',r.crs)
print('null geometries',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'invalid',(~r.geometry.is_valid).sum())
for col in ['state_code','county_geoid','RTTYP','MTFCC']:
 print(col,'unique',r[col].nunique(),'null',r[col].isna().sum())
 print(r[col].value_counts(dropna=False).head(30).to_dict())
print('length geom types',r.geometry.geom_type.value_counts().to_dict())
print('county ids',sorted(r.county_geoid.dropna().unique()))