import importlib.util
for x in ['libpysal','esda','geopandas','rasterio','scipy','shapely','sklearn']:
 print(x,bool(importlib.util.find_spec(x)))
