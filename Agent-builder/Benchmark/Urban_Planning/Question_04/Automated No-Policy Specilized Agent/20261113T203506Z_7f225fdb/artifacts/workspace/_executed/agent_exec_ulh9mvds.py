import os,geopandas as gpd,pandas as pd,fiona,numpy as np
D=os.environ['AGENT_DATA_DIR']
for fn in ['bronx_housing_population_allocated.gpkg','bronx_housing_allocation_draft.gpkg']:
 p=os.path.join(D,fn); print('\nFILE',fn)
 for lyr in fiona.listlayers(p):
  g=gpd.read_file(p,layer=lyr); print('layer',lyr,'N',len(g),'cols',list(g.columns),'CRS',g.crs)
  for c in g.columns:
   if c!='geometry' and pd.api.types.is_numeric_dtype(g[c]): print(c,'sum',g[c].sum(),'min',g[c].min(),'max',g[c].max(),'null',g[c].isna().sum())
  print('distinct ids',g.iloc[:,0].nunique(),'dup rows',g.iloc[:,0].duplicated().sum(),'valid',g.geometry.is_valid.sum(),'empty',g.geometry.is_empty.sum())
  print('ids',g.iloc[:,0].astype(str).tolist())
