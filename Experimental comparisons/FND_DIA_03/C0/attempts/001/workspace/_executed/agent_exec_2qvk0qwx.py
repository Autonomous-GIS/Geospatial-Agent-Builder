import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p, rows=3); print(g.columns.tolist()); print(g.head().to_string()); print('crs',g.crs,'size',os.path.getsize(p))