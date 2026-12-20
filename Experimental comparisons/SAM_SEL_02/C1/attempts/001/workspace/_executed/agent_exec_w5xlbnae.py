import importlib.util
for p in ['libpysal','esda','scipy','statsmodels','shapely']:
 print(p, bool(importlib.util.find_spec(p)))