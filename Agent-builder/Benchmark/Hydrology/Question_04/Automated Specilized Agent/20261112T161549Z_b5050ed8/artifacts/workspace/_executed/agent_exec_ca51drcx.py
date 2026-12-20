import os, rasterio, importlib.util
p=os.environ['AGENT_DATA_DIR']+'/H01_lancaster_dem.tif'
with rasterio.open(p) as d:
 print({k:getattr(d,k) for k in ['driver','width','height','count','crs','transform','bounds','res','nodata','dtypes','block_shapes']})
 print('tags',d.tags())
 print('stats',d.statistics(1))
 print('overviews',d.overviews(1))
for m in ['pysheds','whitebox','richdem','osgeo','scipy','rasterio','geopandas','pyflwdir']:
 print(m, bool(importlib.util.find_spec(m)))
