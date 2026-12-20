import os
from pathlib import Path
import json
from shapely.geometry import shape
root=Path(os.environ['AGENT_DATA_DIR'])
gj=json.load(open(root/'counties.geojson'))
f=next(x for x in gj['features'] if x['properties']['GEOID']=='42027')
g=shape(f['geometry'])
print(g.bounds,g.is_valid,g.area)
print(gj.get('crs'))
import rasterio, rasterio.features, rasterio.windows
import shapely
print('shapely',shapely.__version__)
