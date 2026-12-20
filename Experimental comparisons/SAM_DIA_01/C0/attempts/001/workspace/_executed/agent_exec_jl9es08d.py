import geopandas as gpd, os, json, shapely
print('gpd',gpd.__version__,'shapely',shapely.__version__)
b=os.environ['AGENT_DATA_DIR']
ct=gpd.read_file(os.path.join(b,'counties.geojson'))
print(ct.crs,ct.columns)
