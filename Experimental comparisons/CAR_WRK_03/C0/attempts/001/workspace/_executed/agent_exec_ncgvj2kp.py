import importlib.util
for m in ['rasterio','geopandas','matplotlib','shapely','pandas']:
 print(m, bool(importlib.util.find_spec(m)))