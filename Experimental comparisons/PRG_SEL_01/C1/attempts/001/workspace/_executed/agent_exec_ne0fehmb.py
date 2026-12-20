import os, importlib.util
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
print('size',os.path.getsize(p))
for x in ['geopandas','pyogrio','shapely','psutil','fiona']:
 print(x, bool(importlib.util.find_spec(x)))
import pyogrio
print(pyogrio.list_layers(p))
print(pyogrio.read_info(p))