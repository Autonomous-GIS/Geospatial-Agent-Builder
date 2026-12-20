import rasterio, os, json
for p in [os.path.join(os.environ['AGENT_DATA_DIR'],x) for x in ['elevation_fl.tif','landcover_fl.tif']]:
 with rasterio.open(p) as ds:
  print(os.path.basename(p),ds.width,ds.height,ds.count,ds.crs,ds.transform,ds.bounds,ds.dtypes,ds.nodata,ds.res)
