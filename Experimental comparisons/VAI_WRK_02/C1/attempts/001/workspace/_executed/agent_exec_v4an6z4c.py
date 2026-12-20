import rasterio, geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
for fn in ['elevation_az.tif','landcover_az.tif']:
 p=os.path.join(base,fn)
 with rasterio.open(p) as s:
  print(fn, s.crs, s.width,s.height,s.count,s.transform,s.bounds,s.dtypes,s.nodata,s.res, s.mask_flag_enums)
  print('tags',s.tags())
g=gpd.read_file(os.path.join(base,'counties.geojson')); print(g.crs,g.shape,g.columns); print(g.head(2).to_string())