import os, pandas as pd, geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['hospitals.csv','acs_pa.csv']:
 d=pd.read_csv(r/fn,nrows=5)
 print('\n',fn, d.columns.tolist(), '\n',d.to_string(index=False))
print('layers',gpd.list_layers(r/'tracts_pa.gpkg'))
g=gpd.read_file(r/'tracts_pa.gpkg',rows=5)
print(g.crs,g.columns.tolist(),g.dtypes.to_dict(),g.head().drop(columns='geometry').to_string(index=False))
