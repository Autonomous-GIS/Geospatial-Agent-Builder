import importlib.util
for m in ['shapely','pyproj','rasterio','fiona','numpy']:
 print(m,importlib.util.find_spec(m) is not None)
