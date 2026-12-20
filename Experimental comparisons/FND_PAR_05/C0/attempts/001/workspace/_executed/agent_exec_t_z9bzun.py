import rasterio, os, json
from rasterio.warp import transform_bounds
for f in ['elevation_wa.tif','landcover_wa.tif']:
 p=os.path.join(os.environ['AGENT_DATA_DIR'],f)
 with rasterio.open(p) as d:
  print(f,d.width,d.height,d.count,d.crs,d.transform,d.bounds,d.res,d.nodata,d.dtypes)
  print('tags',d.tags())
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f: print(f.read(500))