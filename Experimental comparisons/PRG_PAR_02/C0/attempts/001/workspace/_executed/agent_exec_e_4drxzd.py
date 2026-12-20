import rasterio, json, os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for name in ['elevation_pa.tif','landcover_pa.tif']:
 with rasterio.open(os.path.join(D,name)) as ds:
  print(name, ds.crs, ds.width,ds.height,ds.count,ds.transform,ds.bounds,ds.res,ds.dtypes,ds.nodata,ds.block_shapes)
  print('tags',ds.tags())
print('vector')
gdf=gpd.read_file(os.path.join(D,'counties.geojson')); print(gdf.crs,gdf.columns, len(gdf));print(gdf.head().to_string())