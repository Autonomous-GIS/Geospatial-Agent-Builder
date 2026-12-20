import importlib.util
for m in ['pysheds','richdem','whitebox','whitebox_workflows','osgeo','rasterio','scipy','numba']:
 print(m, bool(importlib.util.find_spec(m)))
