import os, importlib.util
for x in ['rasterio','fiona','shapely','pyproj','numpy']:
 print(x, bool(importlib.util.find_spec(x)))