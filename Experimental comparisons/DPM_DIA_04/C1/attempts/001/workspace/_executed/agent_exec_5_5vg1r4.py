import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
p=base+'/roads_pa.gpkg'
print(gpd.list_layers(p))
c=gpd.read_file(base+'/counties.geojson')
print(c.shape,c.columns,c.crs)
print(c.head().to_string())