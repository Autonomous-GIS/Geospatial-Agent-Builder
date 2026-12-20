import geopandas as gpd, os, json
county=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
print(county.shape, county.crs, county.columns.tolist())
print(county.head().to_string())
