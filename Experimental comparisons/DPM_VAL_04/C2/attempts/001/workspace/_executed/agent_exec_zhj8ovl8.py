import os, pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(base/'acs_az.csv',nrows=5)
print('CSV columns:',list(acs.columns)); print(acs.to_string(index=False))
try:
 import geopandas as gpd, fiona
 p=base/'tracts_az.gpkg'
 print('layers',fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  with fiona.open(p,layer=layer) as src: print(layer,src.schema,src.crs,len(src))
except Exception as e: print(type(e),e)
