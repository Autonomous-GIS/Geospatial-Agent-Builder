import os,pyproj,geopandas as gpd
from pyproj import Transformer
print('data exists',os.path.exists(pyproj.datadir.get_data_dir()),os.listdir(pyproj.datadir.get_data_dir())[:5])
try:
 t=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True); print(t.transform(-76,40))
except Exception as e: print('transform err',repr(e))
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 x=gpd.read_file(os.path.join(base,f)); print(f, x.total_bounds, x.geometry.is_valid.sum(),len(x))