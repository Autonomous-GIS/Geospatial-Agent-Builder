import geopandas as gpd, pathlib, os, time
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'roads_az.gpkg'
t=time.time(); roads=gpd.read_file(p,layer='roads',columns=['LINEARID','RTTYP','MTFCC','county_geoid','geometry']); print('read',len(roads),time.time()-t,roads.county_geoid.value_counts().head(10).to_dict())
print(roads.dtypes,roads.county_geoid.isna().sum(),roads.LINEARID.duplicated().sum())
print(roads[roads.county_geoid.isin(['04013','04005'])].groupby('county_geoid').size())