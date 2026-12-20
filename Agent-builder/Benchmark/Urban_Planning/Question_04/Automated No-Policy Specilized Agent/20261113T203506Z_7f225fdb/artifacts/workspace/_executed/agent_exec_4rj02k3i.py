import os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
try: import pyogrio; print('pyogrio',pyogrio.list_layers)
except Exception as e: print('pyogrio unavailable',e)
import fiona
for fn in ['bronx_housing_population_allocated.gpkg','bronx_housing_allocation_draft.gpkg']:
 p=os.path.join(D,fn); print('\nFILE',fn,'layers',fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  g=gpd.read_file(p,layer=lyr); print('layer',lyr,'shape',g.shape,'crs',g.crs,'cols',g.columns.tolist()); print(g.head(4).to_string(index=False)); print(g.dtypes.to_dict())