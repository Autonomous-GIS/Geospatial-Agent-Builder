import os, geopandas as gpd,pandas as pd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 if f.endswith('.csv'):
  x=pd.read_csv(p); print(f, x.shape, x.columns.tolist()); print(x.to_string(index=False))
 else:
  x=gpd.read_file(p); print(f,x.shape,x.crs, x.columns.tolist()); print(x.drop(columns='geometry').head(2).to_string(index=False))