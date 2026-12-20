import os, pandas as pd, geopandas as gpd, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
csv=pd.read_csv(os.path.join(D,'bronx_housing_allocation_scenarios.csv'))
print('CSV shape',csv.shape,'columns',csv.columns.tolist()); print(csv.to_string(index=False))
for fn in ['bronx_housing_population_allocated.gpkg','bronx_housing_allocation_draft.gpkg']:
 p=os.path.join(D,fn); print('\nFILE',fn, 'layers',gpd.io.file.fiona.listlayers(p))
 for lyr in gpd.io.file.fiona.listlayers(p):
  g=gpd.read_file(p,layer=lyr); print('layer',lyr,'shape',g.shape,'crs',g.crs,'cols',g.columns.tolist()); print(g.head(3).to_string(index=False)); print(g.dtypes.to_dict())