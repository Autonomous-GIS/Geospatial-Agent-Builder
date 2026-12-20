import importlib.util
for x in ['geopandas','shapely','pyproj','matplotlib','pandas']:
 print(x, bool(importlib.util.find_spec(x)))
