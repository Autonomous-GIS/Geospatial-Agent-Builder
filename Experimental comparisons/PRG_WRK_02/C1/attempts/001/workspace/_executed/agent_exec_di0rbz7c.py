import importlib.util
for m in ['rasterio','numpy','shapely','pyproj','pytest']:
 print(m, bool(importlib.util.find_spec(m)))