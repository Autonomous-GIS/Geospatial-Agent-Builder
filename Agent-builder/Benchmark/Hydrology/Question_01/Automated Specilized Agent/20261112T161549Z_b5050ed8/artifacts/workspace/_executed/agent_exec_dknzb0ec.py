import importlib.util, os
for pkg in ['pysheds','whitebox','richdem','pyflwdir','scipy','rasterio','pyproj','matplotlib','geopandas','shapely']:
 print(pkg, bool(importlib.util.find_spec(pkg)))
import pyproj
print('pyproj',pyproj.__version__,'datadir',pyproj.datadir.get_data_dir())
import rasterio
print('rasterio',rasterio.__version__)
