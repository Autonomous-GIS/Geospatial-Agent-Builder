import os, json
from pathlib import Path
import pandas as pd, geopandas as gpd, rasterio
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for f in ['pm25_daily.csv','acs_wa.csv']:
 df=pd.read_csv(D/f,nrows=5); print('\n',f, df.columns.tolist()); print(df.to_string(index=False))
for f in ['tracts_wa.gpkg','counties.geojson']:
 g=gpd.read_file(D/f, rows=3); print('\n',f,g.crs,g.columns.tolist()); print(g.head(3).to_string())
with rasterio.open(D/'landcover_wa.tif') as r: print('\nraster',r.crs,r.bounds,r.res,r.width,r.height,r.count,r.dtypes,r.nodata); print('tags',r.tags())
