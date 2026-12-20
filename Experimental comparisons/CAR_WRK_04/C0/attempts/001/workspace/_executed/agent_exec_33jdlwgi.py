import os,pandas as pd, geopandas as gpd
r=os.environ['AGENT_DATA_DIR']
for f in os.listdir(r):
 p=os.path.join(r,f); print('\n',f,os.path.getsize(p))
 if f.endswith('csv'):
  d=pd.read_csv(p); print(d.shape, d.columns.tolist()); print(d.head(3).to_string(index=False))
 else:
  d=gpd.read_file(p); print(d.shape,d.crs,d.columns.tolist()); print(d.head(2).drop(columns='geometry').to_string(index=False)); print(d.geometry.geom_type.value_counts())