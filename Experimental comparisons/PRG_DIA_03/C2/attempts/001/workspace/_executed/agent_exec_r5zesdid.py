import os, runpy, time, statistics
from pathlib import Path
import rasterio
from rasterio.warp import transform_geom
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
ns=runpy.run_path(str(w/'analysis.py')); geom,crs=ns['load_county'](d/'counties.geojson')
t={'direct':[],'windowed':[]}
with rasterio.open(d/'landcover_pa.tif') as ds:
 geom=transform_geom(crs,ds.crs,geom)
 for i in range(3):
  for key,fn in [('direct',ns['direct_hist']),('windowed',ns['window_hist'])]:
   s=time.perf_counter(); fn(ds,geom); t[key].append(time.perf_counter()-s)
print({k:{'seconds': [round(x,3) for x in v], 'median':round(statistics.median(v),3)} for k,v in t.items()})