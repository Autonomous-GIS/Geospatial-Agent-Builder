import importlib.util
for m in ['geopandas','shapely','pyogrio','fiona','pyproj']:
 print(m, bool(importlib.util.find_spec(m)))
if importlib.util.find_spec('geopandas'):
 import geopandas as gpd; print('geopandas',gpd.__version__)
if importlib.util.find_spec('shapely'):
 import shapely; print('shapely',shapely.__version__)
