import os, json, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
print('csv')
df=pd.read_csv(D/'acs_pa.csv'); print(df.shape, df.columns.tolist()); print(df.head(3).to_string()); print(df.dtypes.to_string())
g=gpd.read_file(D/'tracts_pa.gpkg'); print('\ngpkg',g.shape, g.crs, g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_string()); print(g.geom_type.value_counts().to_dict()); print(g.total_bounds)
with rasterio.open(D/'landcover_pa.tif') as r:
 print('\nraster',r.crs,r.transform,r.width,r.height,r.count,r.dtypes,r.nodata,r.bounds)
 print(r.tags()); print(r.tags(1)); import numpy as np; a=r.read(1); vals,c=np.unique(a,return_counts=True); print('unique',len(vals),list(zip(vals[:80].tolist(),c[:80].tolist())))