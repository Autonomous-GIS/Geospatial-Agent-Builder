import json, os, rasterio, numpy as np
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
print((ws/'grid_checks.json').read_text())
for n in ['centre_elevation_aligned.tif','centre_landcover_aligned.tif']:
 with rasterio.open(ws/n) as ds:
  a=ds.read(1,masked=True)
  print(n,ds.shape,ds.crs,ds.transform,ds.nodata,ds.dtypes,ds.descriptions,'valid',np.ma.count(a),'minmax',a.min(),a.max(),'unique sample',np.unique(a.compressed())[:20] if 'landcover' in n else '')
