import os, json, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for f in D.iterdir():
 print('\nFILE',f.name, f.stat().st_size)
 if f.suffix=='.csv':
  df=pd.read_csv(f); print(df.shape,df.columns.tolist()); print(df.to_string(index=False,max_rows=20))
try:
 import geopandas as gpd
 for f in D.glob('*.gpkg'):
  print('\nGPKG',f.name, gpd.list_layers(f))
  x=gpd.read_file(f); print('shape',x.shape,'crs',x.crs); print(x.dtypes.to_string()); print(x.head(3).to_string()); print('geom',x.geometry.geom_type.value_counts().to_dict())
except Exception as e: print('gpd error',repr(e))
try:
 import rasterio
 f=D/'epa_2024_idw_8_neighbors.tif'
 with rasterio.open(f) as ds:
  print('\nRASTER',ds.profile,'bounds',ds.bounds,'res',ds.res,'tags',ds.tags())
  a=ds.read(1,masked=True); import numpy as np
  print('shape',a.shape,'valid',a.count(),'min max mean median',a.min(),a.max(),a.mean(),np.ma.median(a)); print('quantiles',np.quantile(a.compressed(),[0,.01,.05,.25,.5,.75,.95,.99,1]))
except Exception as e: print('raster err',repr(e))