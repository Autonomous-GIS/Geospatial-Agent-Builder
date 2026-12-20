import importlib.util
for x in ['rasterio','shapely','pyproj','numpy']:
 print(x, bool(importlib.util.find_spec(x)))