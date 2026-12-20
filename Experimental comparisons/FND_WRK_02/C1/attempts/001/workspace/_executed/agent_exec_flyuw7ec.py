import os, pandas as pd, geopandas as gpd, rasterio
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
print(pd.read_csv(p/'acs_pa.csv', nrows=5).to_string())
print('CSV cols',pd.read_csv(p/'acs_pa.csv',nrows=0).columns.tolist())
g=gpd.read_file(p/'tracts_pa.gpkg')
print('tracts',g.shape, g.crs, g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string()); print(g.geom_type.value_counts())
with rasterio.open(p/'landcover_pa.tif') as ds:
 print('raster',ds.crs,ds.bounds,ds.res,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.descriptions,ds.tags())
 print('categories?', ds.colormap(1) if ds.count==1 else '')