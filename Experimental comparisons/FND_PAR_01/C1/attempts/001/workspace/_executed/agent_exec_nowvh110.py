import geopandas as gpd, os, pandas as pd, fiona
p=os.environ['AGENT_DATA_DIR']+'/roads_tx.gpkg'
try:
 r=gpd.read_file(p,layer='roads',where="county_geoid='48453'", columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid','geometry'], engine='pyogrio')
except Exception as e:
 print(type(e).__name__,e); r=gpd.read_file(p,layer='roads',where="county_geoid='48453'")
print(r.shape,r.crs,r.geom_type.value_counts().to_dict());print(r[['RTTYP','MTFCC']].value_counts(dropna=False).to_string()); print('linearid dup',r.LINEARID.duplicated().sum(),'geometry dup',r.geometry.to_wkb().duplicated().sum()); print(r.head(3).to_string())