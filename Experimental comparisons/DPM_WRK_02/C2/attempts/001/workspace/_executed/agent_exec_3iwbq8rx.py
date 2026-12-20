import geopandas as gpd, pyogrio, os
base=os.environ['AGENT_DATA_DIR']
print('versions',gpd.__version__,pyogrio.__version__)
for f in ['tracts_az.gpkg','roads_az.gpkg']:
 path=os.path.join(base,f)
 print('\n',f,pyogrio.list_layers(path))
