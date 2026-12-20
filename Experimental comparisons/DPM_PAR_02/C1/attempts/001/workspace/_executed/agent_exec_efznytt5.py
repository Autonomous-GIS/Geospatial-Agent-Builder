import json, os
from pathlib import Path
from rasterio.warp import transform_bounds
from shapely.geometry import shape
root=Path(os.environ['AGENT_DATA_DIR'])
g=json.load(open(root/'counties.geojson'))
print('crs obj',g.get('crs'))
for f in g['features']:
 if f['properties'].get('GEOID')=='12086' or f['properties'].get('NAME')=='Miami-Dade':
  geom=shape(f['geometry']);print('match',f['properties'],geom.geom_type,geom.bounds,geom.is_valid)
  print('bbox to 5070',transform_bounds('EPSG:4269','EPSG:5070',*geom.bounds))
import rasterio, numpy as np
with rasterio.open(root/'landcover_fl.tif') as ds:
 a=ds.read(1,window=((0,1000),(0,1000)))
 print('lc sample unique',np.unique(a,return_counts=True))
