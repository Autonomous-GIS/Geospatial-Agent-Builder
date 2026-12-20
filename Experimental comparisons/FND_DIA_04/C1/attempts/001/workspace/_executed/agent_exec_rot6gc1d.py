import rasterio, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['elevation_tx.tif','landcover_tx.tif']:
 with rasterio.open(os.path.join(D,f)) as ds:
  print('\n',f,ds.width,ds.height,ds.count,ds.dtypes,ds.crs,ds.bounds,ds.transform,ds.nodata,ds.block_shapes,ds.tags(),ds.tags(1),ds.overviews(1))
g=gpd.read_file(os.path.join(D,'counties.geojson'))
print('vector',g.crs,g.shape,g.columns,g.geom_type.value_counts())
print(g.head().to_string())
print(g[g.astype(str).apply(lambda c:c.str.contains('Travis',case=False)).any(axis=1)].to_string())