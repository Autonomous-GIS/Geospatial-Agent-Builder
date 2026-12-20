import importlib.util
for x in ['libpysal','esda','scipy','shapely','geopandas']:
 print(x, bool(importlib.util.find_spec(x)))
