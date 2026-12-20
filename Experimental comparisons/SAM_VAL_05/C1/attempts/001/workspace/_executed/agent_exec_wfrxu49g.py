import os, geopandas as gpd, rasterio, importlib.util
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
gpkg=root/'tracts_az.gpkg'; tif=root/'landcover_az.tif'
print('geopandas',gpd.__version__)
import fiona
print('layers',fiona.listlayers(gpkg))
for layer in fiona.listlayers(gpkg):
 g=gpd.read_file(gpkg,layer=layer)
 print(layer,len(g),g.crs,g.columns.tolist()); print(g.head(2).to_string())
with rasterio.open(tif) as r:
 print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
 print('tags',r.tags()); print('band tags',r.tags(1)); print('unique vals',__import__('numpy').unique(r.read(1),return_counts=True))
print('libs')
for m in ['libpysal','esda','shapely','scipy','rasterstats']:
 print(m, bool(importlib.util.find_spec(m)))