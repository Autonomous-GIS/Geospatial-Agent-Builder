import os,geopandas as gpd,pandas as pd,fiona,json
D=os.environ['AGENT_DATA_DIR']
for fn in ['bronx_housing_population_allocated.gpkg','bronx_housing_allocation_draft.gpkg']:
 p=os.path.join(D,fn); print('\n',fn)
 for lyr in fiona.listlayers(p):
  g=gpd.read_file(p,layer=lyr); print('layer',lyr,'rows',len(g),'crs',g.crs,'bounds',g.total_bounds.tolist()); print('columns',list(g.columns)); print(g.drop(columns='geometry').to_string(index=False, max_rows=60))
  print('nulls',g.drop(columns='geometry').isna().sum().to_dict()); print('valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum(),'unique NTA',g.iloc[:,0].nunique())