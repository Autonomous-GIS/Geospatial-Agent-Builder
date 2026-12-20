import importlib.util
for x in ['geopandas','mapclassify','matplotlib','contextily']:
 print(x, bool(importlib.util.find_spec(x)))