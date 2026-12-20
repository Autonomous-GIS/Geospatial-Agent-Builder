import os, pandas as pd
root=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(root+'/acs_pa.csv', nrows=5).to_string())
try:
 import geopandas as gpd
 for f in ['tracts_pa.gpkg','roads_pa.gpkg']:
  p=root+'/'+f
  print('\n',f, gpd.list_layers(p))
  x=gpd.read_file(p, rows=3)
  print(x.crs, x.geom_type.value_counts().to_dict(), x.columns.tolist(), '\n', x.drop(columns='geometry').head().to_string())
except Exception as e: print(type(e),e)