import geopandas as gpd,os
b=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="COUNTYFP='027' AND STATEFP='42'")
print(len(t),t.crs,t[['GEOID','NAME','ALAND']].head().to_string(index=False))
r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'",columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
print('roads county',len(r),r.crs,r.geometry.geom_type.value_counts().to_dict())
print(r[['RTTYP','MTFCC']].value_counts(dropna=False).head(25).to_string())
print('bounds', t.total_bounds, r.total_bounds)