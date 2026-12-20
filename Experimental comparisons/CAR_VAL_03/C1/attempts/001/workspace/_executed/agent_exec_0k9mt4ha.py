import importlib.util
for m in ['geopandas','matplotlib','shapely','pyproj']:
 print(m, bool(importlib.util.find_spec(m)))
