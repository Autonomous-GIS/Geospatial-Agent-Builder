import importlib.util
for x in ['geopandas','scipy','rasterio','shapely','pyogrio']:
 print(x, bool(importlib.util.find_spec(x)))