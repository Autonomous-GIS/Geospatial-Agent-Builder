import os,json
from pathlib import Path
import rasterio, geopandas as gpd
p=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(p/'landcover_fl.tif') as ds:
 print('raster',ds.driver,ds.width,ds.height,ds.count,ds.dtypes,ds.crs,ds.transform,ds.bounds,ds.nodata,ds.res)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('mask flags',ds.mask_flag_enums)
g=gpd.read_file(p/'counties.geojson')
print('vector rows/crs',len(g),g.crs, 'geom',g.geom_type.value_counts().to_dict(), 'columns',g.columns.tolist())
print(g.drop(columns=g.geometry.name).head(10).to_string(index=False))
print('bounds',g.total_bounds,'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
