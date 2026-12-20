import os, json, pandas as pd, rasterio, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
print(pd.read_csv(D/'epa_2024_interpolation_methods.csv').to_string(index=False))
for fn in ['epa_2024_idw_4_neighbors.tif','epa_2024_idw_8_neighbors.tif']:
 with rasterio.open(D/fn) as ds:
  a=ds.read(1,masked=True)
  print('\n',fn, 'shape',a.shape,'crs',ds.crs,'transform',ds.transform,'bounds',ds.bounds,'nodata',ds.nodata,'units',ds.units,'dtype',ds.dtypes,'tags',ds.tags())
  print('valid count',a.count(),'min/max/mean/median/std',float(a.min()),float(a.max()),float(a.mean()),float(np.ma.median(a)),float(a.std()))
try:
 import fiona
 with fiona.open(D/'epa_2024_training_sites.gpkg') as src:
  print('\nvector crs',src.crs,'layers?',src.schema,'count',len(src))
  for x in list(src)[:3]: print(x['properties'],x['geometry']['coordinates'][:1])
except Exception as e: print('Vector err',repr(e))