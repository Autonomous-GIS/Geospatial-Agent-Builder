import importlib.util
for x in ['rasterio','geopandas','shapely','pyproj','matplotlib','numpy','pandas']:
 print(x, bool(importlib.util.find_spec(x)))
