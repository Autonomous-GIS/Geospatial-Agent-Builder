import importlib.util
for m in ['geopandas','fiona','shapely','pyogrio','osgeo']:
 print(m,bool(importlib.util.find_spec(m)))