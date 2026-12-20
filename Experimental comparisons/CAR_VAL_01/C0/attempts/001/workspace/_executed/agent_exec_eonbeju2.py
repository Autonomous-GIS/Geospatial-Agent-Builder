import os, json, rasterio
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
with open(base/'counties.geojson') as f: d=json.load(f)
print('features',len(d['features']))
for ft in d['features']:
 p=ft['properties'];
 if 'King' in str(p): print(p)
with rasterio.open(base/'landcover_wa.tif') as ds:
 print('raster',ds.width,ds.height,ds.count,ds.crs,ds.transform,ds.bounds,ds.dtypes,ds.nodata)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('overviews',ds.overviews(1))