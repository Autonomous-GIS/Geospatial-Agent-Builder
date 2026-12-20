import importlib.util
for m in ['geopandas','rasterio','fiona','shapely','pyproj','pandas','numpy']:
 print(m, bool(importlib.util.find_spec(m)))
