import os, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']+'/tracts_az.gpkg'; g=gpd.read_file(p)
g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')]
print('Pinal',len(g),g.GEOID.nunique(),g.is_valid.sum(),g.crs)
print(g[['GEOID','ALAND']].sort_values('GEOID').head().to_string(index=False))
