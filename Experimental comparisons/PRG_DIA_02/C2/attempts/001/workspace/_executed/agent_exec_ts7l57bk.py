import os, json, rasterio, numpy as np, geopandas as gpd, shapely, pyproj
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
print('versions rasterio',rasterio.__version__,'gpd',gpd.__version__,'shapely',shapely.__version__,'pyproj',pyproj.__version__)
d=json.load(open(p/'counties.geojson'))
f=[x for x in d['features'] if x['properties'].get('GEOID')=='53033']
print('matching feature count',len(f), f[0]['properties'] if f else None)
from shapely.geometry import shape
geom=shape(f[0]['geometry'])
print('geom',geom.geom_type,'valid',geom.is_valid,'bounds',geom.bounds,'area degrees',geom.area)
with rasterio.open(p/'elevation_wa.tif') as r:
 print('transform repr',r.transform,'resolution',r.res,'mask flags',r.mask_flag_enums)
