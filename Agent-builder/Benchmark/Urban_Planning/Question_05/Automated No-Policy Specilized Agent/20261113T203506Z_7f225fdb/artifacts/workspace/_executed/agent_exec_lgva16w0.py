import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 if f.endswith(('.gpkg','.csv')):
  print('\n',f)
  if f.endswith('.gpkg'):
   x=gpd.read_file(p); print('shape',x.shape,'crs',x.crs,'bounds',x.total_bounds,'cols',list(x.columns)); print(x.drop(columns='geometry').head(4).to_string(index=False))
  else:
   x=pd.read_csv(p); print(x.shape,list(x.columns)); print(x.head(10).to_string(index=False))