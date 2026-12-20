import geopandas as gpd, os
c=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson')
print(c.shape,c.crs,c.columns.tolist())
print(c.head().to_string())
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg',rows=5)
print(r.head().to_string())