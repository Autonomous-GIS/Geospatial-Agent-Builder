import os, json, rasterio, fiona, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
print('roads layers', fiona.listlayers(D/'roads_pa.gpkg'))
for layer in fiona.listlayers(D/'roads_pa.gpkg'):
 with fiona.open(D/'roads_pa.gpkg', layer=layer) as s:
  print(layer, 'n',len(s),'crs',s.crs,'schema',s.schema,'bounds',s.bounds)
with rasterio.open(D/'landcover_pa.tif') as r:
 print('raster',r.crs,r.bounds,r.res,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform)
 print('tags',r.tags()); print('band tags',r.tags(1))
print('counties')
g=gpd.read_file(D/'counties.geojson');print(g.crs,g.columns,len(g)); print(g.head().drop(columns='geometry').to_string()); print(g.total_bounds)
