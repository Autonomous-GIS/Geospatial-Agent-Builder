import geopandas as gpd, os, pandas as pd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\nFILE',f)
 if f.endswith('.gpkg'):
  x=gpd.read_file(p); print('rows',len(x),'crs',x.crs,'bounds',x.total_bounds,'columns',list(x.columns)); print(x.head(3).drop(columns='geometry').to_string(index=False)); print('geom',x.geom_type.value_counts().to_dict())
 else:
  print(pd.read_csv(p).to_string(index=False))