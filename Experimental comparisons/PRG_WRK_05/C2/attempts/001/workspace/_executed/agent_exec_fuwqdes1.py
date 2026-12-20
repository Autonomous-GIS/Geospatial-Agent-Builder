import pandas as pd, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','acs_tx.csv']:
 d=pd.read_csv(base/f,nrows=5)
 print('\n',f,d.columns.tolist()); print(d.to_string(index=False))
try:
 import geopandas as gpd, fiona
 p=base/'tracts_tx.gpkg'; print('layers',fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  x=gpd.read_file(p,layer=layer,rows=2)
  print(layer,x.crs,x.columns.tolist(),x.head(2).to_string())
except Exception as e: print(type(e),e)
