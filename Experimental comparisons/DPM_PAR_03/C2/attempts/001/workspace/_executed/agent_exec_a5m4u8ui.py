import os, pathlib, json, pandas as pd
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print(pd.read_csv(root/'acs_az.csv', nrows=5, dtype='string').to_string(index=False))
print(pd.read_csv(root/'acs_az.csv',dtype='string').shape)
try:
 import geopandas as gpd
 p=root/'tracts_az.gpkg'
 print('layers',gpd.io.file.fiona.listlayers(p))
 g=gpd.read_file(p)
 print(g.shape, g.crs, g.dtypes.to_dict())
 print(g.head(5).drop(columns='geometry').to_string(index=False))
 print(g.columns.tolist())
except Exception as e: print(type(e),e)