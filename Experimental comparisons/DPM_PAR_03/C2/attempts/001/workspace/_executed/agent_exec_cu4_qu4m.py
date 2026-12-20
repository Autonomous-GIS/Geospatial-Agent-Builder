import os,pathlib, geopandas as gpd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg'
try:
 import fiona
 print(fiona.listlayers(p))
except Exception as e: print('fiona',repr(e))
try:
 g=gpd.read_file(p)
 print(g.shape, g.crs, g.dtypes.to_dict())
 print(g.columns.tolist())
 print(g.head(8).drop(columns='geometry').to_string(index=False))
 print('bounds',g.total_bounds)
except Exception as e: print('read',repr(e))