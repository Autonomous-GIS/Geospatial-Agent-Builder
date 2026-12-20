import os, json
from pathlib import Path
import pandas as pd, geopandas as gpd, rasterio
root=Path(os.environ['AGENT_DATA_DIR']);
csv=pd.read_csv(root/'acs_pa.csv', nrows=5)
print('CSV cols', list(csv.columns)); print(csv.to_string(index=False))
g=gpd.read_file(root/'tracts_pa.gpkg'); print('GPKG',g.shape,g.crs,g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False)); print('geom types',g.geom_type.value_counts().to_dict())
with rasterio.open(root/'landcover_pa.tif') as r:
 print('raster',r.count,r.dtypes,r.crs,r.bounds,r.res,r.nodata,r.width,r.height)
 print('descriptions',r.descriptions,'tags',r.tags())
 print('band tags',r.tags(1))
