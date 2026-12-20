import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'acs_fl.csv',nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
print('csv dtypes')
print(pd.read_csv(p/'acs_fl.csv',nrows=0).dtypes)
try:
 import geopandas as gpd
 g=gpd.read_file(p/'tracts_fl.gpkg',rows=5)
 print('gpkg layers',gpd.list_layers(p/'tracts_fl.gpkg'))
 print('geo columns',g.columns.tolist(), 'crs',g.crs)
 print(g.head().to_string())
except Exception as e: print(type(e),e)
