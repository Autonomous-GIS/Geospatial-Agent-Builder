import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
f=p/'acs_pa.csv'
df=pd.read_csv(f, nrows=8)
print(df.shape, df.columns.tolist())
print(df.to_string(index=False))
try:
 import geopandas as gpd, fiona
 print('layers',fiona.listlayers(p/'tracts_pa.gpkg'))
 for layer in fiona.listlayers(p/'tracts_pa.gpkg'):
  g=gpd.read_file(p/'tracts_pa.gpkg',layer=layer,rows=3)
  print(layer,g.shape,g.crs,g.columns.tolist())
  print(g.drop(columns='geometry').to_string(index=False))
except Exception as e: print(type(e),e)
