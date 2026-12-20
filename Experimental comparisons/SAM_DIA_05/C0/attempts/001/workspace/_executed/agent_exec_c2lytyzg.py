import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
for f in ['tracts_az.gpkg','roads_az.gpkg']:
 print('\n',f, gpd.list_layers(os.path.join(p,f)))
