import os
for f in ['landcover_pa.tif','counties.geojson']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f); print(f,os.path.getsize(p))
try:
 import rasterio
 p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_pa.tif')
 with rasterio.open(p) as ds:
  print('raster',ds.width,ds.height,ds.count,ds.crs,ds.transform,ds.dtypes,ds.nodata,ds.block_shapes,ds.bounds)
  print('tags',ds.tags()); print('band tags',ds.tags(1))
except Exception as e: print('rast err',repr(e))
try:
 import geopandas as gpd
 g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'))
 print(g.shape,g.crs,g.columns.tolist()); print(g.head(2).to_string())
except Exception as e: print('geo err',repr(e))