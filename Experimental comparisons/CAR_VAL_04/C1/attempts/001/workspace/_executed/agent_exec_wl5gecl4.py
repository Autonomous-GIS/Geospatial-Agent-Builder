import rasterio, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'elevation_pa.tif'
with rasterio.open(p) as s:
 print('meta',s.profile)
 print('bounds',s.bounds,'crs',s.crs,'res',s.res,'nodata',s.nodata,'overviews',s.overviews(1))
 print('tags',s.tags())
print('libraries')
for m in ['numpy','matplotlib','geopandas','shapely','pyproj','rasterio','scipy']:
 try:
  mod=__import__(m); print(m,getattr(mod,'__version__','?'))
 except Exception as e: print(m,'ERROR',e)
