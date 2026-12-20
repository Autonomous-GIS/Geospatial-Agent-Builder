import pyproj, os
print(pyproj.__version__,pyproj.datadir.get_data_dir())
from pyproj import CRS, Transformer
try:
 t=Transformer.from_crs('EPSG:4326','EPSG:2263',always_xy=True); print(t.transform(-73.95,40.7))
except Exception as e: print(type(e),e)
