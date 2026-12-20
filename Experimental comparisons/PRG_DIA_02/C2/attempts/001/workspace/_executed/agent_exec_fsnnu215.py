import os, json, importlib.util
from pathlib import Path
for m in ['rasterio','geopandas','shapely','numpy','pyproj','rasterstats','exactextract']:
 print(m, bool(importlib.util.find_spec(m)))
p=Path(os.environ['AGENT_DATA_DIR'])
import rasterio
r=rasterio.open(p/'elevation_wa.tif')
print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
print('tags',r.tags())
print('band tags',r.tags(1),'scales',r.scales,'offsets',r.offsets,'units',r.units,'descs',r.descriptions)
with open(p/'counties.geojson') as f: d=json.load(f)
print(d.keys(), 'features',len(d['features']))
print('crs',d.get('crs'))
print('first props',d['features'][0]['properties'])
