import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p,nrows=5); print(df.columns.tolist()); print(df.to_string(index=False))
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); print('\nGPKG',g.shape,g.crs,g.columns.tolist());print(g.head(3).drop(columns='geometry').to_string(index=False)); print(g.geom_type.value_counts())