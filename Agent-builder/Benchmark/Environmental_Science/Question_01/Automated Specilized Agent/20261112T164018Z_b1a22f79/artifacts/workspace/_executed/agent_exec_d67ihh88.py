import os, pandas as pd, geopandas as gpd, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\nFILE',f)
 if f.endswith('.csv'):
  df=pd.read_csv(p); print('shape',df.shape,'cols',list(df.columns)); print(df.head(8).to_string(index=False))
 else:
  x=gpd.read_file(p); print('shape',x.shape,'crs',x.crs,'geom',x.geom_type.value_counts().to_dict(),'cols',list(x.columns)); print(x.drop(columns='geometry').head(6).to_string(index=False))