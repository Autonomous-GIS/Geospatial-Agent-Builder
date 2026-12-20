import os, rasterio, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
r=rasterio.open(D/'landcover_wa.tif'); print('raster',r.width,r.height,r.count,r.crs,r.transform,r.res,r.nodata,r.dtypes)
print('bounds',r.bounds,'tags',r.tags(),'band tags',r.tags(1))
print('sample',r.read(1,window=((0,min(10,r.height)),(0,min(10,r.width)))))
g=gpd.read_file(D/'tracts_wa.gpkg', rows=5); print('gdf',len(g),g.crs,g.columns); print(g.head().drop(columns='geometry').to_string()); print(g.geometry.geom_type.value_counts())