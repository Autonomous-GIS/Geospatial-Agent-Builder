import geopandas as gpd, pandas as pd, os, shapely
D=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(D+'/roads_pa.gpkg', where="county_geoid = '42027'")
print('shapely',shapely.__version__,'rows',len(r),'types',r.geom_type.value_counts().to_dict(),'null',r.geometry.isna().sum())
print(r.crs,r[['RTTYP','MTFCC']].value_counts().head(15).to_string())
print('sum degrees',r.to_crs(26918).length.sum()/1000)
