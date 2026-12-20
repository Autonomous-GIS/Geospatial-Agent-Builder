import importlib.util
for x in ['adjustText','matplotlib','pyproj','geopandas']:
 print(x, bool(importlib.util.find_spec(x)))