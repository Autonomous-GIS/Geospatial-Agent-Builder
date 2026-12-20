import os, importlib.util
for x in ['rasterio','shapely','pyproj','fiona','numpy']:
 print(x, bool(importlib.util.find_spec(x)))