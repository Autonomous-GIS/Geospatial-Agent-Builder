import geopandas as gpd, pandas as pd, json, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['tracts_pa.gpkg']:
 print(gpd.list_layers(r/f))
 t=gpd.read_file(r/f, rows=4); print(t.dtypes); print(t.head().to_string()); print('crs',t.crs)
h=pd.read_csv(r/'hospitals.csv'); print('\nhospital shape',h.shape,'cols',h.columns.tolist()); print(h.head(3).to_string()); print(h.dtypes)
co=gpd.read_file(r/'counties.geojson'); print('\ncounties',co.shape,co.columns.tolist(),co.crs); print(co.head(2).to_string())