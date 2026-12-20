import importlib.util
for m in ['rasterio','pysheds','whitebox','richdem','osgeo','scipy','rioxarray']:
 print(m, bool(importlib.util.find_spec(m)))
