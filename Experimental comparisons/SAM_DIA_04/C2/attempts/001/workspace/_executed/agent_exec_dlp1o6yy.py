import importlib.util
for x in ['exactextract','shapely','rasterstats','rasterio','geopandas']:
 print(x, bool(importlib.util.find_spec(x)))