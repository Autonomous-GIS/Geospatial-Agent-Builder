import os, pyproj, fiona
print('pyproj',pyproj.__version__,'data',pyproj.datadir.get_data_dir(),'exists',os.path.exists(pyproj.datadir.get_data_dir()))
for x in ['/usr/share/proj','/usr/local/share/proj']:
 print(x,os.path.isdir(x))
try:
 from pyproj import CRS,Transformer
 print(CRS.from_epsg(2263).to_string())
 tr=Transformer.from_crs(2263,4326,always_xy=True)
 print(tr.transform(989713.4305,189399.484))
except Exception as e: print('pyproj err',repr(e))
import pandas as pd, re, numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv'
d=pd.read_csv(p)
invalid=(d.latitude.eq(0)|d.longitude.eq(0)|d.latitude.isna()|d.longitude.isna())
print('invalid rows',int(invalid.sum()), 'lat0',int(d.latitude.eq(0).sum()),'lon0',int(d.longitude.eq(0).sum()))
print('bad examples')
print(d.loc[invalid,['uid','facname','latitude','longitude','xcoord','ycoord','geometry']].head(8).to_string(index=False))
print('coords null / zeros by columns',d.loc[invalid,['latitude','longitude']].head())
