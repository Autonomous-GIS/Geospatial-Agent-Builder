import os, pandas as pd, numpy as np, hashlib, datetime
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
for c in ['xcoord','ycoord','latitude','longitude','nta2010','nta2020','capacity','zipcode','bin','bbl','ct2010','ct2020']:
 print(c,df[c].dtype,df[c].head(4).tolist())
for m in ['geopandas','shapely','pyproj','fiona']:
 try:
  mod=__import__(m); print(m,getattr(mod,'__version__','ok'))
 except Exception as e: print(m,'ERR',e)
print('today',datetime.date.today())
