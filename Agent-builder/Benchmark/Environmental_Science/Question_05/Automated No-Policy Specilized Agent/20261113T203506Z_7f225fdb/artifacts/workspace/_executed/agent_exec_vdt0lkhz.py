import os, json, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
print(pd.read_csv(D/'epa_2024_interpolation_methods.csv').to_string(index=False))
try:
 import geopandas as gpd, rasterio
 for fn in ['epa_2024_training_sites.gpkg','epa_2024_withheld_sites.gpkg']:
  x=gpd.read_file(D/fn); print('\n',fn, 'n',len(x),'crs',x.crs,'bounds',x.total_bounds,'cols',x.dtypes.to_dict()); print(x.head(3).to_string())
 with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as r:
  print('\nraster',r.profile,'bounds',r.bounds,'tags',r.tags(),'nodata',r.nodata)
except Exception as e: print(type(e),e)