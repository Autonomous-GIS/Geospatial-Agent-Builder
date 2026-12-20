import importlib.util
for x in ['matplotlib','geopandas','shapely','pyproj']: print(x, bool(importlib.util.find_spec(x)))