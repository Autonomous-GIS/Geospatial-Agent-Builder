import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print(f,os.path.getsize(p))
 if f.endswith('.csv'):
  x=pd.read_csv(p,nrows=5); print(x.to_string(index=False)); print('cols',x.columns.tolist())
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); print('geo',g.shape,g.crs,g.columns.tolist(),g.head(2).drop(columns='geometry').to_dict('records')); print(g.geom_type.value_counts())