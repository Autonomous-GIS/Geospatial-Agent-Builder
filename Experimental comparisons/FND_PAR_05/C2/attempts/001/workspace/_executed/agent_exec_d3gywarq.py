import os, pathlib, json
import rasterio
from rasterio.enums import Resampling
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['elevation_wa.tif','landcover_wa.tif']:
 with rasterio.open(p/fn) as d:
  print(fn, d.crs, d.width,d.height,d.count,d.dtypes,d.nodata,d.res,d.bounds,d.transform)
  print('block',d.block_shapes,'tags',d.tags())
# county geojson top metadata and king item
import json
f=json.load(open(p/'counties.geojson'))
print('features',len(f['features']), 'crs',f.get('crs'))
print(f['features'][0]['properties'])
for ft in f['features']:
 props=ft['properties']
 if any('King' == str(v) for v in props.values()): print('KING',props,ft['geometry']['type'])
