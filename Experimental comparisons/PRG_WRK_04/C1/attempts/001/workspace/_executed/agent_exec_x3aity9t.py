import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p)
print(g[g.GEOID.isin(['42027','42003'])][['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False))
print('raster CRS',__import__('rasterio').open(os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_pa.tif')).crs)
