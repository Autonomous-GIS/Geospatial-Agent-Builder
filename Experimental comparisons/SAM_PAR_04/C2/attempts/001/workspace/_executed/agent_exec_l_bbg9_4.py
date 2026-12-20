import os, pathlib, pandas as pd, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(root/'hospitals.csv')
print('hospitals',h.shape, h.columns.tolist()); print(h.head(5).to_string(index=False)); print(h.dtypes.to_string())
try:
 import geopandas as gpd
 print('gpd',gpd.__version__)
 print('layers',gpd.list_layers(root/'roads_pa.gpkg'))
 c=gpd.read_file(root/'counties.geojson')
 print('counties',c.shape,c.crs,c.columns.tolist(),c.head(2).to_string(index=False))
except Exception as e: print(type(e),e)
