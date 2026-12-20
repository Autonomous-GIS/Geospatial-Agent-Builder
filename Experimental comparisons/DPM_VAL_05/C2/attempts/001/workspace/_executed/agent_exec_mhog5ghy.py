import geopandas as gpd, pandas as pd, json, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['counties.geojson','tracts_tx.gpkg']:
 p=D/fn
 if fn.endswith('gpkg'):
  import fiona
  print(fn, fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   x=gpd.read_file(p,layer=layer, rows=3)
   print(layer, x.shape, x.crs, x.dtypes.astype(str).to_dict(), x.head(2).drop(columns='geometry').to_dict('records'))
 else:
  x=gpd.read_file(p)
  print(fn,x.shape,x.crs,x.columns.tolist(),x.dtypes.astype(str).to_dict())
  print(x.head(4).drop(columns='geometry').to_dict('records'))
acs=pd.read_csv(D/'acs_tx.csv',dtype=str)
print('acs',acs.shape,acs.columns.tolist(),acs.dtypes.astype(str).to_dict())
print(acs.head(4).to_dict('records'))
