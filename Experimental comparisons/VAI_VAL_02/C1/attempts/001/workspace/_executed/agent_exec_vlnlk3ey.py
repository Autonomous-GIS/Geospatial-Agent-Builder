import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(root/'acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str})
print('rows',len(acs),'county counts',acs.county.value_counts().head())
print('Travis',acs[acs.county.eq('453')].shape)
g=gpd.read_file(root/'tracts_tx.gpkg',layer='tracts')
print('geom rows',len(g),'travis geom',g[(g.STATEFP.astype(str).str.zfill(2)=='48')&(g.COUNTYFP.astype(str).str.zfill(3)=='453')].shape)
print('versions')
for mod in ['libpysal','esda','geopandas','shapely','scipy','statsmodels']:
 try:
  m=__import__(mod); print(mod,getattr(m,'__version__','ok'))
 except Exception as e: print(mod,'NO',e)
