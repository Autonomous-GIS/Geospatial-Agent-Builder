import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; roads_path=os.path.join(p,'roads_pa.gpkg'); counties_path=os.path.join(p,'counties.geojson')
print(gpd.list_layers(roads_path))
c=gpd.read_file(counties_path); print('county',len(c),c.crs,c.columns.tolist()); print(c.head().to_string())