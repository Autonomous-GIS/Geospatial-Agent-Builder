import os, json, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p); print(df.shape,df.columns.tolist()); print(df.head(10).to_string(index=False))
 else:
  g=gpd.read_file(p); print(g.shape,g.crs,g.columns.tolist()); print(g.head(3).to_string(index=False))