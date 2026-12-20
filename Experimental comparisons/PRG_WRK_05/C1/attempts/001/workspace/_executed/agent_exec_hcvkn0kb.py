import os, pandas as pd, geopandas as gpd, json
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','acs_tx.csv']:
 d=pd.read_csv(b/f,nrows=5)
 print('\n',f, d.columns.tolist()); print(d.to_string(index=False))
print('\n counties')
c=gpd.read_file(b/'counties.geojson'); print(c.columns.tolist(),len(c),c.crs);print(c.head().to_string(index=False))
t=gpd.read_file(b/'tracts_tx.gpkg');print('\ntracts',len(t),t.columns.tolist(),t.crs);print(t.head(3).drop(columns='geometry').to_string(index=False))
