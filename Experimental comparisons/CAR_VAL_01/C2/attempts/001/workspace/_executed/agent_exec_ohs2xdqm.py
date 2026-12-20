import os, rasterio, geopandas as gpd, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
r=root/'landcover_wa.tif'
with rasterio.open(r) as ds:
 print('raster',ds.driver,ds.width,ds.height,ds.count,ds.dtypes,ds.crs,ds.transform,ds.bounds,ds.nodata)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('mask flags',ds.mask_flag_enums)
 print('cmap', list((ds.colormap(1) or {}).items())[:30] if ds.count else None)
g=root/'counties.geojson'; c=gpd.read_file(g)
print('counties',len(c),c.crs,c.columns.tolist(),c.geom_type.value_counts().to_dict())
print(c.head().drop(columns='geometry').to_string(index=False)); print('bounds',c.total_bounds)
print('names',c.select_dtypes('object').head().to_dict('list'))
