import importlib.util
for x in ['geopandas','shapely','pyproj','scipy']:
 print(x, bool(importlib.util.find_spec(x)))
