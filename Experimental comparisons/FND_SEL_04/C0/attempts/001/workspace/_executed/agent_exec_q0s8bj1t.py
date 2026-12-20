import rasterio,os
with rasterio.open(os.environ['AGENT_DATA_DIR']+'/landcover_az.tif') as ds: print(ds.tags()); print(ds.tags(1))