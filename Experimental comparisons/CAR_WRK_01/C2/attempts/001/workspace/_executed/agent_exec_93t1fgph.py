import geopandas as gpd, rasterio, numpy as np, pandas as pd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_pa.gpkg'); c=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].copy().to_crs(5070)
with rasterio.open(root/'landcover_pa.tif') as src:
 print('raster CRS',src.crs,'pixel area',abs(src.res[0]*src.res[1]))
 print('tracts bounds',c.total_bounds,'raster bounds',src.bounds)
 # polygons coverage extents
 print('transformed tract count',len(c),'valid geom',c.geometry.is_valid.all(),'empty',c.geometry.is_empty.sum())
