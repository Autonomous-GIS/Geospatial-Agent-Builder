import importlib.util
for m in ['geopandas','shapely','matplotlib','adjustText','scipy','numpy','pandas']:
 print(m,bool(importlib.util.find_spec(m)))