import os, json, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
print(pd.read_csv(D/'bronx_housing_allocation_scenarios.csv').to_string(index=False))
try:
 import geopandas as gpd
 for fn in ['nta_bronx.gpkg','bronx_housing_population_allocated.gpkg','bronx_housing_equal_nta_allocated.gpkg']:
  p=D/fn; print('\n',fn, gpd.list_layers(p))
  g=gpd.read_file(p); print('shape',g.shape,'crs',g.crs,'cols',g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False))
except Exception as e: print(type(e).__name__,e)