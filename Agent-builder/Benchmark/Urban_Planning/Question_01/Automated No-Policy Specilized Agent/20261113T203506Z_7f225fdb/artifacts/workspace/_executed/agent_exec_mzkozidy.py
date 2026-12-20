import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'bronx_housing_allocation_scenarios.csv')
df=pd.read_csv(p)
print(df.shape, df.columns.tolist()); print(df.head(15).to_string(index=False)); print(df.dtypes)
for f in ['nta_bronx.gpkg','bronx_housing_population_allocated.gpkg','bronx_housing_equal_nta_allocated.gpkg']:
 path=os.path.join(D,f)
 print('\n',f)
 try:
  import pyogrio
  print(pyogrio.list_layers(path))
  g=gpd.read_file(path)
  print(g.shape, g.crs, g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False))
 except Exception as e: print(type(e),e)