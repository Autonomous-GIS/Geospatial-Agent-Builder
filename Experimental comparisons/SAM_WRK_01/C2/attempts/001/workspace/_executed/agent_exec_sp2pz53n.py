import os, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(root/'acs_pa.csv'); print('ACS',a.shape,a.columns.tolist()); print(a.head(3).to_string(index=False)); print(a.dtypes.to_string())
g=gpd.read_file(root/'tracts_pa.gpkg'); print('\nGPKG',g.shape,g.columns.tolist(),g.crs); print(g.head(2).drop(columns='geometry').to_string(index=False)); print('geom types',g.geom_type.value_counts().to_dict(),'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
with rasterio.open(root/'landcover_pa.tif') as r: print('\nRASTER',r.profile,'bounds',r.bounds,'tags',r.tags(), 'bandtags',r.tags(1))