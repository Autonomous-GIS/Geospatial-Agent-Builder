import os, json, pandas as pd, geopandas as gpd, fiona
D=os.environ['AGENT_DATA_DIR']
csv=os.path.join(D,'bronx_housing_allocation_scenarios.csv')
print('CSV:')
df=pd.read_csv(csv)
print(df.to_string(index=False)); print(df.dtypes)
for fn in ['bronx_housing_population_allocated.gpkg','bronx_housing_allocation_draft.gpkg']:
 p=os.path.join(D,fn)
 print('\n',fn, 'layers',fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  g=gpd.read_file(p,layer=lyr)
  print('layer',lyr,'rows',len(g),'crs',g.crs,'columns',list(g.columns))
  print(g.drop(columns='geometry').head(5).to_string(index=False))
  print(g.dtypes.to_string())