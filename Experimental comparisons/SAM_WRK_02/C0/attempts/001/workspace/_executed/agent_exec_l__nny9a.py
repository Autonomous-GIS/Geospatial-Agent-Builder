import rasterio, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['elevation_wa.tif','landcover_wa.tif']:
 with rasterio.open(root/fn) as ds:
  print(fn,ds.crs,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.transform,ds.bounds)
  print('res',ds.res,'block',ds.block_shapes)
with open(root/'counties.geojson') as f: d=json.load(f)
print('features',len(d['features']))
print(d['features'][0]['properties'])
print(d['features'][0]['geometry']['type'])