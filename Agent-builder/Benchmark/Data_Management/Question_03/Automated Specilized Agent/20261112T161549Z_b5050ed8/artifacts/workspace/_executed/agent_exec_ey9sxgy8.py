import os,pandas as pd,numpy as np
from shapely import wkt
from pyproj import Transformer
from pathlib import Path
f=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',low_memory=False)
v=f.geometry.notna(); xy=np.array([wkt.loads(s).coords[0] for s in f.loc[v,'geometry']]); lon=f.loc[v,'longitude'].to_numpy(); lat=f.loc[v,'latitude'].to_numpy()
tr=Transformer.from_crs(2263,4326,always_xy=True); lo,la=tr.transform(xy[:,0],xy[:,1])
print('WKT-to-lonlat residual max degrees',np.max(np.abs(lo-lon)),np.max(np.abs(la-lat)))
print('residual quantiles',np.quantile(np.maximum(np.abs(lo-lon),np.abs(la-lat)),[0,.5,.95,.99,1]))
print('invalid nonzero geom with zero latlon',((f.geometry.notna()) & ((f.longitude==0)|(f.latitude==0))).sum())
