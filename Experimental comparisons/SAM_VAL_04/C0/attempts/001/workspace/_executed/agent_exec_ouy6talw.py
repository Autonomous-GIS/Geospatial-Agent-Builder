import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')
with open(p) as f: print(f.readline().strip()); print(f.readline().strip())
import geopandas as gpd
x=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'),rows=3); print(x.GEOID.dtype,repr(x.GEOID.iloc[0]))